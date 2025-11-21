from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from .models import Movie, Show, Booking
from django.utils import timezone
from datetime import timedelta

class MovieBookingTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user_data = {"username": "testuser", "password": "testpassword"}
        self.user = User.objects.create_user(**self.user_data)
        
        # Create Movie
        self.movie = Movie.objects.create(title="Test Movie", duration_minutes=120)
        
        # Create Show
        self.show = Show.objects.create(
            movie=self.movie,
            screen_name="Screen 1",
            date_time=timezone.now() + timedelta(days=1),
            total_seats=10
        )

    def test_signup(self):
        response = self.client.post("/api/signup/", {"username": "newuser", "password": "newpassword"})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username="newuser").exists())

    def test_login(self):
        response = self.client.post("/api/login/", self.user_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {response.data["access"]}')
        return response.data["access"]

    def test_list_movies(self):
        response = self.client.get("/api/movies/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_list_shows(self):
        response = self.client.get(f"/api/movies/{self.movie.id}/shows/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_book_seat(self):
        # Login first
        token = self.test_login()
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

        # Book seat 1
        response = self.client.post(f"/api/shows/{self.show.id}/book/", {"seat_number": 1})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Booking.objects.filter(show=self.show, seat_number=1).exists())

    def test_book_seat_already_booked(self):
        # Login first
        token = self.test_login()
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

        # Book seat 1
        self.client.post(f"/api/shows/{self.show.id}/book/", {"seat_number": 1})

        # Try booking seat 1 again
        response = self.client.post(f"/api/shows/{self.show.id}/book/", {"seat_number": 1})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["error"], "Seat already booked")

    def test_book_invalid_seat(self):
        # Login first
        token = self.test_login()
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

        # Try booking seat 100 (out of range)
        response = self.client.post(f"/api/shows/{self.show.id}/book/", {"seat_number": 100})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_cancel_booking(self):
        # Login first
        token = self.test_login()
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

        # Book seat 1
        booking_response = self.client.post(f"/api/shows/{self.show.id}/book/", {"seat_number": 1})
        booking_id = booking_response.data["id"]

        # Cancel booking
        response = self.client.post(f"/api/bookings/{booking_id}/cancel/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Verify status
        booking = Booking.objects.get(id=booking_id)
        self.assertEqual(booking.status, "cancelled")

    def test_cancel_other_user_booking(self):
        # Create another user and booking
        other_user = User.objects.create_user(username="other", password="password")
        other_booking = Booking.objects.create(user=other_user, show=self.show, seat_number=2)

        # Login as main user
        token = self.test_login()
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

        # Try to cancel other user's booking
        response = self.client.post(f"/api/bookings/{other_booking.id}/cancel/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
