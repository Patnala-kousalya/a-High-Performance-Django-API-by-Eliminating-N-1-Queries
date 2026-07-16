import random
from django.core.management.base import BaseCommand
from django.db import transaction
from faker import Faker
from blog.models import Author, Post, Comment


class Command(BaseCommand):
    help = 'Seeds the database with 20 Authors, 200 Posts, and 2000 Comments using Faker.'

    @transaction.atomic
    def handle(self, *args, **options) -> None:
        self.stdout.write("Clearing existing data...")
        Comment.objects.all().delete()
        Post.objects.all().delete()
        Author.objects.all().delete()

        fake = Faker()
        Faker.seed(42)  # Seed Faker for reproducibility
        random.seed(42)

        self.stdout.write("Creating 20 Authors...")
        authors = []
        for _ in range(20):
            authors.append(
                Author(
                    name=fake.unique.name(),
                    bio=fake.text(max_nb_chars=200)
                )
            )
        Author.objects.bulk_create(authors)
        db_authors = list(Author.objects.all())

        self.stdout.write("Creating 200 Posts (10 per Author)...")
        posts = []
        for author in db_authors:
            for _ in range(10):
                posts.append(
                    Post(
                        author=author,
                        title=fake.sentence(nb_words=6),
                        content=fake.paragraph(nb_sentences=5),
                        views=random.randint(100, 1000)
                    )
                )
        Post.objects.bulk_create(posts)
        db_posts = list(Post.objects.all())

        self.stdout.write("Creating 2000 Comments (10 per Post)...")
        comments = []
        for post in db_posts:
            for _ in range(10):
                comments.append(
                    Comment(
                        post=post,
                        author_name=fake.name(),
                        body=fake.text(max_nb_chars=150)
                    )
                )
        Comment.objects.bulk_create(comments)

        self.stdout.write(self.style.SUCCESS("Successfully seeded 20 authors, 200 posts, and 2000 comments!"))
