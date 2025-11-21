from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Movie, Show, Booking

# UserSerializer

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "password"]

    def create(self, validated_data):
        return User.objects.create_user(
            username=validated_data["username"],
            password=validated_data["password"]
        )

# MovieSerializer

class MovieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movie
        fields = "__all__"

class ShowSerializer(serializers.ModelSerializer):
    movie_title = serializers.CharField(source="movie.title", read_only=True)

    class Meta:
        model = Show
        fields = [
            "id",
            "movie",
            "movie_title",
            "screen_name",
            "date_time",
            "total_seats",
        ]

# BookingSerializer

class BookingSerializer(serializers.ModelSerializer):
    show_info = ShowSerializer(source="show", read_only=True)

    class Meta:
        model = Booking
        fields = [
            "id",
            "user",
            "show",
            "show_info",
            "seat_number",
            "status",
            "created_at",
        ]
        read_only_fields = ["user", "status", "created_at"]