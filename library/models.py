from django.contrib.auth.models import AbstractUser
from django.db import models
import os


class User(AbstractUser):
    """Custom user model with profile photo."""
    email = models.EmailField(unique=True)
    profile_photo = models.ImageField(upload_to='profiles/', blank=True, null=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return self.email


class Book(models.Model):
    """Model for books in the library."""
    GENRE_CHOICES = [
        ('fiksi', 'Fiksi'),
        ('komik', 'Komik'),
        ('motivasi', 'Motivasi'),
    ]

    title = models.CharField(max_length=255, verbose_name='Judul')
    description = models.TextField(verbose_name='Deskripsi', blank=True)
    author = models.CharField(max_length=255, verbose_name='Penulis')
    genre = models.CharField(max_length=20, choices=GENRE_CHOICES, verbose_name='Genre')
    year = models.IntegerField(verbose_name='Tahun Terbit')
    pdf_file = models.FileField(upload_to='books/pdf/', verbose_name='File PDF')
    thumbnail = models.ImageField(upload_to='books/thumbnails/', blank=True, null=True, verbose_name='Thumbnail')
    page_count = models.IntegerField(default=0, verbose_name='Jumlah Halaman')
    keywords = models.TextField(blank=True, verbose_name='Kata Kunci')
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='books')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def get_page_images_dir(self):
        """Return directory path for page images."""
        return os.path.join('books', 'pages', str(self.pk))

    def get_page_image_path(self, page_num):
        """Return relative path for a specific page image."""
        return os.path.join(self.get_page_images_dir(), f'page_{page_num}.png')


class Favorite(models.Model):
    """Model for user favorites."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='favorites')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'book')

    def __str__(self):
        return f"{self.user.email} - {self.book.title}"
