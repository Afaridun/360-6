from django.shortcuts import redirect
from django.contrib.auth import login
from django.urls import reverse_lazy
from django.views.generic.edit import FormView
from django.contrib.auth import views as auth_views

from .forms import RegistrationForm, LoginForm


class RegisterView(FormView):
	"""Class-based registration view using RegistrationForm.

	On successful registration the user is created and automatically logged in.
	"""
	template_name = 'accounts/register.html'
	form_class = RegistrationForm
	success_url = reverse_lazy('blog:post_list')

	def form_valid(self, form):
		user = form.save()
		# auto-login
		login(self.request, user)
		return super().form_valid(form)


class LoginView(auth_views.LoginView):
	"""Wrap Django's built-in LoginView to use our LoginForm and template."""
	template_name = 'accounts/login.html'
	authentication_form = LoginForm


class LogoutView(auth_views.LogoutView):
	next_page = reverse_lazy('blog:post_list')
