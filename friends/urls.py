from django.urls import path

from .views import (
    AcceptFriendRequestView,
    FriendsListView,
    PendingFriendRequestListView,
    RejectFriendRequestView,
    RemoveFriendView,
    SendFriendRequestView,
    SentFriendRequestsListView,
)


urlpatterns = [
    path("", FriendsListView.as_view(), name="friends-list"),
    path("request/", SendFriendRequestView.as_view(), name="send-friend-request"),
    path("requests/", PendingFriendRequestListView.as_view(), name="pending-friend-requests"),
    path("sent/", SentFriendRequestsListView.as_view(), name="sent-friend-requests"),
    path("accept/<int:pk>/", AcceptFriendRequestView.as_view(), name="accept-friend-request"),
    path("reject/<int:pk>/", RejectFriendRequestView.as_view(), name="reject-friend-request"),
    path("remove/<int:pk>/", RemoveFriendView.as_view(), name="remove-friend"),
]
