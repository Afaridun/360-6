from django.db import models
from treebeard.mp_tree import MP_Node

from accounts.models import User

from django.utils.text import slugify
from django.utils import timezone
from django.urls import reverse
import os


def post_image_upload_path(instance, filename):
    ext = filename.split('.')[-1]
    title_slug = slugify(instance.title)
    new_filename = f"{title_slug}.{ext}"
    return os.path.join(f"blog_posts/{instance.id}", new_filename)


class Category(MP_Node):
    name        = models.CharField(max_length=100, unique=True)
    description = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.name

class Tag(models.Model):
    name        = models.CharField(max_length=50, unique=True, null=True, blank=True)

    def __str__(self):
        return self.name


class BlogPost(models.Model):
    author      = models.ForeignKey(User, on_delete=models.CASCADE)
    category    = models.ForeignKey(Category, on_delete=models.CASCADE, null=True, blank=True)
    title       = models.CharField(max_length=200)
    image       = models.ImageField(upload_to=post_image_upload_path, null=True, blank=True)
    def save(self, *args, **kwargs):
        if not self.id and self.image:
            image_file = self.image
            self.image = None
            super().save(*args, **kwargs)

            self.image = image_file

        super().save(*args, **kwargs)

    content     = models.TextField()
    tag         = models.ForeignKey(Tag, on_delete=models.CASCADE, null=True, blank=True)
    status      = models.CharField(
                                   max_length=20,
                                   choices=[('draft', 'Draft'), ('published', 'Published')],
                                   default='draft'
                                   )
    # comment     = models.ForeignKey('Comment')
    created_at  = models.DateTimeField(default=timezone.now)
    updated_at  = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        """Return the canonical URL for a blog post detail view."""
        try:
            return reverse('blog:post_detail', args=[self.pk])
        except Exception:
            # Fallback to a simple path if URLconf isn't available during import-time
            return f"/posts/{self.pk}/"

class Comment(models.Model):
    post        = models.ForeignKey(BlogPost, on_delete=models.CASCADE, related_name='comments')
    author      = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True, related_name='comments')
    # anonymous commenters can provide a display name and email; if author is set,
    # email/name are optional and will be taken from the user object when available.
    name        = models.CharField(max_length=150, blank=True, null=True)
    email       = models.EmailField(blank=True, null=True)
    parent      = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies')
    content     = models.TextField()
    created_at  = models.DateTimeField(default=timezone.now)
    is_approved = models.BooleanField(default=False)
    approved_at = models.DateTimeField(blank=True, null=True)
    approved_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='approved_comments')

    class Meta:
        ordering = ('created_at',)

    def __str__(self):
        if self.author:
            return f"Comment by {self.author} on {self.post}"
        return f"Comment by {self.name or 'Anonymous'} on {self.post}"

    @property
    def display_name(self):
        """Return a display name for the comment without exposing email.

        - If comment has an author (registered user) prefer their full name, fall back to the email local part.
        - Else use provided name.
        - As a last resort return 'مهمان'.
        """
        if self.author:
            try:
                full = self.author.get_full_name()
            except Exception:
                full = ''
            if full:
                return full
            # fallback to local part of email
            if getattr(self.author, 'email', None):
                return self.author.email.split('@')[0]
        if self.name:
            return self.name
        return 'مهمان'
    

    def approve(self, user=None):
        """Mark this comment as approved by an admin user."""
        from django.utils import timezone as _tz
        self.is_approved = True
        self.approved_at = _tz.now()
        if user and getattr(user, 'is_authenticated', False):
            self.approved_by = user
        self.save()



