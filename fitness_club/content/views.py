from django.shortcuts import render, get_object_or_404
from .models import BlogPost, GalleryImage, VideoWorkout


def news_list(request):
    posts = BlogPost.objects.filter(is_published=True)
    return render(request, 'content/news.html', {'posts': posts})


def news_detail(request, slug):
    post = get_object_or_404(BlogPost, slug=slug, is_published=True)
    return render(request, 'content/news_detail.html', {'post': post})


def gallery(request):
    images = GalleryImage.objects.filter(is_active=True)
    return render(request, 'content/gallery.html', {'images': images})


def videos(request):
    videos = VideoWorkout.objects.filter(is_active=True)
    return render(request, 'content/videos.html', {'videos': videos})
