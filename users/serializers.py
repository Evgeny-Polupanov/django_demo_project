from rest_framework import serializers

from .models import CustomUser


class UserSerializer(serializers.ModelSerializer):
    is_online = serializers.SerializerMethodField()
    
    class Meta:
        model = CustomUser
        fields = ["id", "username", "first_name", "last_name", "email", "bio", "date_of_birth", "is_online"]
        read_only_fields = ["id"]
    
    def get_is_online(self, obj):
        """
        Временно возвращаем True для всех пользователей.
        В будущем здесь можно добавить логику проверки последней активности.
        """
        return True
