
from django.views.generic import ListView, DetailView
from django.views.generic.edit import FormMixin, FormView
from django.shortcuts import get_object_or_404, redirect
from django.http import Http404, JsonResponse
from django.template.loader import render_to_string

from .models import BlogPost, Comment
from .forms import CommentForm
from .models import Category, Tag


class PostListView(ListView):
	"""Public list of published blog posts."""
	model = BlogPost
	template_name = 'blog/post_list.html'
	context_object_name = 'posts'
	paginate_by = 10

	def get_queryset(self):
		# Only show published posts to the public
		return BlogPost.objects.filter(status='published').order_by('-created_at')


class PostDetailView(FormMixin, DetailView):
	"""Detail view for a single blog post that also handles comment submission.

	- Shows published posts only.
	- Displays top-level comments and their replies.
	- Accepts POST with comment form; anonymous users must provide email/name, authenticated users don't need to provide email.
	"""

	model = BlogPost
	template_name = 'blog-posts-details.html'
	context_object_name = 'post'
	form_class = CommentForm

	def get_object(self, queryset=None):
		obj = super().get_object(queryset=queryset)
		if obj.status != 'published':
			raise Http404("Post not found")
		return obj

	def get_success_url(self):
		# redirect back to the same post page (could include anchor)
		return self.request.path

	def get_context_data(self, **kwargs):
		context = super().get_context_data(**kwargs)
		# top-level comments
		post = self.get_object()
		# Only include approved top-level comments for public display
		context['comment_list'] = post.comments.filter(parent__isnull=True, is_approved=True)
		# Total approved comments for this post (including replies)
		context['comment_count'] = post.comments.filter(is_approved=True).count()

		# Sidebar data: recent posts, categories and tags
		context['recent_posts'] = BlogPost.objects.filter(status='published').exclude(pk=post.pk).order_by('-created_at')[:4]
		context['categories'] = Category.objects.all()
		context['tags'] = Tag.objects.all()
		if 'form' not in context:
			context['form'] = self.get_form()
		return context

	# Comment creation is handled by a dedicated AJAX-capable view (CommentCreateView).


class CommentCreateView(FormView):
	form_class = CommentForm

	def post(self, request, *args, **kwargs):
		post_pk = kwargs.get('pk')
		post = get_object_or_404(BlogPost, pk=post_pk)
		form = self.get_form()
		if form.is_valid():
			parent_id = form.cleaned_data.get('parent_id')
			comment = form.save(commit=False)
			comment.post = post
			if request.user.is_authenticated:
				comment.author = request.user
				if request.user.is_superuser:
					comment.is_approved = True
				if not comment.name:
					try:
						full = request.user.get_full_name()
					except Exception:
						full = ''
					comment.name = full or request.user.email.split('@')[0]
			else:
				if not comment.email:
					return JsonResponse({'error': 'برای ارسال نظر باید ایمیل وارد کنید'}, status=400)
			# attach parent if provided
			if parent_id:
				try:
					parent = Comment.objects.get(pk=parent_id, post=post)
					comment.parent = parent
				except Comment.DoesNotExist:
					pass
			comment.save()

			# By default comments require admin approval. Do not render the comment
			# immediately for public display. Return a pending response for AJAX
			# clients so the frontend can inform the user.
			if request.headers.get('x-requested-with') == 'XMLHttpRequest':
				return JsonResponse({'pending': True, 'message': 'نظر شما ثبت شد و پس از تایید نمایش داده خواهد شد.'})

			# For non-AJAX requests, add a message and redirect back to the post.
			from django.contrib import messages
			messages.success(request, 'نظر شما ثبت شد و پس از تایید نمایش داده خواهد شد.')
			return redirect(post.get_absolute_url())

		# invalid
		if request.headers.get('x-requested-with') == 'XMLHttpRequest':
			return JsonResponse({'errors': form.errors}, status=400)
		return redirect(post.get_absolute_url())




