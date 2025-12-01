from rest_framework import serializers

from .models import Post, Reaction, ReactionConnection


class PostSerializer(serializers.ModelSerializer):
    author_id = serializers.IntegerField(read_only=True)
    author_username = serializers.CharField(source='author.username', read_only=True)
    tags = serializers.StringRelatedField(read_only=True, many=True)

    class Meta:
        model = Post
        fields = ["id", "author_id", "author_username", "content", "tags", "visibility", "status", "created_at", "updated_at"]
        read_only_fields = ["created_at", "updated_at"]


class ReactionSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    emoji = serializers.CharField(read_only=True)

    class Meta:
        model = Reaction
        fields = ["id", "emoji"]


class PostReactionSerializer(serializers.Serializer):
    post_id = serializers.IntegerField()
    reaction_id = serializers.IntegerField()
