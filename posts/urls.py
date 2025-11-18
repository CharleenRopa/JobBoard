from django.urls import path
from .views import  PostDetailView
from posts import views

app_name = 'posts'

urlpatterns = [
    path('', views.PostListView.as_view(), name='landing'),
    path('<int:pk>/', PostDetailView.as_view(), name='post_detail'),
]