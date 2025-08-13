from django.http import HttpResponse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from django.views.decorators.csrf import ensure_csrf_cookie



@ensure_csrf_cookie
def get_csrf_token(request):
    return HttpResponse()


class CheckAuthView(APIView):
    permission_classes = [AllowAny]  # Доступен всем

    def get(self, request):
        if request.user.is_authenticated:
            return Response({'isAuthenticated': True}, status=status.HTTP_200_OK)
        return Response({'isAuthenticated': False}, status=status.HTTP_200_OK)