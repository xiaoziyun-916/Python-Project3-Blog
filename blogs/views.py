from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import PostForm
from .models import BlogPost


def index(request):
    posts = BlogPost.objects.select_related("owner")
    query = request.GET.get("q", "").strip()[:80]
    if query:
        posts = posts.filter(Q(title__icontains=query) | Q(text__icontains=query))
    return render(request, "index.html", {"posts": posts, "q": query})


def detail(request, pk):
    post = get_object_or_404(BlogPost.objects.select_related("owner"), pk=pk)
    return render(request, "detail.html", {"post": post})


@login_required
@require_http_methods(["GET", "POST"])
def write(request, pk=None):
    post = None
    if pk is not None:
        post = get_object_or_404(BlogPost, pk=pk)
        # Check both GET and POST before binding any submitted fields.
        if post.owner_id != request.user.pk:
            raise PermissionDenied
    form = PostForm(request.POST if request.method == "POST" else None, instance=post)
    if request.method == "POST" and form.is_valid():
        saved = form.save(commit=False)
        if post is None:
            saved.owner = request.user
        saved.save()
        messages.success(request, "修改已保存" if post else "文章已发布")
        return redirect("detail", pk=saved.pk)
    return render(request, "form.html", {"form": form, "heading": "编辑文章" if post else "写文章"})


@require_http_methods(["GET", "POST"])
def signup(request):
    form = UserCreationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        return redirect("index")
    return render(request, "form.html", {"form": form, "heading": "注册"})
