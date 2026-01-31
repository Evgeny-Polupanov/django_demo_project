from django.shortcuts import get_object_or_404
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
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
from .models import ImagePost, PollPost, Post, Reaction, TextPost, VideoPost, get_all_posts, get_post_by_id
from .serializers import (
    ImagePostSerializer,
    PollPostSerializer,
    PostReactionSerializer,
    PostSerializer,
    ReactionSerializer,
    TextPostSerializer,
    VideoPostSerializer,
)
from .services import CommandHistoryService, ReactionService, VisibilityError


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

    def get_queryset(self):
        return get_all_posts()

    def get_serializer_class(self):
        if self.request.method == "POST":
            post_type = self.request.data.get("post_type", "text")
            serializer_map = {
                "text": TextPostSerializer,
                "image": ImagePostSerializer,
                "video": VideoPostSerializer,
                "poll": PollPostSerializer,
            }
            return serializer_map.get(post_type, PostSerializer)

        if hasattr(self, "get_object"):
            try:
                obj = self.get_object()
                if isinstance(obj, TextPost):
                    return TextPostSerializer
                if isinstance(obj, ImagePost):
                    return ImagePostSerializer
                if isinstance(obj, VideoPost):
                    return VideoPostSerializer
                if isinstance(obj, PollPost):
                    return PollPostSerializer
            except:
                print("Unknown post type")
        return PostSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [permissions.IsAuthenticated(), IsNotBanned()]
        return super().get_permissions()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        post_type = serializer.validated_data["post_type"]
        data = serializer.validated_data["data"]
        is_created, error_message, post = CreatePostHandler().handle(self.request.user, post_type, data)
        if not is_created:
            return Response(status=status.HTTP_400_BAD_REQUEST, data={"detail": error_message})
        return Response(status=status.HTTP_201_CREATED, data=PostSerializer(post).data)

    @staticmethod
    def _get_posts_with_reactions(serializer):
        data = serializer.data
        post_ids = [item["id"] for item in data]
        posts_reactions = ReactionService.get_reactions_by_post_ids(post_ids)
        for post in data:
            post["reactions"] = posts_reactions[post["id"]]
        return data

    def list(self, request, *args, **kwargs):
        queryset = GetPostsHandler(self.request, self.filter_queryset(self.get_queryset())).handle()
        if queryset is None:
            return Response("Unknown feed type", status=status.HTTP_400_BAD_REQUEST)

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            data = PostListCreateView._get_posts_with_reactions(serializer)
            return self.get_paginated_response(data)

        serializer = self.get_serializer(queryset, many=True)
        data = PostListCreateView._get_posts_with_reactions(serializer)
        return Response(data)


class PostDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = get_all_posts()
    serializer_class = PostSerializer
    permission_classes = [permissions.AllowAny]

    def get_permissions(self):
        if self.request.method in ["PUT", "PATCH", "DELETE"]:
            return [permissions.IsAuthenticated(), IsNotBanned(), IsAuthorOrReadOnly()]
        return super().get_permissions()

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        handler = DeletePostHandler()
        success, error_message = handler.handle(request.user, instance.id)

        if not success:
            return Response(
                {"detail": error_message},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response({"detail": "Post deleted"}, status=status.HTTP_204_NO_CONTENT)

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=kwargs.get("partial", False))
        serializer.is_valid(raise_exception=True)

        old_content = instance.content
        new_content = serializer.validated_data.get("content")

        if new_content and new_content != old_content:
            handler = UpdatePostHandler()
            success, error_message = handler.handle(request.user, instance.id, new_content)

            if not success:
                return Response(
                    {"detail": error_message},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            instance.refresh_from_db()

        if not (new_content and new_content != old_content):
            serializer.save()

        return Response(serializer.data)


class PostRestoreView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsNotBanned]

    def post(self, request, pk: int):
        handler = RestorePostHandler()
        success, error_message = handler.handle(request.user, pk)

        if not success:
            return Response({"detail": error_message}, status=status.HTTP_400_BAD_REQUEST)

        return Response({"detail": "Post restored"}, status=status.HTTP_200_OK)


class UndoPostActionView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsNotBanned]

    def post(self, request, pk: int):
        handler = UndoPostActionHandler()
        success, error_message = handler.handle(request.user, pk)

        if not success:
            return Response(
                {"detail": error_message},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response({"detail": "Action undone"}, status=status.HTTP_200_OK)


class RedoPostActionView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsNotBanned]

    def post(self, request, pk: int):
        handler = RedoPostActionHandler()
        success, error_message = handler.handle(request.user, pk)

        if not success:
            return Response({"detail": error_message}, status=status.HTTP_400_BAD_REQUEST)

        return Response({"detail": "Action redone"}, status=status.HTTP_200_OK)


class PostHistoryView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsNotBanned]

    def get(self, request, pk: int):
        post = get_post_by_id(pk)
        if post is None:
            return Response({"detail": "Post not found"}, status=status.HTTP_404_NOT_FOUND)

        if post.author != request.user:
            raise PermissionDenied("You can only view the history of your own posts.")

        history_service = CommandHistoryService()
        history = history_service.get_post_history(pk)

        return Response(
            {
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
        post_id, reaction_id = serializer.validated_data["post_id"], serializer.validated_data["reaction_id"]

        post = get_object_or_404(Post, pk=post_id)
        reaction = get_object_or_404(Reaction, pk=reaction_id)

        reaction_service = ReactionService(request.user)
        try:
            reaction_connection = reaction_service.toggle_reaction(post=post, reaction=reaction)
        except VisibilityError:
            return Response(status=status.HTTP_403_FORBIDDEN)

        if reaction_connection is None:
            return Response(status=status.HTTP_204_NO_CONTENT)

        return Response({"post_id": post_id, "reaction_id": reaction_id, "reaction_connection": reaction_connection.pk})
