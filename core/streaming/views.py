from django.shortcuts import get_object_or_404
from django.views.generic import ListView, DetailView, View
from django.http import JsonResponse
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from .models import LiveStream, StreamViewer


def get_client_ip(request):
    """دریافت آدرس IP کاربر"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


class StreamListView(ListView):
    """فهرست تمام استریم‌ها"""
    model = LiveStream
    template_name = 'streaming/stream_list.html'
    context_object_name = 'streams'
    paginate_by = 10
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # تعداد استریم‌های زنده
        context['live_streams'] = LiveStream.objects.filter(is_live=True).count()
        return context


class StreamDetailView(DetailView):
    """صفحه تماشای استریم"""
    model = LiveStream
    template_name = 'streaming/watch_stream.html'
    context_object_name = 'stream'
    slug_field = 'stream_key'
    slug_url_kwarg = 'stream_key'
    
    def get_object(self, queryset=None):
        """دریافت و تنظیم stream"""
        obj = super().get_object(queryset)
        
        # اگر is_live باشد و hls_url خالی باشد، تنظیم کن
        if obj.is_live and not obj.hls_url:
            obj.start_stream()
        
        return obj
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        stream = self.get_object()
        
        # ثبت تماشاچی
        viewer, created = StreamViewer.objects.get_or_create(
            stream=stream,
            user_ip=get_client_ip(self.request)
        )
        
        # اگر قبلاً ترک کرده بود، دوباره شامل کنید
        if viewer.left_at:
            viewer.left_at = None
            viewer.save()
        
        # تعداد تماشاچیان فعال
        active_viewers = StreamViewer.objects.filter(
            stream=stream,
            left_at__isnull=True
        ).count()
        
        # به‌روز رسانی
        stream.viewer_count = active_viewers
        stream.save()
        
        context['viewer_count'] = active_viewers
        return context


class StreamInfoAPIView(View):
    """API: اطلاعات استریم"""
    
    def get(self, request, stream_id):
        stream = get_object_or_404(LiveStream, id=stream_id)
        
        # تعداد تماشاچیان
        viewer_count = StreamViewer.objects.filter(
            stream=stream,
            left_at__isnull=True
        ).count()
        
        return JsonResponse({
            'id': str(stream.id),
            'title': stream.title,
            'is_live': stream.is_live,
            'viewer_count': viewer_count,
            'hls_url': stream.hls_url,
        })


@method_decorator(csrf_exempt, name='dispatch')
class StartStreamAPIView(View):
    """API: شروع استریم"""
    
    @require_http_methods(["POST"])
    def post(self, request):
        try:
            data = json.loads(request.body)
            
            stream, created = LiveStream.objects.get_or_create(
                stream_key=data.get('stream_key'),
                defaults={
                    'title': data.get('title', 'Live Stream'),
                    'description': data.get('description', '')
                }
            )
            
            # خودکار شروع کن
            stream.start_stream()
            
            return JsonResponse({
                'success': True,
                'stream_key': stream.stream_key,
                'hls_url': stream.hls_url,
            })
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=400)


@method_decorator(csrf_exempt, name='dispatch')
class EndStreamAPIView(View):
    """API: پایان استریم"""
    
    @require_http_methods(["POST"])
    def post(self, request):
        try:
            data = json.loads(request.body)
            
            stream = get_object_or_404(LiveStream, stream_key=data.get('stream_key'))
            stream.end_stream()
            
            return JsonResponse({
                'success': True,
                'message': 'Stream ended',
            })
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=400)
