import os
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.conf import settings

from .models import Book, Favorite, User
from .forms import (
    LoginForm, RegistrationForm, BookUploadForm, BookEditForm,
    ProfileEditForm, ChangePasswordForm
)
from .utils import convert_pdf_to_images, delete_book_images, extract_text_from_pdf, analyze_keywords


# ============================================================
# AUTH VIEWS
# ============================================================

def login_view(request):
    """Login page."""
    if request.user.is_authenticated:
        return redirect('katalog')

    form = LoginForm()
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            user = authenticate(request, username=email, password=password)
            if user is not None:
                login(request, user)
                return redirect('katalog')
            else:
                messages.error(request, 'Email atau password salah.')
    return render(request, 'library/login.html', {'form': form})


def register_view(request):
    """Registration page."""
    if request.user.is_authenticated:
        return redirect('katalog')

    form = RegistrationForm()
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            username = email.split('@')[0]

            # Ensure unique username
            base_username = username
            counter = 1
            while User.objects.filter(username=username).exists():
                username = f"{base_username}{counter}"
                counter += 1

            user = User.objects.create_user(
                username=username,
                email=email,
                password=password
            )
            messages.success(request, 'Registrasi berhasil! Silakan login.')
            return redirect('login')
    return render(request, 'library/register.html', {'form': form})


@login_required
def logout_view(request):
    """Logout user."""
    logout(request)
    return redirect('login')


# ============================================================
# KATALOG VIEWS
# ============================================================

@login_required
def katalog_view(request):
    """Catalog page with filtering, search, and pagination."""
    books = Book.objects.all()

    # Search
    query = request.GET.get('q', '').strip()
    if query:
        books = books.filter(
            Q(title__icontains=query) |
            Q(year__icontains=query) |
            Q(description__icontains=query)
        )

    # Filter by genre
    genre = request.GET.get('genre', '').strip()
    if genre:
        books = books.filter(genre=genre)

    # Filter by favorite
    favorit = request.GET.get('favorit', '').strip()
    if favorit == '1':
        fav_book_ids = Favorite.objects.filter(user=request.user).values_list('book_id', flat=True)
        books = books.filter(id__in=fav_book_ids)

    # Get user's favorite book IDs for display
    user_fav_ids = set(
        Favorite.objects.filter(user=request.user).values_list('book_id', flat=True)
    )

    # Pagination - 5 books per page
    paginator = Paginator(books, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'query': query,
        'genre': genre,
        'favorit': favorit,
        'user_fav_ids': user_fav_ids,
        'genre_choices': Book.GENRE_CHOICES,
    }
    return render(request, 'library/katalog.html', context)


# ============================================================
# BOOK VIEWS
# ============================================================

@login_required
def book_detail_view(request, pk):
    """Book detail page."""
    book = get_object_or_404(Book, pk=pk)
    is_favorite = Favorite.objects.filter(user=request.user, book=book).exists()
    keywords = [kw.strip() for kw in book.keywords.split(',') if kw.strip()] if book.keywords else []

    context = {
        'book': book,
        'is_favorite': is_favorite,
        'keywords': keywords,
    }
    return render(request, 'library/book_detail.html', context)


@login_required
def book_preview_view(request, pk):
    """Book preview/reader page."""
    book = get_object_or_404(Book, pk=pk)
    page_num = int(request.GET.get('page', 1))

    if page_num < 1:
        page_num = 1
    if page_num > book.page_count:
        page_num = book.page_count

    page_image_url = settings.MEDIA_URL + f'books/pages/{book.pk}/page_{page_num}.png'

    context = {
        'book': book,
        'page_num': page_num,
        'page_image_url': page_image_url,
        'total_pages': book.page_count,
        'has_prev': page_num > 1,
        'has_next': page_num < book.page_count,
    }
    return render(request, 'library/book_preview.html', context)


@login_required
def book_upload_view(request):
    """Upload a new book."""
    form = BookUploadForm()
    if request.method == 'POST':
        form = BookUploadForm(request.POST, request.FILES)
        if form.is_valid():
            book = form.save(commit=False)
            book.uploaded_by = request.user
            book.save()

            # Convert PDF to images
            pdf_path = book.pdf_file.path
            page_count, thumbnail_path = convert_pdf_to_images(pdf_path, book.pk)
            book.page_count = page_count
            if thumbnail_path:
                book.thumbnail = thumbnail_path
            book.save()

            messages.success(request, 'Buku berhasil diupload!')
            return redirect('book_detail', pk=book.pk)
    return render(request, 'library/book_upload.html', {'form': form})


