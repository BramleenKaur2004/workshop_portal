import os
from django.db import models
from django.contrib.auth.models import User
from django.templatetags.static import static
from .validators import validate_profile_image

class Profile(models.Model):
    """
    Extended user profile for postgraduate scholars, faculty, and colloquium coordinators.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    profile_image = models.ImageField(
        upload_to='profiles/',
        blank=True,
        null=True,
        validators=[validate_profile_image],
        help_text="Optional profile photo. Formats: JPG, PNG, WEBP. Max size: 2MB."
    )
    department_role = models.CharField(
        max_length=100,
        blank=True,
        default='Postgraduate Scholar',
        help_text="Academic role (e.g., MSc Student, PhD Researcher, Faculty Host)."
    )
    bio = models.TextField(
        blank=True,
        max_length=500,
        help_text="Short bio or research interests (up to 500 characters)."
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} Profile ({self.department_role})"

    @property
    def avatar_url(self):
        """
        Returns uploaded profile image URL, or default placeholder avatar.
        """
        if self.profile_image and hasattr(self.profile_image, 'url'):
            try:
                return self.profile_image.url
            except ValueError:
                return static('img/default-avatar.png')
        return static('img/default-avatar.png')
