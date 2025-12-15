from django.urls import path
from . import views

app_name = 'streaming'

urlpatterns = [
    # صفحات
    path('', views.StreamListView.as_view(), name='stream_list'),
    path('watch/<str:stream_key>/', views.StreamDetailView.as_view(), name='watch_stream'),
    
    # APIs
    path('api/stream/<uuid:stream_id>/', views.StreamInfoAPIView.as_view(), name='stream_info'),
    path('api/start/', views.StartStreamAPIView.as_view(), name='start_stream'),
    path('api/end/', views.EndStreamAPIView.as_view(), name='end_stream'),
]
