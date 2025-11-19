

# 💸 ChillFinance GUI – Aplikasi Nabung Modern untuk Gen Z

**by Fsurya**

## 🧠 Deskripsi Singkat

**ChillFinance GUI** adalah aplikasi tabungan modern berbasis **Desktop GUI (Tkinter)** yang dirancang agar **generasi Z** bisa mengelola keuangan dengan cara yang simpel, cepat, dan nyaman digunakan.

Pengguna dapat:

* Menabung
* Mencatat pengeluaran
* Mengatur target tabungan
* Melihat riwayat transaksi
* Menganalisis kondisi keuangan
* Melakukan backup data ke `.csv`
* Membuka menu **Help Me** berisi panduan + cover image (dapat diganti)

Aplikasi ini hanya menggunakan **library bawaan Python**, sehingga bisa langsung dijalankan tanpa instalasi tambahan.

---

## 🎯 Tujuan Program

Membantu pengguna (terutama Gen Z) membangun kebiasaan menabung, merencanakan tujuan finansial, dan mengontrol pengeluaran melalui antarmuka visual yang ramah dan mudah dipahami.

---

## ⚙️ Cara Kerja (Workflow)

1. **Halaman Utama (Auth Menu)**
   Pilihan:

   ```
   1. Login
   2. Register
   3. Help Me
   ```

2. **Register**

   * Username harus 3–32 karakter
   * Password minimal 6 karakter
   * Konfirmasi password wajib

3. **Login**

   * Username dan password case-insensitive untuk username
   * Jika benar, masuk ke Dashboard

4. **Dashboard Utama**
   Menu Sidebar:

   ```
   🏠 Dashboard
   💰 Nabung
   🧾 Pengeluaran
   🎯 Target
   📜 Riwayat
   📈 Analisis
   ⚙️ Backup
   🚪 Logout
   ❓ Help Me
   ```

5. **Logout**
   Keluar dari akun, kembali ke menu login.

---

## 📦 Struktur Data (Dalam Memori)

Data disimpan sementara selama aplikasi berjalan:

```python
users = {
  "fatchur": {
    "username": "Fatchur",
    "password": "123456",
    "saldo_utama": 0,
    "targets": {
        "Beli PC": {
            "target": 5000000,
            "saldo": 1500000,
            "status": "aktif / selesai",
            "riwayat": [],
            "last_target_withdraw": date or None
        }
    },
    "riwayat": [
        ["2025-11-10 12:00", "nabung", 1000000, "gaji mingguan"],
    ],
    "last_withdraw": None
  }
}
```

---

## 🧉 Penjelasan Setiap Menu

### 1. 🎯 Kelola Target

* Tambah target tabungan baru
* Hapus target
* Tiap target punya:

  * Total target
  * Saldo terkumpul
  * Riwayat tabungan/pengeluaran
  * Aturan **penarikan hanya 1× per 365 hari**
  * Aturan batas maksimal penarikan **30%** per transaksi

---

### 2. 💰 Nabung

* Pilih sumber dana:

  * **Saldo Utama**
  * **Saldo Target**
* Jika pilih saldo target:

  * Tidak boleh melebihi target
  * Jika saldo mencapai target → status otomatis **selesai**
* Input catatan (opsional)

---

### 3. 🧾 Pengeluaran

* Dua sumber dana:

  * **Saldo Utama:** normal
  * **Saldo Target:** memiliki aturan ketat:

    1. Maksimal bisa diambil **30%** dari saldo target
    2. Pengambilan hanya boleh **1× per 365 hari**
    3. Jika user meminta lebih dari 30%, aplikasi menawarkan *pengambilan otomatis 30%*

---

### 4. 📜 Riwayat

Menampilkan daftar transaksi:

* Riwayat saldo utama
* Riwayat tiap target (dikelompokkan otomatis)

---

### 5. 📈 Analisis Keuangan

Menampilkan ringkasan:

* Total uang masuk
* Total uang keluar
* Rasio pengeluaran
* Status kondisi finansial:

| Rasio Pengeluaran | Status          |
| ----------------- | --------------- |
| < 30%             | 😎 Dompet Sehat |
| 30–60%            | 🙂 Stabil       |
| > 60%             | 😭 Boros        |

---

### 6. ⚙️ Backup (CSV)

Menyimpan seluruh data:

* Transaksi saldo utama
* Transaksi tiap target
* Informasi sumber (`utama` atau `target:nama`)

---

### 7. ❓ Help Me

* Memuat **gambar sampul** (PNG)
* Keterangan versi, catatan, dan deskripsi singkat
* Tombol untuk membuka panduan Google Docs

**Cara mengganti gambar sampul:**
Edit variabel berikut di kode:

```python
HELP_COVER_PATH = "sampul_buku.png"
```

Pastikan file **PNG** berada di folder yang sama.

**Cara mengganti teks keterangan Help Me:**
Ubah isi dictionary:

```python
HELP_INFO_TEXT = {
    "title": "...",
    "version": "...",
    "release_date": "...",
    "short": "...",
    "notes": "..."
}
```

---

## 🧱 Aturan Validasi Input

1. **Username**

   * 3–32 karakter
   * Tidak boleh kosong
2. **Password**

   * Minimal 6 karakter
3. **Nominal uang**

   * Hanya angka (`.` dan `,` dibersihkan otomatis)
4. **Catatan**

   * Opsional
5. **Nama Target**

   * Tidak boleh spasi kosong
   * Tidak boleh duplikat
6. **Pengambilan dari Target**

   * Maksimal 30% sekali tarik
   * Hanya 1× dalam 365 hari

---

## 🧮 Teknologi yang Digunakan

* **Python 3.x**
* **Tkinter** → GUI
* `csv` → Backup data
* `datetime` → Penanda waktu
* `os` → Validasi file gambar
* `webbrowser` → Membuka dokumentasi Google Docs

---

## 📌 Catatan Pengembang

> Aplikasi ini dibuat untuk memudahkan pembelajaran GUI Python dengan fitur nyata. Fokus utama adalah **validasi data, pengelolaan multi-target tabungan, dan experience pengguna** yang nyaman seperti aplikasi modern.


