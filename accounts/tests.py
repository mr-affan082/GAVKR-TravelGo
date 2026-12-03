from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User


class AccountsTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.register_url = reverse('accounts:register')
        self.login_url = reverse('accounts:login')
        self.logout_url = reverse('accounts:logout')
        self.profile_url = reverse('accounts:profile')

    def test_user_registration_success(self):
        response = self.client.post(self.register_url, {
            'full_name': 'Meena Sundaram',
            'email': 'meena@example.com',
            'phone_number': '+91 98401 12345',
            'city': 'Madurai',
            'password': 'SecurePassword123!',
            'confirm_password': 'SecurePassword123!',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(email='meena@example.com').exists())
        user = User.objects.get(email='meena@example.com')
        self.assertEqual(user.first_name, 'Meena')
        self.assertEqual(user.last_name, 'Sundaram')
        self.assertEqual(user.profile.phone_number, '+91 98401 12345')

    def test_duplicate_registration_fails(self):
        User.objects.create_user(username='test@example.com', email='test@example.com', password='password123')
        response = self.client.post(self.register_url, {
            'full_name': 'Duplicate User',
            'email': 'test@example.com',
            'phone_number': '1234567890',
            'password': 'password123',
            'confirm_password': 'password123',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context['form'], 'email', 'An account with this email address already exists.')

    def test_user_login_and_logout(self):
        user = User.objects.create_user(username='loginuser', email='login@example.com', password='password123')
        # Login with email
        response = self.client.post(self.login_url, {
            'username': 'login@example.com',
            'password': 'password123'
        })
        self.assertEqual(response.status_code, 302)
        self.assertIn('_auth_user_id', self.client.session)

        # Logout
        response = self.client.get(self.logout_url)
        self.assertEqual(response.status_code, 302)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_profile_update(self):
        user = User.objects.create_user(username='profileuser', email='prof@example.com', password='password123')
        self.client.login(username='profileuser', password='password123')
        response = self.client.post(self.profile_url, {
            'first_name': 'UpdatedFirst',
            'last_name': 'UpdatedLast',
            'email': 'prof@example.com',
            'phone_number': '9998887776',
            'city': 'Coimbatore',
            'preferred_transport': 'BUS',
        })
        self.assertEqual(response.status_code, 302)
        user.refresh_from_db()
        self.assertEqual(user.first_name, 'UpdatedFirst')
        self.assertEqual(user.profile.city, 'Coimbatore')
