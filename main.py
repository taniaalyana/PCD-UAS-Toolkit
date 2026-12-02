"""
MAIN DEMO UAS PCD
Edit bagian PILIH OPERASI sesuai instruksi dosen.
"""
import pcd_toolkit as pcd

# 1. Masukkan gambar yang ingin diuji ke folder images
PATH_GAMBAR = "images/gambar_uji.jpg"

# 2. Baca gambar sekali. Variabel img selalu menyimpan citra asli.
img = pcd.load_image(PATH_GAMBAR)

# 3. Informasi citra
pcd.image_info(img, PATH_GAMBAR)
pcd.show_image(img, "Citra Asli")

# ============================================================
# PILIH DAN AKTIFKAN OPERASI YANG DIMINTA DOSEN
# Hapus tanda komentar (#) pada operasi yang ingin dijalankan.
# ============================================================

# Histogram
# pcd.show_histogram(img, channel="gray")

# Brightness
# hasil = pcd.brightness(img, value=40)
# pcd.compare_image(img, hasil, "Brightness +40")
# pcd.save_image(hasil, "brightness.jpg")

# Contrast
# hasil = pcd.contrast(img, factor=1.5)
# pcd.compare_image(img, hasil, "Contrast 1.5")

# Negasi
# hasil = pcd.negative(img)
# pcd.compare_image(img, hasil, "Negasi")

# Grayscale
# hasil = pcd.grayscale_ntsc(img)
# pcd.compare_image(img, hasil, "Grayscale NTSC")
# hasil = pcd.grayscale_average(img)
# pcd.compare_image(img, hasil, "Grayscale Average")

# Thresholding
# hasil = pcd.threshold(img, value=127)
# pcd.compare_image(img, hasil, "Threshold 127")
# hasil = pcd.double_threshold(img, lower=80, upper=170)
# pcd.compare_image(img, hasil, "Double Threshold")

# Flipping dan rotasi
# hasil = pcd.flip_horizontal(img)
# pcd.compare_image(img, hasil, "Flip Horizontal")
# hasil = pcd.flip_vertical(img)
# pcd.compare_image(img, hasil, "Flip Vertical")
# hasil = pcd.rotate(img, 90)
# pcd.compare_image(img, hasil, "Rotasi 90 derajat")

# Cropping: x1, y1, x2, y2
# hasil = pcd.crop(img, 50, 50, 250, 250)
# pcd.compare_image(img, hasil, "Cropping")

# Contoh kombinasi: potong dua di tengah, putar kiri 90 derajat, gabung lagi
# mid_x = img.width // 2
# kiri = pcd.crop(img, 0, 0, mid_x, img.height)
# kanan = pcd.crop(img, mid_x, 0, img.width, img.height)
# kiri_rot = pcd.rotate(kiri, 90)
# hasil = pcd.combine_horizontal(kiri_rot, kanan, align="center", bg_color=(255, 255, 255))
# pcd.compare_image(img, hasil, "Potong + Rotate Kiri 90 + Gabung")
# pcd.save_image(hasil, "gabung_bintang.png")

# Scaling
# hasil = pcd.resize(img, 300, 200)
# pcd.compare_image(img, hasil, "Scaling")

# Image blending membutuhkan gambar kedua
# img2 = pcd.load_image("images/gambar_kedua.jpg")
# hasil = pcd.blend(img, img2, alpha=0.5, beta=0.5)
# pcd.compare_image(img, hasil, "Image Blending")

# Motion detection membutuhkan dua frame/gambar
# frame2 = pcd.load_image("images/frame_kedua.jpg")
# hasil = pcd.motion_detection(img, frame2, threshold_value=25)
# pcd.compare_image(img, hasil, "Motion Detection")

# Operasi logika membutuhkan dua gambar dengan ukuran sama
# img2 = pcd.load_image("images/gambar_kedua.jpg")
# hasil = pcd.bitwise_and(img, img2)
# pcd.compare_image(img, hasil, "Bitwise AND")

# Operasi global (histogram equalization)
# hasil = pcd.global_operation(img)
# pcd.compare_image(img, hasil, "Histogram Equalization")

# Edge detection
# hasil = pcd.roberts(img)
# pcd.compare_image(img, hasil, "Roberts")
# hasil = pcd.prewitt(img)
# pcd.compare_image(img, hasil, "Prewitt")
# hasil = pcd.sobel(img)
# pcd.compare_image(img, hasil, "Sobel")
# hasil = pcd.isotropic(img)
# pcd.compare_image(img, hasil, "Isotropic")
# hasil = pcd.laplacian(img)
# pcd.compare_image(img, hasil, "Laplacian")

# Smoothing
# hasil = pcd.smoothing_5(img)
# pcd.compare_image(img, hasil, "Smoothing 5 titik")
# hasil = pcd.smoothing_9(img)
# pcd.compare_image(img, hasil, "Smoothing 9 titik")
# hasil = pcd.smoothing_25(img)
# pcd.compare_image(img, hasil, "Smoothing 25 titik")

# Sharpening
# hasil = pcd.sharpen(img)
# pcd.compare_image(img, hasil, "Sharpening")

# Reduksi noise: tambahkan noise dahulu untuk demonstrasi
# noisy = pcd.add_noise(img, amount=30, noise_type="salt_pepper", seed=1)
# pcd.compare_image(img, noisy, "Salt and Pepper Noise")
# hasil = pcd.noise_reduction(noisy, method="median", kernel_size=3)
# pcd.compare_image(noisy, hasil, "Noise Reduction")

# Efek Emboss
# hasil = pcd.emboss(img)
# pcd.compare_image(img, hasil, "Emboss")
# pcd.save_image(hasil, "emboss.jpg")

print("Demo selesai. Aktifkan operasi yang diperlukan dengan menghapus tanda komentar.")
