# users/views.py
import logging

from django.contrib.auth import authenticate, login, logout
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import CustomUser
from .serializers import UserSerializer

logger = logging.getLogger(__name__)


class UserListView(generics.ListAPIView):
    """View to list all users."""

    queryset = CustomUser.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]


class UserDetailView(generics.RetrieveAPIView):
    """View to retrieve a specific user."""

    queryset = CustomUser.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "pk"


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")
        user = authenticate(username=username, password=password)
        if user:
            login(request, user)
            logger.info("User '%s' logged in (id=%s)", user.username, user.id)
            return Response({"message": "Login successful"}, status=status.HTTP_200_OK)
        logger.warning("Failed login attempt for username='%s'", username)
        return Response({"error": "Invalid credentials"}, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    def post(self, request):
        logger.info("User '%s' logged out (id=%s)", request.user.username, request.user.id)
        logout(request)
        return Response({"message": "Logout successful"}, status=status.HTTP_200_OK)
