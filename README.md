# PCD Image Processing Toolkit - UAS

Toolkit demonstrasi Pengolahan Citra Digital sampai dengan **Efek Emboss**.

## Prinsip implementasi

- Rumus dan proses pengolahan piksel ditulis manual menggunakan Python.
- Tidak menggunakan OpenCV atau NumPy.
- Pillow hanya digunakan untuk membaca/menulis file gambar serta menampilkan hasil.
- Semua fungsi mengembalikan citra hasil baru. Variabel `img` asli tidak diubah.

## Instalasi

```bash
python -m pip install -r requirements.txt
```

## Menjalankan

1. Letakkan gambar di folder `images/`, misalnya `gambar_uji.jpg`.
2. Pastikan `PATH_GAMBAR` pada `main.py` sesuai nama file.
3. Buka `main.py`.
4. Hapus tanda komentar `#` pada operasi yang ingin didemonstrasikan.
5. Jalankan:

```bash
python main.py
```

## Contoh pemanggilan

```python
import pcd_toolkit as pcd

img = pcd.load_image("images/gambar_uji.jpg")

hasil = pcd.grayscale_ntsc(img)
pcd.compare_image(img, hasil, "Grayscale NTSC")
pcd.save_image(hasil, "grayscale_ntsc.png")
```

## Daftar fungsi

- Analisis: `image_info`, `pixel_matrix`
- Histogram: `histogram_data`, `show_histogram`
- Intensitas: `brightness`, `contrast`, `negative`
- Grayscale: `grayscale_ntsc`, `grayscale_average`
- Threshold: `threshold`, `double_threshold`
- Geometri: `flip_horizontal`, `flip_vertical`, `rotate`, `crop`, `resize`, `combine_horizontal`, `combine_vertical`
- Penggabungan: `blend`, `motion_detection`
- Logika: `bitwise_and`, `bitwise_or`, `bitwise_xor`, `bitwise_not`
- Global: `global_operation` (equalisasi histogram)
- Tepi: `roberts`, `prewitt`, `sobel`, `isotropic`, `laplacian`
- Smoothing: `smoothing_5`, `smoothing_9`, `smoothing_25`
- Penajaman: `sharpen`
- Noise: `add_noise`, `noise_reduction`, `mean_filter`, `median_filter`, `midpoint_filter`, `gaussian_filter`
- Efek: `emboss`

## Catatan akademik

1. `rotate()` pada implementasi manual ini mendukung sudut 0, 90, 180, dan 270 derajat.
2. `resize()` menggunakan nearest-neighbor.
3. Definisi "Operasi Global" dapat berbeda antar modul. Implementasi saat ini menggunakan histogram equalization. Cocokkan dengan definisi pada materi dosen.
4. Noise reduction pada daftar materi sampai emboss hanya disiapkan sebagai operasi dasar; fungsi mean, median, midpoint, dan Gaussian juga tersedia sebagai fungsi pendukung. Jika dosen membatasi cakupan benar-benar sampai emboss, fokus demo pada materi 1-20.
5. Pillow merupakan pustaka I/O gambar, bukan pustaka algoritma pengolahan citra. Jika dosen melarang seluruh library tanpa pengecualian, diperlukan format input piksel mentah atau decoder gambar buatan sendiri. Untuk penggunaan file JPG/PNG normal, Pillow diperlukan agar file dapat dibaca.
