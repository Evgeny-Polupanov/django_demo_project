from django.db.models import Q
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import generics, permissions, status
from rest_framework.filters import BaseFilterBackend
from rest_framework.response import Response
from rest_framework.views import APIView

from friends.models import Friendship
from users.permissions import IsNotBanned

from .handlers import CreatePostHandler
from .models import Post, Reaction
from .serializers import PostReactionSerializer, PostSerializer, ReactionSerializer
from .services import ReactionService, VisibilityError


class PostsFilterBackend(BaseFilterBackend):
    def filter_queryset(self, request, queryset, view):
        author = request.GET.getlist("author", None)
        if author:
            queryset = queryset.filter(author__in=author)

        tag = request.GET.getlist("tag", None)
        if tag:
            queryset = queryset.filter(tags__in=tag)

        user = request.user.id
        if user:
            # Получаем всех друзей пользователя
            friendships = Friendship.objects.filter(
                Q(from_user=user) | Q(to_user=user), status=Friendship.StatusChoices.ACCEPTED
            )

            # Собираем ID всех друзей
            friend_ids = []
            for friendship in friendships:
                if friendship.from_user_id == user:
                    friend_ids.append(friendship.to_user_id)
                else:
                    friend_ids.append(friendship.from_user_id)

            return queryset.filter(
                Q(author=user)
                | Q(visibility=Post.VisibilityTypes.PUBLIC)
                | Q(visibility=Post.VisibilityTypes.FRIENDS, author__in=friend_ids)
            )

        return queryset.filter(visibility=Post.VisibilityTypes.PUBLIC)


class IsAuthorOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.author == request.user


class PostListCreateView(generics.ListCreateAPIView):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [PostsFilterBackend]

    def get_permissions(self):
        if self.request.method == "POST":
            return [permissions.IsAuthenticated(), IsNotBanned()]
        return super().get_permissions()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        content = serializer.validated_data["content"]
        is_created, error_message = CreatePostHandler().handle(self.request.user, content)
        if not is_created:
            return Response(status=status.HTTP_400_BAD_REQUEST, data={"detail": error_message})
        return Response(status=status.HTTP_201_CREATED)

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            data = serializer.data
            post_ids = [item["id"] for item in data]
            posts_reactions = ReactionService.get_reactions_by_post_ids(post_ids)
            for post in data:
                post["reactions"] = posts_reactions[post["id"]]
            return self.get_paginated_response(data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class PostDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    permission_classes = [permissions.AllowAny]

    def get_permissions(self):
        if self.request.method in ["PUT", "PATCH", "DELETE"]:
            return [permissions.IsAuthenticated(), IsNotBanned(), IsAuthorOrReadOnly()]
        return super().get_permissions()

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response({"detail": "Post deleted."}, status=status.HTTP_204_NO_CONTENT)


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
