from django.contrib import admin

from .models import Post, Reaction, Tag


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ["id", "author", "content_preview", "created_at", "updated_at"]
    list_filter = ["created_at", "updated_at", "author"]
    search_fields = ["content", "author__username", "author__email"]
    ordering = ["-created_at"]

    def content_preview(self, obj):
        max_content_length = 50
        return obj.content[:max_content_length] + "..." if len(obj.content) > max_content_length else obj.content

    content_preview.short_description = "Content"


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ["tag", "created_at", "updated_at"]
    list_filter = ["tag", "created_at", "updated_at"]
    search_fields = ["tag"]


@admin.register(Reaction)
class ReactionAdmin(admin.ModelAdmin):
    list_display = ["id", "emoji"]
