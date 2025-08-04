# users/views.py
from rest_framework import generics, permissions
from .models import CustomUser
from .serializers import UserSerializer

class UserListView(generics.ListAPIView):
    """
    View to list all users.
    """
    queryset = CustomUser.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]  # Public access for listing users

class UserDetailView(generics.RetrieveAPIView):
    """
    View to retrieve a specific user.
    """
    queryset = CustomUser.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]  # Public access for viewing user details
    lookup_field = 'pk'  # Use ID for lookup, or change to 'username' if preferred