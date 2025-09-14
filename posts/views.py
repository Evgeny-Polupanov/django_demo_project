from django.db.models import Q
from rest_framework import generics, permissions, status
from rest_framework.filters import BaseFilterBackend
from rest_framework.response import Response

from antispam.handlers import AntispamHandler
from antispam.tasks import antispam_full_check
from friends.models import Friendship
from users.permissions import IsNotBanned

from .models import Post
from .serializers import PostSerializer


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
            friendship = Friendship.objects.filter(
                Q(from_user=user) | Q(to_user=user), status=Friendship.StatusChoices.ACCEPTED
            ).first()
            friend = None
            if friendship:
                if friendship.from_user == user:
                    friend = friendship.to_user
                if friendship.to_user == user:
                    friend = friendship.from_user
            return queryset.filter(
                Q(author=user)
                | Q(visibility=Post.VisibilityTypes.PUBLIC)
                | Q(visibility=Post.VisibilityTypes.FRIENDS, author=friend)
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
        is_valid = AntispamHandler().handle_fast_checks(self.request.user.id, content)
        if not is_valid:
            antispam_full_check.delay(self.request.user.id)
            return Response(status=status.HTTP_400_BAD_REQUEST)
        serializer.save(author=self.request.user)
        return Response(status=status.HTTP_201_CREATED)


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
