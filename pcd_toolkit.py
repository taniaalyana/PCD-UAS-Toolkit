"""
PCD TOOLKIT UAS
Pengolahan piksel dan rumus diimplementasikan dengan Python murni.
Pillow hanya digunakan untuk membaca, menyimpan, dan menggambar/menampilkan berkas gambar.
Tidak menggunakan OpenCV atau NumPy.
"""

from PIL import Image, ImageDraw
from pathlib import Path
import math
import os

# ============================================================
# 1. INPUT, OUTPUT, DAN FUNGSI BANTU
# ============================================================

def load_image(path):
    """Membaca gambar dan mengubahnya ke RGB agar format kanal konsisten."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Gambar tidak ditemukan: {path}")
    try:
        return Image.open(path).convert("RGB")
    except Exception as exc:
        raise ValueError(f"File tidak dapat dibaca sebagai gambar: {path}") from exc


def save_image(img, filename, folder="results"):
    """Menyimpan citra ke folder hasil dan mengembalikan lokasi file."""
    Path(folder).mkdir(parents=True, exist_ok=True)
    path = Path(folder) / filename
    img.save(path)
    print(f"Hasil disimpan: {path}")
    return str(path)


def show_image(img, title="Citra"):
    """Menampilkan citra menggunakan penampil gambar bawaan Pillow."""
    print(title)
    img.show(title=title)


def compare_image(original, result, title="Perbandingan"):
    """Menyatukan citra asli dan hasil secara berdampingan untuk dibandingkan."""
    original = original.convert("RGB")
    result = result.convert("RGB")
    height = max(original.height, result.height)
    canvas = Image.new("RGB", (original.width + result.width, height + 35), "white")
    canvas.paste(original, (0, 35))
    canvas.paste(result, (original.width, 35))
    draw = ImageDraw.Draw(canvas)
    draw.text((8, 10), "Citra Asli", fill="black")
    draw.text((original.width + 8, 10), title, fill="black")
    canvas.show(title=title)
    return canvas


def show_multiple_images(images, titles=None):
    """Menyusun beberapa citra dalam satu baris untuk inspeksi visual."""
    if not images:
        return None
    titles = titles or [f"Hasil {i+1}" for i in range(len(images))]
    converted = [im.convert("RGB") for im in images]
    label_h = 30
    total_w = sum(im.width for im in converted)
    max_h = max(im.height for im in converted)
    canvas = Image.new("RGB", (total_w, max_h + label_h), "white")
    draw = ImageDraw.Draw(canvas)
    x = 0
    for im, title in zip(converted, titles):
        draw.text((x + 5, 8), str(title), fill="black")
        canvas.paste(im, (x, label_h))
        x += im.width
    canvas.show(title="Perbandingan beberapa citra")
    return canvas


def _clamp(value, low=0, high=255):
    return max(low, min(high, int(round(value))))


def _gray_value(pixel, method="ntsc"):
    r, g, b = pixel[:3]
    if method == "ntsc":
        return _clamp(0.299 * r + 0.587 * g + 0.114 * b)
    return _clamp((r + g + b) / 3)


def _to_gray(img, method="ntsc"):
    src = img.convert("RGB")
    out = Image.new("L", src.size)
    out.putdata([_gray_value(p, method) for p in src.getdata()])
    return out


def _gray_to_rgb(img):
    return img.convert("RGB")


def _convolve_gray(gray, kernel, divisor=None, offset=0):
    """Konvolusi manual pada citra grayscale; tepi diproses dengan replikasi piksel."""
    w, h = gray.size
    src = gray.load()
    kh, kw = len(kernel), len(kernel[0])
    cy, cx = kh // 2, kw // 2
    if divisor is None:
        divisor = sum(sum(row) for row in kernel)
        if divisor == 0:
            divisor = 1
    out = Image.new("L", (w, h))
    dst = out.load()
    for y in range(h):
        for x in range(w):
            total = 0.0
            for ky in range(kh):
                for kx in range(kw):
                    px = min(w - 1, max(0, x + kx - cx))
                    py = min(h - 1, max(0, y + ky - cy))
                    total += src[px, py] * kernel[ky][kx]
            dst[x, y] = _clamp(total / divisor + offset)
    return out


def _convolve_color(img, kernel, divisor=None, offset=0):
    """Konvolusi manual terpisah untuk kanal R, G, dan B."""
    src = img.convert("RGB")
    channels = []
    for channel_index in range(3):
        plane = Image.new("L", src.size)
        plane.putdata([p[channel_index] for p in src.getdata()])
        channels.append(_convolve_gray(plane, kernel, divisor, offset))
    out = Image.merge("RGB", tuple(channels))
    return out


# ============================================================
# 2. ANALISIS FORMAT HEADER DAN MATRIKS PIKSEL
# ============================================================

def image_info(img, source_path=None):
    """Menampilkan format, dimensi, mode, jumlah kanal, dan ukuran file."""
    print("=== INFORMASI CITRA ===")
    print(f"Dimensi       : {img.width} x {img.height} piksel")
    print(f"Mode          : {img.mode}")
    print(f"Jumlah kanal  : {len(img.getbands())}")
    print(f"Format file   : {img.format or 'Tidak tersedia (citra sudah diproses)'}")
    if source_path and Path(source_path).exists():
        print(f"Ukuran file   : {Path(source_path).stat().st_size} byte")
    print(f"Jumlah piksel : {img.width * img.height}")
    return {
        "width": img.width, "height": img.height,
        "mode": img.mode, "channels": len(img.getbands())
    }


def pixel_matrix(img, x_start=0, y_start=0, width=10, height=10, channel="RGB"):
    """Mencetak matriks piksel pada area kecil agar mudah diamati."""
    src = img.convert("RGB")
    x_end = min(src.width, x_start + width)
    y_end = min(src.height, y_start + height)
    if x_start < 0 or y_start < 0 or x_start >= src.width or y_start >= src.height:
        raise ValueError("Koordinat awal matriks berada di luar citra.")
    px = src.load()
    print(f"Matriks piksel ({channel}) dari ({x_start},{y_start})")
    for y in range(y_start, y_end):
        row = []
        for x in range(x_start, x_end):
            p = px[x, y]
            row.append(str(p) if channel.upper() == "RGB" else str(_gray_value(p)))
        print(" ".join(row))


# ============================================================
# 3. VISUALISASI HISTOGRAM
# ============================================================

def histogram_data(img, channel="gray"):
    """Menghitung frekuensi intensitas 0-255 secara manual."""
    hist = [0] * 256
    src = img.convert("RGB")
    for p in src.getdata():
        if channel.lower() == "r":
            value = p[0]
        elif channel.lower() == "g":
            value = p[1]
        elif channel.lower() == "b":
            value = p[2]
        else:
            value = _gray_value(p)
        hist[value] += 1
    return hist


def show_histogram(img, channel="gray", save_as=None):
    """Membuat histogram dengan menggambar batang menggunakan Pillow."""
    hist = histogram_data(img, channel)
    width, height = 768, 360
    margin = 35
    chart = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(chart)
    max_count = max(hist) or 1
    draw.line((margin, height-margin, width-10, height-margin), fill="black", width=1)
    draw.line((margin, 10, margin, height-margin), fill="black", width=1)
    for i, count in enumerate(hist):
        x = margin + int(i * (width - margin - 15) / 255)
        bar_h = int(count / max_count * (height - margin - 25))
        draw.line((x, height-margin, x, height-margin-bar_h), fill="black")
    draw.text((margin, 8), f"Histogram kanal: {channel}", fill="black")
    draw.text((margin, height-25), "0", fill="black")
    draw.text((width//2, height-25), "Intensitas", fill="black")
    draw.text((width-35, height-25), "255", fill="black")
    if save_as:
        save_image(chart, save_as)
    chart.show(title="Histogram")
    return hist, chart


# ============================================================
# 4. BRIGHTNESS, CONTRAST, NEGASI
# ============================================================

def brightness(img, value):
    """Brightness: s(x,y)=f(x,y)+k; hasil dibatasi pada 0-255."""
    src = img.convert("RGB")
    out = Image.new("RGB", src.size)
    out.putdata([tuple(_clamp(c + value) for c in p) for p in src.getdata()])
    return out


def contrast(img, factor):
    """Contrast: s= faktor * (rata-rata intensitas + selisih dari rata-rata)."""
    if factor < 0:
        raise ValueError("Faktor kontras tidak boleh negatif.")
    src = img.convert("RGB")
    pixels = list(src.getdata())
    mean = sum(sum(p) / 3 for p in pixels) / len(pixels)
    out = Image.new("RGB", src.size)
    out.putdata([tuple(_clamp(mean + factor * (c - mean)) for c in p) for p in pixels])
    return out


def negative(img):
    """Negasi: s=255-r untuk setiap kanal warna."""
    src = img.convert("RGB")
    out = Image.new("RGB", src.size)
    out.putdata([tuple(255-c for c in p) for p in src.getdata()])
    return out


# ============================================================
# 5. GRAYSCALE
# ============================================================

def grayscale_ntsc(img):
    """Grayscale NTSC: Y=0.299R+0.587G+0.114B."""
    return _to_gray(img, "ntsc")


def grayscale_average(img):
    """Grayscale rata-rata: Y=(R+G+B)/3."""
    return _to_gray(img, "average")


# ============================================================
# 6. THRESHOLDING DASAR
# ============================================================

def threshold(img, value=127):
    """Threshold tunggal: piksel >= T menjadi 255, selain itu 0."""
    gray = _to_gray(img)
    out = Image.new("L", gray.size)
    out.putdata([255 if p >= value else 0 for p in gray.getdata()])
    return out


def double_threshold(img, lower=80, upper=170):
    """Threshold ganda: rentang [lower,upper] putih, di luar rentang hitam."""
    if lower > upper:
        raise ValueError("Nilai lower harus <= upper.")
    gray = _to_gray(img)
    out = Image.new("L", gray.size)
    out.putdata([255 if lower <= p <= upper else 0 for p in gray.getdata()])
    return out


# ============================================================
# 7. FLIPPING, ROTASI, CROPPING, SCALING
# ============================================================

def flip_horizontal(img):
    """Pencerminan kiri-kanan secara manual."""
    src = img.convert("RGB")
    w, h = src.size
    a, b = src.load(), Image.new("RGB", (w, h)).load()
    out = Image.new("RGB", (w, h))
    dst = out.load()
    for y in range(h):
        for x in range(w):
            dst[w-1-x, y] = a[x, y]
    return out


def flip_vertical(img):
    """Pencerminan atas-bawah secara manual."""
    src = img.convert("RGB")
    w, h = src.size
    a = src.load()
    out = Image.new("RGB", (w, h))
    dst = out.load()
    for y in range(h):
        for x in range(w):
            dst[x, h-1-y] = a[x, y]
    return out


def rotate(img, angle):
    """Rotasi sudut kelipatan 90 derajat dengan pemetaan koordinat piksel."""
    angle = angle % 360
    if angle not in (0, 90, 180, 270):
        raise ValueError("Versi rotasi manual ini menerima 0, 90, 180, atau 270 derajat.")
    src = img.convert("RGB")
    w, h = src.size
    if angle == 0:
        return src.copy()
    if angle == 180:
        out = Image.new("RGB", (w, h))
        a, b = src.load(), out.load()
        for y in range(h):
            for x in range(w):
                b[w-1-x, h-1-y] = a[x, y]
        return out
    out = Image.new("RGB", (h, w))
    a, b = src.load(), out.load()
    for y in range(h):
        for x in range(w):
            if angle == 90:
                b[h-1-y, x] = a[x, y]
            else:
                b[y, w-1-x] = a[x, y]
    return out


def crop(img, x1, y1, x2, y2):
    """Memotong area dari koordinat kiri-atas (x1,y1) sampai kanan-bawah (x2,y2)."""
    if not (0 <= x1 < x2 <= img.width and 0 <= y1 < y2 <= img.height):
        raise ValueError("Koordinat crop tidak valid atau berada di luar citra.")
    return img.crop((x1, y1, x2, y2))


def resize(img, new_width, new_height):
    """Penskalaan nearest-neighbor manual menggunakan pemetaan koordinat."""
    if new_width <= 0 or new_height <= 0:
        raise ValueError("Ukuran baru harus positif.")
    src = img.convert("RGB")
    out = Image.new("RGB", (new_width, new_height))
    a, b = src.load(), out.load()
    for y in range(new_height):
        for x in range(new_width):
            sx = min(src.width-1, int(x * src.width / new_width))
            sy = min(src.height-1, int(y * src.height / new_height))
            b[x, y] = a[sx, sy]
    return out


def _copy_pixels(dst_pixels, src_img, offset_x=0, offset_y=0):
    """Menyalin piksel src_img ke kanvas tujuan secara manual pada posisi tertentu."""
    src = src_img.convert("RGB")
    px = src.load()
    for y in range(src.height):
        for x in range(src.width):
            dst_pixels[offset_x + x, offset_y + y] = px[x, y]


def _align_offset(container_size, item_size, align):
    if align in ("top", "left"):
        return 0
    if align == "center":
        return (container_size - item_size) // 2
    return container_size - item_size


def combine_horizontal(img1, img2, align="center", bg_color=(255, 255, 255)):
    """Menggabungkan dua citra berdampingan (kiri-kanan) pada satu kanvas."""
    if align not in ("top", "center", "bottom"):
        raise ValueError("Untuk combine_horizontal, align harus 'top', 'center', atau 'bottom'.")
    w1, h1 = img1.size
    w2, h2 = img2.size
    total_w = w1 + w2
    total_h = max(h1, h2)
    out = Image.new("RGB", (total_w, total_h), bg_color)
    dst = out.load()
    _copy_pixels(dst, img1, 0, _align_offset(total_h, h1, align))
    _copy_pixels(dst, img2, w1, _align_offset(total_h, h2, align))
    return out


def combine_vertical(img1, img2, align="center", bg_color=(255, 255, 255)):
    """Menggabungkan dua citra bertumpuk (atas-bawah) pada satu kanvas."""
    if align not in ("left", "center", "right"):
        raise ValueError("Untuk combine_vertical, align harus 'left', 'center', atau 'right'.")
    w1, h1 = img1.size
    w2, h2 = img2.size
    total_w = max(w1, w2)
    total_h = h1 + h2
    out = Image.new("RGB", (total_w, total_h), bg_color)
    dst = out.load()
    _copy_pixels(dst, img1, _align_offset(total_w, w1, align), 0)
    _copy_pixels(dst, img2, _align_offset(total_w, w2, align), h1)
    return out


# ============================================================
# 8. IMAGE BLENDING DAN DETEKSI GERAKAN
# ============================================================

def blend(img1, img2, alpha=0.5, beta=None):
    """Blending: g=alpha*f1+beta*f2. Ukuran kedua citra harus sama."""
    if img1.size != img2.size:
        raise ValueError("Ukuran kedua gambar harus sama untuk blending.")
    if beta is None:
        beta = 1 - alpha
    a, b = img1.convert("RGB"), img2.convert("RGB")
    out = Image.new("RGB", a.size)
    out.putdata([tuple(_clamp(alpha*x + beta*y) for x, y in zip(p, q))
                 for p, q in zip(a.getdata(), b.getdata())])
    return out


def motion_detection(frame1, frame2, threshold_value=25):
    """Deteksi gerakan sederhana dari selisih absolut dua frame grayscale."""
    if frame1.size != frame2.size:
        raise ValueError("Ukuran frame harus sama.")
    a, b = _to_gray(frame1), _to_gray(frame2)
    out = Image.new("L", a.size)
    out.putdata([255 if abs(x-y) >= threshold_value else 0
                 for x, y in zip(a.getdata(), b.getdata())])
    return out


# ============================================================
# 9. OPERASI LOGIKA
# ============================================================

def _check_same_size(img1, img2):
    if img1.size != img2.size:
        raise ValueError("Kedua citra harus memiliki dimensi yang sama.")


def bitwise_and(img1, img2):
    """Operasi AND bit-per-bit pada setiap kanal."""
    _check_same_size(img1, img2)
    a, b = img1.convert("RGB"), img2.convert("RGB")
    out = Image.new("RGB", a.size)
    out.putdata([tuple(x & y for x, y in zip(p, q))
                 for p, q in zip(a.getdata(), b.getdata())])
    return out


def bitwise_or(img1, img2):
    """Operasi OR bit-per-bit pada setiap kanal."""
    _check_same_size(img1, img2)
    a, b = img1.convert("RGB"), img2.convert("RGB")
    out = Image.new("RGB", a.size)
    out.putdata([tuple(x | y for x, y in zip(p, q))
                 for p, q in zip(a.getdata(), b.getdata())])
    return out


def bitwise_xor(img1, img2):
    """Operasi XOR bit-per-bit pada setiap kanal."""
    _check_same_size(img1, img2)
    a, b = img1.convert("RGB"), img2.convert("RGB")
    out = Image.new("RGB", a.size)
    out.putdata([tuple(x ^ y for x, y in zip(p, q))
                 for p, q in zip(a.getdata(), b.getdata())])
    return out


def bitwise_not(img):
    """Operasi NOT bit-per-bit, setara negasi untuk data 8-bit."""
    src = img.convert("RGB")
    out = Image.new("RGB", src.size)
    out.putdata([tuple(255 ^ c for c in p) for p in src.getdata()])
    return out


# ============================================================
# 10. OPERASI GLOBAL
# ============================================================

def global_operation(img, operation="histogram_equalization"):
    """
    Operasi global yang disediakan: histogram_equalization.
    Transformasi memakai histogram seluruh citra grayscale dan CDF.
    Jika definisi 'operasi global' pada modul dosen berbeda, kernel ini perlu disesuaikan.
    """
    if operation != "histogram_equalization":
        raise ValueError("Operasi yang tersedia: histogram_equalization")
    gray = _to_gray(img)
    hist = [0] * 256
    for value in gray.getdata():
        hist[value] += 1
    total = gray.width * gray.height
    cdf, running = [], 0
    for count in hist:
        running += count
        cdf.append(running)
    cdf_min = next((v for v in cdf if v > 0), 0)
    denom = total - cdf_min
    if denom <= 0:
        return gray
    lut = [_clamp((v-cdf_min) * 255 / denom) for v in cdf]
    out = Image.new("L", gray.size)
    out.putdata([lut[v] for v in gray.getdata()])
    return out


# ============================================================
# 11. EDGE DETECTION
# ============================================================

def roberts(img):
    """Operator Roberts menggunakan dua mask 2x2 dan magnitudo gradien."""
    g = _to_gray(img)
    w, h = g.size
    p = g.load()
    out = Image.new("L", (w, h))
    q = out.load()
    for y in range(h):
        for x in range(w):
            a = p[x, y]
            b = p[min(x+1,w-1), y]
            c = p[x, min(y+1,h-1)]
            d = p[min(x+1,w-1), min(y+1,h-1)]
            gx, gy = a-d, b-c
            q[x, y] = _clamp(math.sqrt(gx*gx + gy*gy))
    return out


def prewitt(img):
    """Operator Prewitt dengan mask horizontal dan vertikal 3x3."""
    gx = [[-1,0,1],[-1,0,1],[-1,0,1]]
    gy = [[1,1,1],[0,0,0],[-1,-1,-1]]
    return _gradient_magnitude(img, gx, gy)


def sobel(img):
    """Operator Sobel dengan mask horizontal dan vertikal 3x3."""
    gx = [[-1,0,1],[-2,0,2],[-1,0,1]]
    gy = [[1,2,1],[0,0,0],[-1,-2,-1]]
    return _gradient_magnitude(img, gx, gy)


def isotropic(img):
    """Operator isotropik: bobot diagonal sqrt(2), bobot sumbu 1."""
    s = math.sqrt(2)
    gx = [[-1,0,1],[-s,0,s],[-1,0,1]]
    gy = [[1,s,1],[0,0,0],[-1,-s,-1]]
    return _gradient_magnitude(img, gx, gy)


def _gradient_magnitude(img, gx, gy):
    gray = _to_gray(img)
    rx = _convolve_gray(gray, gx, divisor=1)
    ry = _convolve_gray(gray, gy, divisor=1)
    out = Image.new("L", gray.size)
    out.putdata([_clamp(math.sqrt(x*x+y*y))
                 for x, y in zip(rx.getdata(), ry.getdata())])
    return out


def laplacian(img):
    """Operator Laplacian menggunakan turunan kedua 4-tetangga."""
    kernel = [[0,-1,0],[-1,4,-1],[0,-1,0]]
    return _convolve_gray(_to_gray(img), kernel, divisor=1)


# ============================================================
# 12. SMOOTHING
# ============================================================

def smoothing_5(img):
    """Mask 5 titik: pusat dan empat tetangga, masing-masing bobot 1/5."""
    kernel = [[0,1,0],[1,1,1],[0,1,0]]
    return _convolve_color(img, kernel, divisor=5)


def smoothing_9(img):
    """Mask 9 titik 3x3 dengan bobot sama, masing-masing 1/9."""
    kernel = [[1,1,1],[1,1,1],[1,1,1]]
    return _convolve_color(img, kernel, divisor=9)


def smoothing_25(img):
    """Mask 25 titik 5x5 dengan bobot sama, masing-masing 1/25."""
    kernel = [[1]*5 for _ in range(5)]
    return _convolve_color(img, kernel, divisor=25)


# ============================================================
# 13. SHARPENING
# ============================================================

def sharpen(img):
    """Penajaman dengan kernel 3x3: pusat 9 dan delapan tetangga -1."""
    kernel = [[-1,-1,-1],[-1,9,-1],[-1,-1,-1]]
    return _convolve_color(img, kernel, divisor=1)


# ============================================================
# 14. REDUKSI NOISE DASAR
# ============================================================

def add_noise(img, amount=30, noise_type="salt_pepper", seed=None):
    """
    Menambahkan noise untuk pengujian.
    salt_pepper: sebagian piksel diubah menjadi hitam/putih.
    gaussian: gangguan acak pendekatan distribusi normal (Box-Muller).
    """
    import random
    rng = random.Random(seed)
    src = img.convert("RGB")
    out = Image.new("RGB", src.size)
    pixels = list(src.getdata())
    result = []
    for p in pixels:
        if noise_type == "salt_pepper":
            r = rng.random()
            if r < amount / 510:
                result.append((0,0,0))
            elif r < amount / 255:
                result.append((255,255,255))
            else:
                result.append(p)
        elif noise_type == "gaussian":
            vals = []
            for c in p:
                u1 = max(rng.random(), 1e-12)
                u2 = rng.random()
                z = math.sqrt(-2*math.log(u1))*math.cos(2*math.pi*u2)
                vals.append(_clamp(c + z*amount))
            result.append(tuple(vals))
        else:
            raise ValueError("noise_type: 'salt_pepper' atau 'gaussian'")
    out.putdata(result)
    return out


def noise_reduction(img, method="mean", kernel_size=3):
    """
    Reduksi noise dasar. Metode yang tersedia: mean, median, midpoint.
    Gaussian tersedia sebagai gaussian_filter() terpisah.
    """
    methods = {"mean": mean_filter, "median": median_filter, "midpoint": midpoint_filter}
    if method not in methods:
        raise ValueError("Pilih mean, median, atau midpoint.")
    return methods[method](img, kernel_size)


# ============================================================
# 15. EFEK EMBOSS
# ============================================================

def emboss(img):
    """Efek emboss dengan kernel diagonal dan offset 128 agar detail terlihat."""
    kernel = [[-2,-1,0],[-1,1,1],[0,1,2]]
    gray = _to_gray(img)
    return _convolve_gray(gray, kernel, divisor=1, offset=128)


# ============================================================
# 16. FILTER NOISE REDUCTION MANUAL
# (Disediakan sebagai pendukung materi reduksi noise dasar)
# ============================================================

def _validate_kernel_size(k):
    if k <= 0 or k % 2 == 0:
        raise ValueError("Ukuran kernel harus bilangan ganjil positif.")


def _neighborhood_values(src, x, y, k, channel):
    radius = k // 2
    vals = []
    for dy in range(-radius, radius+1):
        for dx in range(-radius, radius+1):
            xx = min(src.width-1, max(0, x+dx))
            yy = min(src.height-1, max(0, y+dy))
            vals.append(src.getpixel((xx,yy))[channel])
    return vals


def mean_filter(img, kernel_size=3):
    """Mean filter: nilai baru adalah jumlah tetangga dibagi jumlah sampel."""
    _validate_kernel_size(kernel_size)
    src = img.convert("RGB")
    out = Image.new("RGB", src.size)
    dst = out.load()
    for y in range(src.height):
        for x in range(src.width):
            dst[x,y] = tuple(_clamp(sum(_neighborhood_values(src,x,y,kernel_size,c)) /
                                     (kernel_size*kernel_size)) for c in range(3))
    return out


def median_filter(img, kernel_size=3):
    """Median filter: nilai baru adalah median dari intensitas tetangga."""
    _validate_kernel_size(kernel_size)
    src = img.convert("RGB")
    out = Image.new("RGB", src.size)
    dst = out.load()
    for y in range(src.height):
        for x in range(src.width):
            channels = []
            for c in range(3):
                vals = sorted(_neighborhood_values(src,x,y,kernel_size,c))
                channels.append(vals[len(vals)//2])
            dst[x,y] = tuple(channels)
    return out


def midpoint_filter(img, kernel_size=3):
    """Midpoint filter: nilai baru=(nilai maksimum+minimum)/2."""
    _validate_kernel_size(kernel_size)
    src = img.convert("RGB")
    out = Image.new("RGB", src.size)
    dst = out.load()
    for y in range(src.height):
        for x in range(src.width):
            channels = []
            for c in range(3):
                vals = _neighborhood_values(src,x,y,kernel_size,c)
                channels.append(_clamp((max(vals)+min(vals))/2))
            dst[x,y] = tuple(channels)
    return out


def gaussian_filter(img, kernel_size=3, sigma=1.0):
    """Gaussian filter: bobot kernel dihitung dari rumus Gaussian 2D."""
    _validate_kernel_size(kernel_size)
    if sigma <= 0:
        raise ValueError("Sigma harus lebih besar dari nol.")
    radius = kernel_size // 2
    kernel = []
    for y in range(-radius, radius+1):
        row = []
        for x in range(-radius, radius+1):
            value = math.exp(-(x*x+y*y)/(2*sigma*sigma)) / (2*math.pi*sigma*sigma)
            row.append(value)
        kernel.append(row)
    total = sum(sum(row) for row in kernel)
    kernel = [[v/total for v in row] for row in kernel]
    # Kernel desimal: konvolusi dihitung langsung agar tidak dibulatkan per kanal.
    src = img.convert("RGB")
    out = Image.new("RGB", src.size)
    a, b = src.load(), out.load()
    for y in range(src.height):
        for x in range(src.width):
            result = []
            for c in range(3):
                acc = 0.0
                for ky in range(kernel_size):
                    for kx in range(kernel_size):
                        xx = min(src.width-1, max(0, x+kx-radius))
                        yy = min(src.height-1, max(0, y+ky-radius))
                        acc += a[xx,yy][c] * kernel[ky][kx]
                result.append(_clamp(acc))
            b[x,y] = tuple(result)
    return out


# Alias untuk nama fungsi yang umum digunakan
rotate_image = rotate
resize_image = resize
negative_image = negative
