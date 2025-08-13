from django.http import HttpResponse
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


@ensure_csrf_cookie
def get_csrf_token(_):
    """Возвращаем csrf token"""
    return HttpResponse()


class CheckAuthView(APIView):
    permission_classes = [AllowAny]  # Доступен всем

    def get(self, request):
        if request.user.is_authenticated:
            return Response({"isAuthenticated": True}, status=status.HTTP_200_OK)
        return Response({"isAuthenticated": False}, status=status.HTTP_200_OK)
