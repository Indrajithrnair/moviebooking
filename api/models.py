from django.db import models
from django.contrib.auth.models import User
from django.db.models import PositiveIntegerField

# Movie: title, duration_minutes

class Movie(models.Model):
    title = models.CharField(max_length=225)
    duration_minutes = PositiveIntegerField()

    def __str__(self):
        return self.title

# Show: movie (FK), screen_name, date_time, total_seats

class Show(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="shows")
    screen_name = models.CharField(max_length=100)
    date_time = models.DateTimeField()
    total_seats = PositiveIntegerField()

    def __str__(self):
        return self.screen_name

# Booking: user (FK), show (FK), seat_number, status (booked/cancelled), created_at

class Booking(models.Model):

    STATUS_CHOICE = (
        ("booked", "Booked"),
        ("cancelled", "Cancelled")
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="bookings")
    show = models.ForeignKey(Show, on_delete=models.CASCADE, related_name="bookings")
    status = models.CharField(max_length=20, choices=STATUS_CHOICE, default="booked")
    created_at = models.DateTimeField(auto_now_add=True)
    seat_number = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.user.username} | {self.show} | Seat {self.seat_number}"
