from rest_framework import serializers

from users.models import CustomUser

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
