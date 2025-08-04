from django.urls import path

from .views import (
    AcceptFriendRequestView,
    RejectFriendRequestView,
    SendFriendRequestView,
)

urlpatterns = [
    path("request/", SendFriendRequestView.as_view(), name="send-friend-request"),
    path("accept/<int:pk>/", AcceptFriendRequestView.as_view(), name="accept-friend-request"),
    path("reject/<int:pk>/", RejectFriendRequestView.as_view(), name="reject-friend-request"),
]
