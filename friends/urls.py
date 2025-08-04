from django.urls import path
from .views import SendFriendRequestView, AcceptFriendRequestView, RejectFriendRequestView

urlpatterns = [
    path('request/', SendFriendRequestView.as_view(), name='send-friend-request'),
    path('accept/<int:pk>/', AcceptFriendRequestView.as_view(), name='accept-friend-request'),
    path('reject/<int:pk>/', RejectFriendRequestView.as_view(), name='reject-friend-request'),
]