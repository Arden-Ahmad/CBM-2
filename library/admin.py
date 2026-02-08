from django.contrib import admin
from .models import User, Book, Favorite


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('email', 'username', 'first_name', 'is_active')
    search_fields = ('email', 'username')


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'genre', 'year', 'page_count', 'uploaded_by')
    list_filter = ('genre', 'year')
    search_fields = ('title', 'author', 'description')


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'book', 'created_at')
