from django.contrib import admin
from django.utils import timezone

from .models import BlogPost, Category, Comment, Tag


class BlogPostAdmin(admin.ModelAdmin):
    list_display = ('id','title', 'author', 'status', 'created_at', 'updated_at')
    list_filter = ('status', 'created_at', 'author')
    search_fields = ('title', 'content', 'tag')
    prepopulated_fields = {'title': ('title',)}
    ordering = ('-created_at',)


class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('short_content', 'post', 'display_name', 'is_approved', 'created_at')
    list_filter = ('is_approved', 'created_at')
    search_fields = ('content', 'name', 'email')
    actions = ['approve_comments']

    def short_content(self, obj):
        return (obj.content[:75] + '...') if len(obj.content) > 75 else obj.content
    short_content.short_description = 'متن نظر'

    def approve_comments(self, request, queryset):
        count = 0
        for comment in queryset:
            if not comment.is_approved:
                comment.is_approved = True
                comment.approved_at = timezone.now()
                comment.approved_by = request.user
                comment.save()
                count += 1
        self.message_user(request, f'{count} نظر تایید شد')
    approve_comments.short_description = 'تایید نظرات انتخاب شده'

class TagAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


admin.site.register(BlogPost, BlogPostAdmin)
admin.site.register(Category, CategoryAdmin)
admin.site.register(Tag, TagAdmin)
