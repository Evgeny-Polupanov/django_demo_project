from django.urls import path

from .views import LoginView, LogoutView, UserDetailView, UserListView


urlpatterns = [
    path("", UserListView.as_view(), name="user-list"),
    path("<int:pk>/", UserDetailView.as_view(), name="user-detail"),
    path("login/", LoginView.as_view()),
    path("logout/", LogoutView.as_view(), name="logout"),
]
