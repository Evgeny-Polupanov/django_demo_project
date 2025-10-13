from rest_framework import serializers

from .models import Post


class PostSerializer(serializers.ModelSerializer):
    author_id = serializers.IntegerField(read_only=True)
    author_username = serializers.CharField(source='author.username', read_only=True)
    tags = serializers.StringRelatedField(read_only=True, many=True)

    class Meta:
        model = Post
        fields = ["id", "author_id", "author_username", "content", "tags", "visibility", "status", "created_at", "updated_at"]
        read_only_fields = ["created_at", "updated_at"]
