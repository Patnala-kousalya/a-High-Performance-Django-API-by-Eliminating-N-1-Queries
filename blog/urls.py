from django.urls import path
from blog import views

urlpatterns = [
    path('api/posts/naive', views.posts_naive, name='posts_naive'),
    path('api/posts/naive/', views.posts_naive),
    
    path('api/posts/optimized', views.posts_optimized, name='posts_optimized'),
    path('api/posts/optimized/', views.posts_optimized),
    
    path('api/posts/advanced', views.posts_advanced, name='posts_advanced'),
    path('api/posts/advanced/', views.posts_advanced),
]