@login_required
def book_edit_view(request, pk):
    """Edit an existing book."""
    book = get_object_or_404(Book, pk=pk)
    form = BookEditForm(instance=book)

    if request.method == 'POST':
        form = BookEditForm(request.POST, request.FILES, instance=book)
        if form.is_valid():
            book = form.save(commit=False)

            # If new PDF uploaded, reconvert
            if 'pdf_file' in request.FILES:
                # Delete old images
                delete_book_images(book.pk)
                book.save()

                pdf_path = book.pdf_file.path
                page_count, thumbnail_path = convert_pdf_to_images(pdf_path, book.pk)
                book.page_count = page_count
                if thumbnail_path:
                    book.thumbnail = thumbnail_path

            book.save()
            messages.success(request, 'Buku berhasil diperbarui!')
            return redirect('book_detail', pk=book.pk)

    return render(request, 'library/book_edit.html', {'form': form, 'book': book})


@login_required
def book_delete_view(request, pk):
    """Delete a book."""
    book = get_object_or_404(Book, pk=pk)

    if request.method == 'POST':
        # Delete images
        delete_book_images(book.pk)

        # Delete PDF file
        if book.pdf_file and os.path.exists(book.pdf_file.path):
            os.remove(book.pdf_file.path)

        # Delete thumbnail
        if book.thumbnail and os.path.exists(book.thumbnail.path):
            os.remove(book.thumbnail.path)

        book.delete()
        messages.success(request, 'Buku berhasil dihapus!')
        return redirect('katalog')

    return redirect('book_detail', pk=pk)


@login_required
def toggle_favorite_view(request, pk):
    """Toggle favorite status for a book."""
    book = get_object_or_404(Book, pk=pk)
    favorite = Favorite.objects.filter(user=request.user, book=book)

    if favorite.exists():
        favorite.delete()
        is_favorite = False
    else:
        Favorite.objects.create(user=request.user, book=book)
        is_favorite = True

    # If AJAX request
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'is_favorite': is_favorite})

    # Redirect back
    next_url = request.GET.get('next', request.META.get('HTTP_REFERER', '/katalog/'))
    return redirect(next_url)


@login_required
def book_analyze_view(request, pk):
    """Analyze book text and extract keywords."""
    book = get_object_or_404(Book, pk=pk)

    try:
        pdf_path = book.pdf_file.path
        text = extract_text_from_pdf(pdf_path)
        keywords = analyze_keywords(text, num_keywords=20)

        if keywords:
            book.keywords = ', '.join(keywords)
            book.save()
            messages.success(request, f'Analisis berhasil! Ditemukan {len(keywords)} kata kunci.')
        else:
            messages.warning(request, 'Tidak dapat menemukan kata kunci dari buku ini.')
    except Exception as e:
        messages.error(request, f'Terjadi kesalahan saat menganalisis buku: {str(e)}')

    return redirect('book_detail', pk=pk)


# ============================================================
# PROFILE VIEWS
# ============================================================

@login_required
def profile_view(request):
    """User profile page."""
    return render(request, 'library/profile.html')


@login_required
def profile_edit_view(request):
    """Edit user profile."""
    form = ProfileEditForm(instance=request.user)

    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profil berhasil diperbarui!')
            return redirect('profile')

    return render(request, 'library/profile_edit.html', {'form': form})


@login_required
def change_password_view(request):
    """Change user password."""
    form = ChangePasswordForm()

    if request.method == 'POST':
        form = ChangePasswordForm(request.POST)
        if form.is_valid():
            old_password = form.cleaned_data['old_password']
            new_password = form.cleaned_data['new_password']

            if not request.user.check_password(old_password):
                messages.error(request, 'Password lama salah.')
            else:
                request.user.set_password(new_password)
                request.user.save()
                update_session_auth_hash(request, request.user)
                messages.success(request, 'Password berhasil diubah!')
                return redirect('profile')

    return render(request, 'library/change_password.html', {'form': form})
