from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth.models import User

from .serializers import UserSerializer, MovieSerializer, ShowSerializer, BookingSerializer
from .models import Movie, Show, Booking

# Authentication Views

# Signup View

class SignupView(APIView):
    def post(self, request):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "User created successfully"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# Login View

class LoginView(APIView):
    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")

        if not username or not password:
            return Response({"error": "Username and password required"}, status=400)

        user = User.objects.filter(username=username).first()
        if user is None or not user.check_password(password):
            return Response({"error": "Invalid credentials"}, status=400)

        refresh = RefreshToken.for_user(user)

        return Response({
            "message": "Login successful",
            "access": str(refresh.access_token),
            "refresh": str(refresh)
        }, status=200)

# Movie Views

class MovieListView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        movies = Movie.objects.all()
        serializer = MovieSerializer(movies, many=True)
        return Response(serializer.data)

class MovieShowsView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, movie_id):
        shows = Show.objects.filter(movie_id=movie_id)
        if not shows.exists():
            return Response({"error": "No shows found for this movie"}, status=404)

        serializer = ShowSerializer(shows, many=True)
        return Response(serializer.data)


# Booking Views

class BookSeatView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, show_id):
        seat_number = request.data.get("seat_number")

        if not seat_number:
            return Response({"error": "seat_number is required"}, status=400)

        try:
            seat_number = int(seat_number)
        except ValueError:
            return Response({"error": "seat_number must be an integer"}, status=400)

        from django.db import transaction

        try:
            with transaction.atomic():
                # Lock the show row to prevent concurrent bookings for the same show
                # Note: Ideally we should lock specific seats, but since we don't have a Seat model,
                # locking the Show is a safe way to ensure consistency, though it reduces concurrency slightly.
                # A better approach for high concurrency would be a Seat model with a unique constraint.
                try:
                    show = Show.objects.select_for_update().get(id=show_id)
                except Show.DoesNotExist:
                    return Response({"error": "Show not found"}, status=404)

                # Validate seat number range
                if seat_number < 1 or seat_number > show.total_seats:
                    return Response({"error": "Invalid seat number"}, status=400)

                # Check if seat already booked
                if Booking.objects.filter(show=show, seat_number=seat_number, status="booked").exists():
                    return Response({"error": "Seat already booked"}, status=400)

                booking = Booking.objects.create(
                    user=request.user,
                    show=show,
                    seat_number=seat_number,
                    status="booked"
                )

                serializer = BookingSerializer(booking)
                return Response(serializer.data, status=201)
        except Exception as e:
            return Response({"error": str(e)}, status=500)


# List Bookings View

class MyBookingsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        bookings = Booking.objects.filter(user=request.user)
        serializer = BookingSerializer(bookings, many=True)
        return Response(serializer.data)

# Cancel Booking View

class CancelBookingView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, booking_id):
        try:
            booking = Booking.objects.get(id=booking_id)
        except Booking.DoesNotExist:
            return Response({"error": "Booking not found"}, status=404)

        if booking.user != request.user:
            return Response({"error": "You are not authorized to cancel this booking"}, status=403)

        booking.status = "cancelled"
        booking.save()

        return Response({"message": "Booking cancelled successfully"}, status=200)
    
