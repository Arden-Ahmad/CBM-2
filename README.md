# E-Library - Django Application

Aplikasi E-Library menggunakan Django web framework dengan fitur lengkap untuk mengelola koleksi buku digital.

## Fitur
- Login & Registrasi dengan validasi password
- Katalog buku dengan pagination, filter genre, dan favorit
- Upload buku PDF dengan konversi otomatis ke image (PyMuPDF)
- Preview buku halaman per halaman
- Detail buku dengan analisis kata kunci (scikit-learn TF-IDF)
- Profil pengguna dengan edit dan ubah password
- Pencarian buku berdasarkan judul, tahun, dan deskripsi

## Instalasi

### 1. Buat Virtual Environment
```bash
python -m venv venv
```

### 2. Aktifkan Virtual Environment
**Windows:**
```bash
venv\Scripts\activate
```
**Linux/Mac:**
```bash
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Migrasi Database
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Jalankan Server
```bash
python manage.py runserver
```

### 6. Buka Browser
Akses http://127.0.0.1:8000/

## Tech Stack
- Python 3
- Django
- SQLite
- Bootstrap 5
- PyMuPDF (konversi PDF ke image)
- scikit-learn (analisis kata kunci TF-IDF)
- VanillaJS
