from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

class AuthTests(TestCase):
    """
    Test user registration, authentication, and logout flows.
    """
    def setUp(self):
        self.user = User.objects.create_user(
            username='existinguser',
            email='existing@cs.department.edu',
            password='ComplexPassword123!'
        )

    def test_signup_page_status_code(self):
        response = self.client.get(reverse('accounts:signup'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Create Scholar Account")

    def test_signup_successful(self):
        response = self.client.post(reverse('accounts:signup'), {
            'username': 'newscholar',
            'email': 'newscholar@cs.department.edu',
            'password1': 'StrongPass1234!',
            'password2': 'StrongPass1234!',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='newscholar').exists())

    def test_signup_duplicate_email(self):
        response = self.client.post(reverse('accounts:signup'), {
            'username': 'anotheruser',
            'email': 'existing@cs.department.edu',
            'password1': 'StrongPass1234!',
            'password2': 'StrongPass1234!',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='anotheruser').exists())
        self.assertContains(response, "An account with this email address already exists.")

    def test_login_page_status_code(self):
        response = self.client.get(reverse('accounts:login'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Department Portal Login")

    def test_login_successful(self):
        response = self.client.post(reverse('accounts:login'), {
            'username': 'existinguser',
            'password': 'ComplexPassword123!'
        })
        self.assertEqual(response.status_code, 302)

    def test_login_invalid_credentials(self):
        response = self.client.post(reverse('accounts:login'), {
            'username': 'existinguser',
            'password': 'WrongPassword999'
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Please enter a correct username and password")

    def test_logout_view(self):
        self.client.login(username='existinguser', password='ComplexPassword123!')
        response = self.client.post(reverse('accounts:logout'))
        self.assertEqual(response.status_code, 302)
        # Verify user is logged out
        response_check = self.client.get(reverse('accounts:login'))
        self.assertFalse(response_check.context['user'].is_authenticated)
