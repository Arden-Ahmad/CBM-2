from django import forms
from django.contrib.auth import get_user_model
from .models import Book

User = get_user_model()


class LoginForm(forms.Form):
    """Login form with email and password."""
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Email',
            'id': 'email',
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password',
            'id': 'password',
        })
    )


class RegistrationForm(forms.Form):
    """Registration form with email, password, and confirmation."""
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Email',
            'id': 'reg-email',
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password (min 8 karakter)',
            'id': 'reg-password',
        })
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Konfirmasi Password',
            'id': 'reg-confirm-password',
        })
    )

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password', '')
        confirm_password = cleaned_data.get('confirm_password', '')

        if password != confirm_password:
            raise forms.ValidationError('Konfirmasi password tidak sesuai.')

        if len(password) < 8:
            raise forms.ValidationError('Password minimal 8 karakter.')

        has_upper = any(c.isupper() for c in password)
        has_lower = any(c.islower() for c in password)
        has_digit = any(c.isdigit() for c in password)

        if not (has_upper and has_lower and has_digit):
            raise forms.ValidationError(
                'Password harus mengandung huruf besar, huruf kecil, dan angka.'
            )

        return cleaned_data

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Email sudah terdaftar.')
        return email


class BookUploadForm(forms.ModelForm):
    """Form for uploading a new book."""
    class Meta:
        model = Book
        fields = ['pdf_file', 'title', 'description', 'author', 'genre', 'year']
        widgets = {
            'pdf_file': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf',
                'id': 'pdf-file',
            }),
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Judul Buku',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Deskripsi Buku',
                'rows': 4,
            }),
            'author': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nama Penulis',
            }),
            'genre': forms.Select(attrs={
                'class': 'form-select',
            }),
            'year': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Tahun Terbit',
            }),
        }

    def clean_pdf_file(self):
        pdf_file = self.cleaned_data.get('pdf_file')
        if pdf_file:
            if not pdf_file.name.lower().endswith('.pdf'):
                raise forms.ValidationError('Hanya file PDF yang diperbolehkan.')
        return pdf_file


class BookEditForm(forms.ModelForm):
    """Form for editing an existing book."""
    pdf_file = forms.FileField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': '.pdf',
        }),
        label='File PDF (kosongkan jika tidak ingin mengubah)'
    )

    class Meta:
        model = Book
        fields = ['pdf_file', 'title', 'description', 'author', 'year']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Judul Buku',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Deskripsi Buku',
                'rows': 4,
            }),
            'author': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nama Penulis',
            }),
            'year': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Tahun Terbit',
            }),
        }

    def clean_pdf_file(self):
        pdf_file = self.cleaned_data.get('pdf_file')
        if pdf_file and not pdf_file.name.lower().endswith('.pdf'):
            raise forms.ValidationError('Hanya file PDF yang diperbolehkan.')
        return pdf_file


class ProfileEditForm(forms.ModelForm):
    """Form for editing user profile."""
    class Meta:
        model = User
        fields = ['profile_photo', 'first_name', 'email']
        widgets = {
            'profile_photo': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
            }),
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nama',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Email',
            }),
        }
        labels = {
            'first_name': 'Nama',
            'email': 'Email',
            'profile_photo': 'Foto Profil',
        }


class ChangePasswordForm(forms.Form):
    """Form for changing password."""
    old_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password Lama',
        }),
        label='Password Lama'
    )
    new_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password Baru',
        }),
        label='Password Baru'
    )
    confirm_new_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Konfirmasi Password Baru',
        }),
        label='Konfirmasi Password Baru'
    )

    def clean(self):
        cleaned_data = super().clean()
        new_password = cleaned_data.get('new_password', '')
        confirm = cleaned_data.get('confirm_new_password', '')

        if new_password != confirm:
            raise forms.ValidationError('Konfirmasi password baru tidak sesuai.')

        if len(new_password) < 8:
            raise forms.ValidationError('Password minimal 8 karakter.')

        has_upper = any(c.isupper() for c in new_password)
        has_lower = any(c.islower() for c in new_password)
        has_digit = any(c.isdigit() for c in new_password)

        if not (has_upper and has_lower and has_digit):
            raise forms.ValidationError(
                'Password harus mengandung huruf besar, huruf kecil, dan angka.'
            )

        return cleaned_data
