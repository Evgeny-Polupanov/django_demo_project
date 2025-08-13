from django.urls import path

from .views import UserDetailView, UserListView, LoginView, LogoutView

urlpatterns = [
    path("", UserListView.as_view(), name="user-list"),
    path("<int:pk>/", UserDetailView.as_view(), name="user-detail"),
    path('login/', LoginView.as_view()),
    path('logout/', LogoutView.as_view(), name='logout'),
]
