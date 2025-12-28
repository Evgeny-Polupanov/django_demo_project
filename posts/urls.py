from django.urls import path

from .views import PostDetailView, PostListCreateView, ReactionConnectionView, ReactionView

urlpatterns = [
    path("", PostListCreateView.as_view(), name="post-list-create"),
    path("<int:pk>/", PostDetailView.as_view(), name="post-detail"),
    path("reactions/", ReactionView.as_view(), name="reactions"),
    path("reaction-connection/", ReactionConnectionView.as_view(), name="reaction-connections"),
]
