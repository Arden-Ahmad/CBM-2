from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('', views.login_view, name='home'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),

    # Katalog
    path('katalog/', views.katalog_view, name='katalog'),

    # Book
    path('book/upload/', views.book_upload_view, name='book_upload'),
    path('book/<int:pk>/', views.book_detail_view, name='book_detail'),
    path('book/<int:pk>/preview/', views.book_preview_view, name='book_preview'),
    path('book/<int:pk>/edit/', views.book_edit_view, name='book_edit'),
    path('book/<int:pk>/delete/', views.book_delete_view, name='book_delete'),
    path('book/<int:pk>/favorite/', views.toggle_favorite_view, name='toggle_favorite'),
    path('book/<int:pk>/analyze/', views.book_analyze_view, name='book_analyze'),

    # Profile
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.profile_edit_view, name='profile_edit'),
    path('profile/change-password/', views.change_password_view, name='change_password'),
]
