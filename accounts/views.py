from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.views import LoginView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, TemplateView
from django.views import View
from .forms import SignUpForm, LoginForm, UserUpdateForm, ProfileUpdateForm
from .models import Profile

class SignUpView(CreateView):
    """
    Handles user registration with optional avatar and logs the user in immediately.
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


class ProfileDetailView(LoginRequiredMixin, DetailView):
    """
    Displays the authenticated user's profile and authored workshops.
    """
    model = Profile
    template_name = 'accounts/profile.html'
    context_object_name = 'profile'

    def get_object(self):
        # Guarantee profile exists
        profile, _ = Profile.objects.get_or_create(user=self.request.user)
        return profile

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Authored workshops will be available once Workshop model is created
        if hasattr(self.request.user, 'workshops'):
            context['user_workshops'] = self.request.user.workshops.all().order_by('-session_date')
        else:
            context['user_workshops'] = []
        return context


class ProfileUpdateView(LoginRequiredMixin, View):
    """
    Allows user to edit their personal information and upload/replace profile photo.
    """
    template_name = 'accounts/profile_edit.html'

    def get(self, request, *args, **kwargs):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=profile)
        return render(request, self.template_name, {
            'u_form': u_form,
            'p_form': p_form,
            'profile': profile
        })

    def post(self, request, *args, **kwargs):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)

        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, "Your profile has been updated successfully.")
            return redirect('accounts:profile')

        messages.error(request, "Please review the errors below and try again.")
        return render(request, self.template_name, {
            'u_form': u_form,
            'p_form': p_form,
            'profile': profile
        })
