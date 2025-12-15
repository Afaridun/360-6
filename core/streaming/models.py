from django.db import models
from django.utils import timezone
import uuid

class LiveStream(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    is_live = models.BooleanField(default=False)
    stream_key = models.CharField(max_length=100, unique=True)
    hls_url = models.CharField(max_length=500, blank=True)
    viewer_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        """خودکار HLS URL را تنظیم کن"""
        # اگر is_live و hls_url خالی باشد
        if self.is_live and not self.hls_url:
            self.hls_url = f"http://localhost:8080/hls/{self.stream_key}.m3u8"
            if not self.started_at:
                self.started_at = timezone.now()
        
        # اگر is_live false شود
        if not self.is_live and self.ended_at is None and self.started_at:
            self.ended_at = timezone.now()
        
        super().save(*args, **kwargs)
    
    def start_stream(self):
        self.is_live = True
        self.started_at = timezone.now()
        self.hls_url = f"http://localhost:8080/hls/{self.stream_key}.m3u8"
        self.save()
    
    def end_stream(self):
        self.is_live = False
        self.ended_at = timezone.now()
        self.save()


class StreamViewer(models.Model):
    stream = models.ForeignKey(LiveStream, on_delete=models.CASCADE, related_name='viewers')
    user_ip = models.GenericIPAddressField()
    user_agent = models.CharField(max_length=500, blank=True)
    joined_at = models.DateTimeField(auto_now_add=True)
    left_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        unique_together = ('stream', 'user_ip')
    
    def __str__(self):
        return f"{self.user_ip} - {self.stream.title}"
