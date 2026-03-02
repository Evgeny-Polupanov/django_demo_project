from rest_framework import serializers

from .models import ImagePost, PollPost, Reaction, TextPost, VideoPost


class PostSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    visibility = serializers.CharField()
    author_id = serializers.IntegerField(read_only=True)
    author_username = serializers.CharField(source="author.username", read_only=True)
    tags = serializers.StringRelatedField(read_only=True, many=True)
    status = serializers.CharField()
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
    post_type = serializers.SerializerMethodField()


class TextPostSerializer(PostSerializer):
    text_content = serializers.CharField()

    def get_post_type(self, *args, **kwargs):
        return "text"


class ImagePostSerializer(PostSerializer):
    image = serializers.ImageField()
    caption = serializers.CharField(allow_blank=True)

    def get_post_type(self, *args, **kwargs):
        return "image"


class VideoPostSerializer(PostSerializer):
    video_url = serializers.URLField()
    thumbnail = serializers.ImageField(allow_null=True)
    duration = serializers.IntegerField(default=0)

    def get_post_type(self, *args, **kwargs):
        return "video"


class PollPostSerializer(PostSerializer):
    question = serializers.CharField(max_length=200)
    options = serializers.JSONField(default=list)
    expires_at = serializers.DateTimeField(allow_null=True, required=False)

    def get_post_type(self, *args, **kwargs):
        return "poll"


class BasePostSerializer(PostSerializer):
    def to_representation(self, instance):
        if isinstance(instance, TextPost):
            serializer = TextPostSerializer(instance, context=self.context)
        elif isinstance(instance, ImagePost):
            serializer = ImagePostSerializer(instance, context=self.context)
        elif isinstance(instance, VideoPost):
            serializer = VideoPostSerializer(instance, context=self.context)
        elif isinstance(instance, PollPost):
            serializer = PollPostSerializer(instance, context=self.context)
        else:
            raise TypeError("Unknown post type")
        return serializer.data


class PostDeleteSerializer(serializers.Serializer):
    post_id = serializers.IntegerField(read_only=True)
    post_type = serializers.CharField(max_length=10)


class ReactionSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    emoji = serializers.CharField(read_only=True)

    class Meta:
        model = Reaction
        fields = ["id", "emoji"]


class PostReactionSerializer(serializers.Serializer):
    post_id = serializers.IntegerField()
    reaction_id = serializers.IntegerField()
    post_type = serializers.CharField()
