import io
import os
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.exceptions import ValidationError
from PIL import Image
from accounts.models import Profile
from accounts.validators import validate_profile_image

def generate_test_image(format='PNG', size=(100, 100), color=(10, 80, 160)):
    """Creates an in-memory real image for testing."""
    buf = io.BytesIO()
    img = Image.new('RGB', size, color=color)
    img.save(buf, format=format)
    buf.seek(0)
    ext = 'jpg' if format.upper() == 'JPEG' else format.lower()
    return SimpleUploadedFile(f"test_avatar.{ext}", buf.read(), content_type=f"image/{ext}")

class AuthAndProfileTests(TestCase):
    """
    Unit tests for authentication, profiles, and strict image validation.
    """
    def setUp(self):
        self.user = User.objects.create_user(
            username='scholar1',
            email='scholar1@cs.department.edu',
            password='SecurePassword123!'
        )

    def test_profile_auto_created_via_signal(self):
        self.assertTrue(hasattr(self.user, 'profile'))
        self.assertIsInstance(self.user.profile, Profile)
        self.assertIn('default-avatar.png', self.user.profile.avatar_url)

    def test_signup_with_optional_profile_image(self):
        avatar = generate_test_image('PNG')
        response = self.client.post(reverse('accounts:signup'), {
            'username': 'newavataruser',
            'email': 'avataruser@cs.department.edu',
            'password1': 'SecurePass1234!',
            'password2': 'SecurePass1234!',
            'profile_image': avatar,
        })
        self.assertEqual(response.status_code, 302)
        new_user = User.objects.get(username='newavataruser')
        self.assertTrue(bool(new_user.profile.profile_image))
        self.assertIn('.png', new_user.profile.profile_image.name)

    def test_image_validator_valid_png_and_jpeg(self):
        png_img = generate_test_image('PNG')
        jpeg_img = generate_test_image('JPEG')
        # Should not raise
        validate_profile_image(png_img)
        validate_profile_image(jpeg_img)

    def test_image_validator_bad_extension(self):
        fake_file = SimpleUploadedFile("script.py", b"print('malicious')", content_type="text/plain")
        with self.assertRaises(ValidationError) as ctx:
            validate_profile_image(fake_file)
        self.assertIn("Unsupported file extension", str(ctx.exception))

    def test_image_validator_fake_image_content(self):
        # Has .jpg extension but content is plain text
        fake_jpg = SimpleUploadedFile("malicious.jpg", b"This is not a real image binary.", content_type="image/jpeg")
        with self.assertRaises(ValidationError) as ctx:
            validate_profile_image(fake_jpg)
        self.assertIn("not a valid or readable image", str(ctx.exception))

    def test_image_validator_oversized(self):
        # File larger than 2MB
        oversized_data = b"0" * (2 * 1024 * 1024 + 1024)
        oversized_file = SimpleUploadedFile("big.png", oversized_data, content_type="image/png")
        with self.assertRaises(ValidationError) as ctx:
            validate_profile_image(oversized_file)
        self.assertIn("Image file size cannot exceed 2 MB", str(ctx.exception))

    def test_profile_detail_view_authenticated(self):
        self.client.login(username='scholar1', password='SecurePassword123!')
        response = self.client.get(reverse('accounts:profile'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "scholar1")
        self.assertContains(response, "Academic &amp; Contact Details")

    def test_profile_detail_view_unauthenticated_redirects(self):
        response = self.client.get(reverse('accounts:profile'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response.url)

    def test_profile_edit_and_image_replacement_cleans_old_image(self):
        self.client.login(username='scholar1', password='SecurePassword123!')
        
        # 1. Upload first image
        first_img = generate_test_image('PNG', color=(255, 0, 0))
        response = self.client.post(reverse('accounts:profile_edit'), {
            'first_name': 'Alan',
            'last_name': 'Turing',
            'email': 'scholar1@cs.department.edu',
            'department_role': 'Colloquium Coordinator',
            'bio': 'Theory of Computation and AI.',
            'profile_image': first_img
        })
        self.assertEqual(response.status_code, 302)
        self.user.profile.refresh_from_db()
        first_path = self.user.profile.profile_image.path
        self.assertTrue(os.path.exists(first_path))
        self.assertEqual(self.user.profile.department_role, 'Colloquium Coordinator')

        # 2. Upload replacement image
        second_img = generate_test_image('JPEG', color=(0, 255, 0))
        response = self.client.post(reverse('accounts:profile_edit'), {
            'first_name': 'Alan',
            'last_name': 'Turing',
            'email': 'scholar1@cs.department.edu',
            'department_role': 'Senior Fellow',
            'bio': 'Theory of Computation and AI.',
            'profile_image': second_img
        })
        self.assertEqual(response.status_code, 302)
        self.user.profile.refresh_from_db()
        second_path = self.user.profile.profile_image.path
        self.assertTrue(os.path.exists(second_path))

        # Check that old file was cleaned up from storage
        self.assertFalse(os.path.exists(first_path))


    def test_signup_validation_password_mismatch(self):
        response = self.client.post(reverse('accounts:signup'), {
            'username': 'mismatchuser',
            'email': 'mismatch@cs.department.edu',
            'password1': 'PassOne123!',
            'password2': 'PassTwo456!',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The two password fields")

    def test_signup_validation_invalid_email(self):
        response = self.client.post(reverse('accounts:signup'), {
            'username': 'bademailuser',
            'email': 'not-an-email',
            'password1': 'PassValid123!',
            'password2': 'PassValid123!',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Enter a valid email address.")

    def test_custom_404_page(self):
        response = self.client.get('/nonexistent-departmental-route/')
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "Page Not Found", status_code=404)
