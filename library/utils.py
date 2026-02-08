"""Utility functions for PDF processing and text analysis."""
import os
import fitz  # PyMuPDF
from django.conf import settings


def convert_pdf_to_images(pdf_path, book_id):
    """
    Convert PDF file to page images using PyMuPDF.
    Returns the number of pages and the thumbnail path.
    """
    pages_dir = os.path.join(settings.MEDIA_ROOT, 'books', 'pages', str(book_id))
    os.makedirs(pages_dir, exist_ok=True)

    doc = fitz.open(pdf_path)
    page_count = len(doc)
    thumbnail_path = None

    for page_num in range(page_count):
        page = doc.load_page(page_num)
        # Render at 2x resolution for better quality
        mat = fitz.Matrix(2, 2)
        pix = page.get_pixmap(matrix=mat)
        image_filename = f'page_{page_num + 1}.png'
        image_path = os.path.join(pages_dir, image_filename)
        pix.save(image_path)

        # First page as thumbnail
        if page_num == 0:
            thumb_dir = os.path.join(settings.MEDIA_ROOT, 'books', 'thumbnails')
            os.makedirs(thumb_dir, exist_ok=True)
            thumb_filename = f'thumb_{book_id}.png'
            thumb_full_path = os.path.join(thumb_dir, thumb_filename)
            # Render thumbnail at lower res
            thumb_mat = fitz.Matrix(1, 1)
            thumb_pix = page.get_pixmap(matrix=thumb_mat)
            thumb_pix.save(thumb_full_path)
            thumbnail_path = os.path.join('books', 'thumbnails', thumb_filename)

    doc.close()
    return page_count, thumbnail_path


def delete_book_images(book_id):
    """Delete all page images and thumbnail for a book."""
    pages_dir = os.path.join(settings.MEDIA_ROOT, 'books', 'pages', str(book_id))
    if os.path.exists(pages_dir):
        for f in os.listdir(pages_dir):
            os.remove(os.path.join(pages_dir, f))
        os.rmdir(pages_dir)

    thumb_path = os.path.join(settings.MEDIA_ROOT, 'books', 'thumbnails', f'thumb_{book_id}.png')
    if os.path.exists(thumb_path):
        os.remove(thumb_path)


def extract_text_from_pdf(pdf_path):
    """Extract all text from a PDF file."""
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()
    return text


def analyze_keywords(text, num_keywords=20):
    """
    Analyze text and extract important keywords using TF-IDF (scikit-learn).
    Returns a list of important keywords.
    """
    from sklearn.feature_extraction.text import TfidfVectorizer
    import re

    if not text or len(text.strip()) < 10:
        return []

    # Clean text
    text = re.sub(r'[^\w\s]', ' ', text)
    text = re.sub(r'\d+', '', text)
    text = re.sub(r'\s+', ' ', text).strip()

    if len(text.split()) < 5:
        return []

    # Indonesian stop words
    stop_words_id = [
        'dan', 'di', 'ke', 'dari', 'yang', 'ini', 'itu', 'dengan', 'untuk',
        'pada', 'adalah', 'dalam', 'tidak', 'akan', 'juga', 'atau', 'ada',
        'mereka', 'telah', 'saya', 'kami', 'kita', 'oleh', 'sebagai', 'bisa',
        'dapat', 'sudah', 'lebih', 'sangat', 'lagi', 'seperti', 'karena',
        'hanya', 'setelah', 'saat', 'antara', 'masih', 'banyak', 'tetapi',
        'maka', 'namun', 'begitu', 'bahwa', 'secara', 'tersebut', 'ia',
        'nya', 'hal', 'pun', 'lain', 'apa', 'semua', 'serta', 'menjadi',
        'kata', 'bila', 'mana', 'kali', 'hingga', 'tanpa', 'belum', 'sebuah',
        'seorang', 'tiap', 'bagi', 'selama', 'the', 'and', 'to', 'of', 'in',
        'is', 'it', 'that', 'was', 'for', 'on', 'are', 'with', 'this', 'be',
        'as', 'an', 'have', 'had', 'has', 'but', 'not', 'you', 'all', 'can',
        'her', 'his', 'one', 'our', 'out', 'he', 'she', 'they', 'we', 'by',
        'so', 'if', 'at', 'or', 'my', 'do', 'no', 'up', 'what', 'which',
        'their', 'them', 'been', 'would', 'each', 'make', 'about', 'how',
        'than', 'its', 'may', 'after', 'other', 'could', 'two', 'more',
    ]

    try:
        # Split text into sentences/chunks for TF-IDF
        sentences = re.split(r'[.!?\n]+', text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 10]

        if len(sentences) < 2:
            sentences = [text[i:i+200] for i in range(0, len(text), 200)]

        if len(sentences) < 2:
            return []

        vectorizer = TfidfVectorizer(
            max_features=100,
            stop_words=stop_words_id,
            min_df=1,
            max_df=0.95,
            token_pattern=r'(?u)\b[a-zA-Z]{3,}\b'
        )

        tfidf_matrix = vectorizer.fit_transform(sentences)
        feature_names = vectorizer.get_feature_names_out()

        # Get average TF-IDF scores
        avg_scores = tfidf_matrix.mean(axis=0).A1
        top_indices = avg_scores.argsort()[-num_keywords:][::-1]

        keywords = [feature_names[i] for i in top_indices if avg_scores[i] > 0]
        return keywords

    except Exception:
        return []
