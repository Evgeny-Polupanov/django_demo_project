from rest_framework import serializers

from .models import Post, Reaction, ReactionConnection


class PostSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    visibility = serializers.CharField()
    author_id = serializers.IntegerField(read_only=True)
    author_username = serializers.CharField(source="author.username", read_only=True)
    tags = serializers.StringRelatedField(read_only=True, many=True)
    status = serializers.CharField()
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)


class TextPostSerializer(PostSerializer):
    text_content = serializers.CharField()


class ImagePostSerializer(PostSerializer):
    image = serializers.ImageField()
    caption = serializers.CharField(allow_blank=True)


class VideoPostSerializer(PostSerializer):
    video_url = serializers.URLField()
    thumbnail = serializers.ImageField(allow_null=True)
    duration = serializers.IntegerField(default=0)


class PollPostSerializer(PostSerializer):
    question = serializers.CharField(max_length=200)
    options = serializers.JSONField(default=list)
    expires_at = serializers.DateTimeField()


class ReactionSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    emoji = serializers.CharField(read_only=True)

    class Meta:
        model = Reaction
        fields = ["id", "emoji"]


class PostReactionSerializer(serializers.Serializer):
    post_id = serializers.IntegerField()
    reaction_id = serializers.IntegerField()
