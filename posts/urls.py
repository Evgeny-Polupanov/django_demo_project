from django.urls import path

from .views import (
    PostDeleteView,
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
    path("<int:pk>/", PostUpdateView.as_view(), name="post-update"),
    path("<str:type>/<int:pk>/", PostDetailView.as_view(), name="post-detail"),
    path("delete/", PostDeleteView.as_view(), name="post-delete"),
    path("<int:pk>/restore/", PostRestoreView.as_view(), name="post-restore"),
    path("<int:pk>/undo/", UndoPostActionView.as_view(), name="post-undo"),
    path("<int:pk>/redo/", RedoPostActionView.as_view(), name="post-redo"),
    path("<int:pk>/history/", PostHistoryView.as_view(), name="post-history"),
    path("reactions/", ReactionView.as_view(), name="reactions"),
    path("reaction-connection/", ReactionConnectionView.as_view(), name="reaction-connections"),
]
