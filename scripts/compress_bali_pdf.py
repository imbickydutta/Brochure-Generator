"""Compress embedded photos while preserving PDF text, vectors and placement."""
import io
from pathlib import Path

import fitz
from PIL import Image


def compress_pdf(
    path,
    profiles=((1100, 68), (1050, 62), (1000, 60), (950, 58)),
    *,
    jpeg_only=False,
    subsampling=-1,
):
    path = Path(path)
    original = path.read_bytes()
    candidate = path.with_suffix('.compressed.pdf')
    for size, quality in profiles:
        with fitz.open(stream=original, filetype='pdf') as doc:
            images = {i[0]: i for page in doc for i in page.get_images(full=True)}
            for xref, info in images.items():
                # Preserve transparent logos and small artwork losslessly.
                if info[1] or max(info[2:4]) < 700:
                    continue
                embedded = doc.extract_image(xref)
                if jpeg_only and embedded['ext'] != 'jpeg':
                    continue
                with Image.open(io.BytesIO(embedded['image'])) as raw:
                    photo = raw.convert('RGB')
                photo.thumbnail((size, size), Image.Resampling.LANCZOS)
                data = io.BytesIO()
                photo.save(data, format='JPEG', quality=quality, optimize=True, subsampling=subsampling)
                doc.update_object(xref, f'<< /Type /XObject /Subtype /Image '
                                  f'/Width {photo.width} /Height {photo.height} '
                                  '/ColorSpace /DeviceRGB /BitsPerComponent 8 >>')
                doc.update_stream(xref, data.getvalue(), compress=False)
                doc.xref_set_key(xref, 'Filter', '/DCTDecode')
            doc.save(candidate, garbage=4, deflate=True, deflate_fonts=True)
        print(f'Photo compression {size}px / {quality}: {candidate.stat().st_size / 1e6:.2f} MB')
        if candidate.stat().st_size <= 6_000_000:
            break
    with fitz.open(stream=original, filetype='pdf') as before, fitz.open(candidate) as after:
        assert len(before) == len(after)
        assert all(a.get_text() == b.get_text() and a.rect == b.rect
                   for a, b in zip(before, after))
    candidate.replace(path)


if __name__ == '__main__':
    compress_pdf(Path(__file__).resolve().parents[1] /
                 'output/bali/Bali with Nusa Penida - Bidesh and Beyond - Feb. 2027.pdf')
