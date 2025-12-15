from django.contrib import admin
from .models import LiveStream, StreamViewer


@admin.register(LiveStream)
class LiveStreamAdmin(admin.ModelAdmin):
    list_display = ['title', 'stream_key', 'is_live', 'viewer_count', 'created_at']
    list_filter = ['is_live', 'created_at']
    search_fields = ['title', 'stream_key']
    readonly_fields = ['id', 'created_at', 'started_at', 'ended_at']
    
    fieldsets = (
        ('اطلاعات بنیادی', {
            'fields': ('title', 'description', 'stream_key')
        }),
        ('وضعیت', {
            'fields': ('is_live', 'hls_url', 'viewer_count')
        }),
        ('زمان‌بندی', {
            'fields': ('created_at', 'started_at', 'ended_at')
        }),
        ('مدیریت', {
            'fields': ('id',),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['start_stream_action', 'end_stream_action']
    
    def start_stream_action(self, request, queryset):
        for stream in queryset:
            stream.start_stream()
        self.message_user(request, f'{queryset.count()} استریم شروع شد')
    start_stream_action.short_description = 'شروع استریم‌های انتخابی'
    
    def end_stream_action(self, request, queryset):
        for stream in queryset:
            stream.end_stream()
        self.message_user(request, f'{queryset.count()} استریم پایان یافت')
    end_stream_action.short_description = 'پایان استریم‌های انتخابی'


@admin.register(StreamViewer)
class StreamViewerAdmin(admin.ModelAdmin):
    list_display = ['user_ip', 'stream', 'joined_at', 'left_at']
    list_filter = ['stream', 'joined_at']
    search_fields = ['user_ip']
    readonly_fields = ['joined_at']
