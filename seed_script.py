import os
import django
from datetime import timedelta
from django.utils import timezone
import random

# Setup Django environment
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "moviebooking.settings")
django.setup()

from api.models import Movie, Show

def seed_data():
    print("Seeding data...")

    # Create Movies
    movies_data = [
        {"title": "Inception", "duration": 148},
        {"title": "The Dark Knight", "duration": 152},
        {"title": "Interstellar", "duration": 169},
        {"title": "Avengers: Endgame", "duration": 181},
        {"title": "The Matrix", "duration": 136},
    ]

    movies = []
    for m_data in movies_data:
        movie, created = Movie.objects.get_or_create(
            title=m_data["title"],
            defaults={"duration_minutes": m_data["duration"]}
        )
        if created:
            print(f"Created movie: {movie.title}")
        else:
            print(f"Movie already exists: {movie.title}")
        movies.append(movie)

    # Create Shows
    screens = ["Screen 1", "Screen 2", "IMAX"]
    start_time = timezone.now().replace(minute=0, second=0, microsecond=0) + timedelta(days=1)

    for movie in movies:
        # Create 3 shows for each movie
        for i in range(3):
            show_time = start_time + timedelta(hours=3*i)
            screen = random.choice(screens)
            
            show, created = Show.objects.get_or_create(
                movie=movie,
                screen_name=screen,
                date_time=show_time,
                defaults={"total_seats": 50}
            )
            
            if created:
                print(f"Created show for {movie.title} at {show_time} on {screen}")
            else:
                print(f"Show already exists for {movie.title}")

    print("Seeding complete!")

if __name__ == "__main__":
    seed_data()
