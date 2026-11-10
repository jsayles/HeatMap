from django.urls import path

from sensor import views

urlpatterns = [
    path('', views.live, name='live'),
    path('stream/', views.stream, name='live_stream'),
    path('reset/', views.reset, name='live_reset'),
]
