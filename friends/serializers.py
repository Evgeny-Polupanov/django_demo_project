from rest_framework import serializers

from users.models import CustomUser
from users.serializers import UserSerializer

from .models import Friendship


class FriendshipSerializer(serializers.ModelSerializer):
    from_user = serializers.StringRelatedField(read_only=True)
    to_user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Friendship
        fields = ["id", "from_user", "to_user", "status", "created_at"]
        read_only_fields = ["from_user", "created_at"]


class FriendRequestSerializer(serializers.Serializer):
    to_user = serializers.PrimaryKeyRelatedField(queryset=CustomUser.objects.all())


class FriendWithDetailsSerializer(serializers.ModelSerializer):
    """Сериализатор для отображения друзей с полной информацией о пользователе."""
    friend_user = serializers.SerializerMethodField()
    
    class Meta:
        model = Friendship
        fields = ["id", "friend_user", "status", "created_at"]
    
    def get_friend_user(self, obj):
        """Возвращает информацию о друге (не текущем пользователе)."""
        current_user = self.context['request'].user
        if obj.from_user == current_user:
            friend_user = obj.to_user
        else:
            friend_user = obj.from_user
        
        return UserSerializer(friend_user, context=self.context).data


class FriendRequestWithDetailsSerializer(serializers.ModelSerializer):
    """Сериализатор для заявок в друзья с полной информацией о пользователе."""
    from_user_details = serializers.SerializerMethodField()
    
    class Meta:
        model = Friendship
        fields = ["id", "from_user_details", "status", "created_at"]
    
    def get_from_user_details(self, obj):
        """Возвращает полную информацию о пользователе, отправившем заявку."""
        return UserSerializer(obj.from_user, context=self.context).data
