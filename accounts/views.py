from django.shortcuts import render, redirect
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.views import LoginView
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import CreateView
from .forms import SignUpForm, LoginForm

class SignUpView(CreateView):
    """
    Handles user registration and logs the user in immediately upon success.
    """
    form_class = SignUpForm
    template_name = 'accounts/signup.html'
    success_url = reverse_lazy('workshops:workshop_list')

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('workshops:workshop_list')
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        user = form.save()
        auth_login(self.request, user)
        messages.success(self.request, f"Welcome to the Portal, {user.username}! Your account has been created.")
        return redirect(self.success_url)


class CustomLoginView(LoginView):
    """
    Handles user login with custom styled form and feedback messages.
    """
    form_class = LoginForm
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True

    def form_valid(self, form):
        messages.success(self.request, f"Welcome back, {form.get_user().username}!")
        return super().form_valid(form)


def logout_view(request):
    """
    Logs out the user and redirects to workshop list with notification.
    Accepts both POST and GET requests for usability.
    """
    if request.user.is_authenticated:
        username = request.user.username
        auth_logout(request)
        messages.info(request, f"You have been successfully logged out, {username}.")
    return redirect('workshops:workshop_list')


def profile_view(request):
    """Placeholder profile view to be expanded in Phase 3."""
    return redirect('workshops:workshop_list')

