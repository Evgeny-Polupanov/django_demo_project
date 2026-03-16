from django.contrib import admin

from .models import ImagePost, PollPost, Reaction, Tag, TextPost, VideoPost


class BasePostAdmin(admin.ModelAdmin):
    list_display = ["id", "author", "visibility", "status", "created_at", "updated_at"]
    list_filter = ["created_at", "updated_at", "author", "visibility", "status"]
    search_fields = ["author__username", "author__email"]
    ordering = ["-created_at"]


@admin.register(TextPost)
class TextPostAdmin(BasePostAdmin):
    list_display = ["id", "author", "content_preview", "visibility", "status", "created_at"]
    search_fields = ["text_content", "author__username", "author__email"]

    def content_preview(self, obj):
        max_length = 50
        return obj.text_content[:max_length] + "..." if len(obj.text_content) > max_length else obj.text_content

    content_preview.short_description = "Content"


@admin.register(ImagePost)
class ImagePostAdmin(BasePostAdmin):
    list_display = ["id", "author", "caption_preview", "visibility", "status", "created_at"]
    search_fields = ["caption", "author__username", "author__email"]

    def caption_preview(self, obj):
        max_length = 50
        return obj.caption[:max_length] + "..." if len(obj.caption) > max_length else obj.caption

    caption_preview.short_description = "Caption"


@admin.register(VideoPost)
class VideoPostAdmin(BasePostAdmin):
    list_display = ["id", "author", "video_url", "visibility", "status", "created_at"]
    search_fields = ["video_url", "author__username", "author__email"]


@admin.register(PollPost)
class PollPostAdmin(BasePostAdmin):
    list_display = ["id", "author", "question", "visibility", "status", "created_at"]
    search_fields = ["question", "author__username", "author__email"]


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ["tag", "created_at", "updated_at"]
    list_filter = ["tag", "created_at", "updated_at"]
    search_fields = ["tag"]


@admin.register(Reaction)
class ReactionAdmin(admin.ModelAdmin):
    list_display = ["id", "emoji"]
