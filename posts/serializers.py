from rest_framework import serializers

from .models import Post, Tag


class PostSerializer(serializers.ModelSerializer):
    author = serializers.StringRelatedField(read_only=True)
    tags = serializers.StringRelatedField(read_only=True, many=True)

    class Meta:
        model = Post
        fields = ["id", "author", "content", "tags", "visibility", "created_at", "updated_at"]
        read_only_fields = ["author", "created_at", "updated_at"]
