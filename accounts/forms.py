from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import Profile
from .validators import validate_profile_image

class SignUpForm(UserCreationForm):
    """
    Form for user registration enforcing valid institutional email and optional profile photo.
    """
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'scholar@cs.department.edu',
            'required': 'required',
            'autocomplete': 'email'
        }),
        help_text="Required. Provide your institutional or departmental email."
    )
    profile_image = forms.ImageField(
        required=False,
        validators=[validate_profile_image],
        widget=forms.FileInput(attrs={
            'class': 'form-control-file',
            'accept': 'image/jpeg,image/png,image/webp'
        }),
        help_text="Optional profile photo (JPG, PNG, WEBP, max 2MB)."
    )

    class Meta:
        model = User
        fields = ('username', 'email')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Enter username',
            'required': 'required',
            'autocomplete': 'username'
        })
        if 'password1' in self.fields:
            self.fields['password1'].widget.attrs.update({
                'class': 'form-control',
                'placeholder': 'Choose password',
                'required': 'required'
            })
        if 'password2' in self.fields:
            self.fields['password2'].widget.attrs.update({
                'class': 'form-control',
                'placeholder': 'Confirm password',
                'required': 'required'
            })

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email address already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=commit)
        profile_img = self.cleaned_data.get('profile_image')
        if commit and profile_img:
            # Profile is created via signal, then image attached
            profile = user.profile
            profile.profile_image = profile_img
            profile.save()
        return user


class LoginForm(AuthenticationForm):
    """
    Custom styled login form.
    """
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your username',
            'required': 'required',
            'autocomplete': 'username',
            'autofocus': 'autofocus'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your password',
            'required': 'required',
            'autocomplete': 'current-password'
        })
    )


class UserUpdateForm(forms.ModelForm):
    """
    Form for updating basic user information.
    """
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'required': 'required'})
    )
    first_name = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'})
    )
    last_name = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'})
    )

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = kwargs.get('instance')

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        query = User.objects.filter(email__iexact=email)
        if self.user:
            query = query.exclude(pk=self.user.pk)
        if query.exists():
            raise forms.ValidationError("This email address is already in use by another user.")
        return email


class ProfileUpdateForm(forms.ModelForm):
    """
    Form for updating profile image and biographical information.
    """
    profile_image = forms.ImageField(
        required=False,
        validators=[validate_profile_image],
        widget=forms.FileInput(attrs={
            'class': 'form-control-file',
            'accept': 'image/jpeg,image/png,image/webp'
        }),
        help_text="Formats: JPG, PNG, WEBP. Max size: 2MB."
    )

    class Meta:
        model = Profile
        fields = ('department_role', 'bio', 'profile_image')
        widgets = {
            'department_role': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., MSc Researcher'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Research focus, topics of interest...'}),
        }
