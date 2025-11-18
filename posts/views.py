from django.shortcuts import render
from django.views import View 
from django.views.generic import DetailView, ListView
from posts.models import Post


class PostListView(ListView):
    model = Post
    template_name = 'posts/post_list.html'   
    context_object_name = 'posts'          
    paginate_by = 10                        
    queryset = Post.objects.select_related('author').order_by('-created_at')


class PostDetailView(DetailView):
    model = Post
    template_name = 'posts/post_detail.html'  
    context_object_name = 'post'