from django.urls import path

from .views import (
    PostDetailView,
    PostHistoryView,
    PostListCreateView,
    PostRestoreView,
    PostUpdateView,
    ReactionConnectionView,
    ReactionView,
    RedoPostActionView,
    UndoPostActionView,
)


urlpatterns = [
    path("", PostListCreateView.as_view(), name="post-list-create"),
    path("<str:post_type>/<int:pk>/", PostDetailView.as_view(), name="post-detail"),
    path("<str:post_type>/<int:pk>/update/", PostUpdateView.as_view(), name="post-update"),
    path("<str:post_type>/<int:pk>/restore/", PostRestoreView.as_view(), name="post-restore"),
    path("<str:post_type>/<int:pk>/undo/", UndoPostActionView.as_view(), name="post-undo"),
    path("<str:post_type>/<int:pk>/redo/", RedoPostActionView.as_view(), name="post-redo"),
    path("<str:post_type>/<int:pk>/history/", PostHistoryView.as_view(), name="post-history"),
    path("reactions/", ReactionView.as_view(), name="reactions"),
    path("reaction-connection/", ReactionConnectionView.as_view(), name="reaction-connections"),
]
