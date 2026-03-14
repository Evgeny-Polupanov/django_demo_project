from django.shortcuts import get_object_or_404
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from rest_framework import generics, permissions, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from users.permissions import IsNotBanned

from .handlers import (
    CreatePostHandler,
    DeletePostHandler,
    GetPostsHandler,
    RedoPostActionHandler,
    RestorePostHandler,
    UndoPostActionHandler,
    UpdatePostHandler,
)
from .models import Reaction, get_all_posts
from .serializers import (
    BasePostSerializer,
    PostReactionSerializer,
    ReactionSerializer,
)
from .services import CommandHistoryService, ReactionService, VisibilityError
from .utils import get_post, get_post_reactions_key, get_post_serializer


class IsAuthorOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.author == request.user


@extend_schema(
    parameters=[
        OpenApiParameter(
            name="feed_type",
            description="Sort the feed by a parameter",
            required=False,
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
        )
    ],
    methods=["GET"],
)
class PostListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.AllowAny]

    def get_serializer_class(self):
        if self.request.method == "POST":
            post_type = self.request.data.get("post_type", "text")
            return get_post_serializer(post_type)
        return BasePostSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [permissions.IsAuthenticated(), IsNotBanned()]
        return super().get_permissions()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        post_type = request.data["post_type"] or "text"
        is_created, error_message, post = CreatePostHandler().handle(self.request.user, post_type, data)
        if not is_created:
            return Response(status=status.HTTP_400_BAD_REQUEST, data={"detail": error_message})
        return Response(status=status.HTTP_201_CREATED)

    @staticmethod
    def _get_posts_with_reactions(serializer):
        data = serializer.data
        post_ids_and_types = [(item["id"], item["post_type"]) for item in data]
        posts_reactions = ReactionService.get_reactions_by_post_ids_and_types(post_ids_and_types)
        for post in data:
            post["reactions"] = posts_reactions[get_post_reactions_key(post["id"], post["post_type"])]
        return data

    def list(self, request, *args, **kwargs):
        all_posts = get_all_posts()
        queryset = GetPostsHandler(self.request, all_posts).handle()
        if queryset is None:
            return Response("Unknown feed type", status=status.HTTP_400_BAD_REQUEST)

        serializer = self.get_serializer(queryset, many=True)
        data = PostListCreateView._get_posts_with_reactions(serializer)
        return Response(data)


class PostDetailView(generics.RetrieveDestroyAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = BasePostSerializer

    def get_serializer_class(self):
        post_type = self.kwargs["type"]
        return get_post_serializer(post_type)

    def get_permissions(self):
        if self.request.method in ["DELETE"]:
            return [permissions.IsAuthenticated(), IsNotBanned(), IsAuthorOrReadOnly()]
        return super().get_permissions()

    def get_object(self):
        return get_post(self.kwargs["type"], self.kwargs["pk"])

    def destroy(self, request, *args, **kwargs):
        handler = DeletePostHandler()
        success, error_message = handler.handle(request.user, self.kwargs["type"], self.kwargs["pk"])

        if not success:
            return Response(
                {"detail": error_message},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response({"detail": "Post deleted"}, status=status.HTTP_204_NO_CONTENT)


@extend_schema_view(
    put=extend_schema(
        request=BasePostSerializer,
    ),
    patch=extend_schema(
        request=BasePostSerializer,
    ),
)
class PostUpdateView(generics.UpdateAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = BasePostSerializer

    def get_serializer_class(self):
        post_type = self.kwargs["type"]
        return get_post_serializer(post_type)

    def get_permissions(self):
        if self.request.method in ["PUT", "PATCH"]:
            return [permissions.IsAuthenticated(), IsNotBanned(), IsAuthorOrReadOnly()]
        return super().get_permissions()

    def get_object(self):
        return get_post(self.kwargs["type"], self.kwargs["pk"])

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=False)
        serializer.is_valid(raise_exception=True)

        old_data = instance
        new_data = serializer.validated_data

        if new_data and new_data != old_data:
            handler = UpdatePostHandler()
            success, error_message, post = handler.handle(request.user, self.kwargs["type"], instance.id, new_data)

            if not success:
                return Response(
                    {"detail": error_message},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            instance.refresh_from_db()

        if not (new_data and new_data != old_data):
            serializer.save()

        return Response(serializer.data)

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        old_data = instance
        new_data = serializer.validated_data

        if new_data and new_data != old_data:
            handler = UpdatePostHandler()
            success, error_message, post = handler.handle(request.user, self.kwargs["type"], instance.id, new_data)

            if not success:
                return Response(
                    {"detail": error_message},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            instance.refresh_from_db()

        if not (new_data and new_data != old_data):
            serializer.save()

        return Response(serializer.data)


class PostRestoreView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsNotBanned]

    def post(self, request, post_type: str, pk: int):
        handler = RestorePostHandler()
        success, error_message = handler.handle(request.user, post_type, pk)

        if not success:
            return Response({"detail": error_message}, status=status.HTTP_400_BAD_REQUEST)

        return Response({"detail": "Post restored"}, status=status.HTTP_200_OK)


class UndoPostActionView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsNotBanned]

    def post(self, request, post_type: str, pk: int):
        handler = UndoPostActionHandler()
        success, error_message = handler.handle(request.user, post_type, pk)

        if not success:
            return Response(
                {"detail": error_message},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response({"detail": "Action undone"}, status=status.HTTP_200_OK)


class RedoPostActionView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsNotBanned]

    def post(self, request, post_type: str, pk: int):
        handler = RedoPostActionHandler()
        success, error_message = handler.handle(request.user, post_type, pk)

        if not success:
            return Response({"detail": error_message}, status=status.HTTP_400_BAD_REQUEST)

        return Response({"detail": "Action redone"}, status=status.HTTP_200_OK)


class PostHistoryView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsNotBanned]

    def get(self, request, post_type: str, pk: int):
        post = get_post(post_type, pk)
        if post is None:
            return Response({"detail": "Post not found"}, status=status.HTTP_404_NOT_FOUND)

        if post.author != request.user:
            raise PermissionDenied("You can only view the history of your own posts.")

        history_service = CommandHistoryService()
        history = history_service.get_post_history(post_type, pk)

        return Response(
            {
                "post_type": post_type,
                "post_id": pk,
                "history": history,
                "count": len(history),
            }
        )


class ReactionView(APIView):
    permissions = [permissions.IsAuthenticated]

    def get(self, request):
        serializer = ReactionSerializer(Reaction.objects.all(), many=True)
        return Response(serializer.data)


class ReactionConnectionView(APIView):
    permissions = [permissions.IsAuthenticated]

    @extend_schema(request=PostReactionSerializer)
    def post(self, request):
        serializer = PostReactionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        post_type, post_id, reaction_id = (
            serializer.validated_data["post_type"],
            serializer.validated_data["post_id"],
            serializer.validated_data["reaction_id"],
        )

        post = get_post(post_type, post_id)
        if post is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        reaction = get_object_or_404(Reaction, pk=reaction_id)

        reaction_service = ReactionService(request.user)
        try:
            reaction_connection = reaction_service.toggle_reaction(post_type=post_type, post=post, reaction=reaction)
        except VisibilityError:
            return Response(status=status.HTTP_403_FORBIDDEN)

        if reaction_connection is None:
            return Response(status=status.HTTP_204_NO_CONTENT)

        return Response({"post_id": post_id, "reaction_id": reaction_id, "reaction_connection": reaction_connection.pk})
