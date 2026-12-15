# Perpustakaan Mini (SiLiterasi)

Aplikasi desktop berbasis GUI (Python + Tkinter) untuk mengelola koleksi buku dan peminjaman di perpustakaan.
Proyek UAS mata kuliah **Pemrograman Dasar**, Program Studi Sains Data, FMIPA, Universitas Negeri Surabaya (Desember 2026).

## Fitur
- Login dengan peran **admin** dan **petugas** (kata sandi di-hash PBKDF2; salah 5 kali = terkunci 30 detik)
- Tambah, ubah, hapus, cari, dan urutkan data buku (dengan validasi input)
- Pinjam dan kembalikan buku, batas 7 hari, denda Rp1.000 per hari keterlambatan
- Daftar "Sedang Dipinjam", riwayat transaksi, dan statistik per kategori
- Ekspor daftar buku dan riwayat ke CSV
- Simpan otomatis ke file JSON

## Penerapan materi
| Ketentuan proyek | Di aplikasi ini |
|---|---|
| GUI | Tkinter (`perpustakaan_tkinter_modern.py`) |
| Pengolahan file | JSON (data buku & akun), CSV (ekspor) |
| Class | `Buku`, `Perpustakaan`, `ManajemenAkun`, dan komponen GUI |
| Kondisi & pengulangan | Validasi input, aturan pinjam/denda, loop pengolahan data |

## Struktur repositori
```
.
├── perpustakaan.py                   # logika: class Buku & Perpustakaan
├── perpustakaan_tkinter_modern.py    # tampilan GUI (file yang dijalankan)
├── Laporan_Akhir_Perpustakaan_Mini.pdf
├── Implementasi_Program.pdf
├── README.md
└── .gitignore
```

## Cara menjalankan
Persyaratan: **Python 3.8+** (Tkinter sudah bawaan Python, tidak perlu instal library tambahan).

```bash
git clone https://github.com/Munchilil/SiLiterasi.git
cd SiLiterasi
python perpustakaan_tkinter_modern.py
```

Akun awal: username `admin`, kata sandi `admin123`. Kata sandi sementara ini **wajib diganti** saat login pertama.
File `data_perpustakaan.json` dan `data_pengguna.json` dibuat otomatis di folder program.

## Tim (Kelompok 2)
| Nama | NIM |
|---|---|
| Muhammad Ridho Ekasakti | 26031554117 |
| Triskal Umbu Awang | 26013554184 |
| Nayla Saptanita Ramadhani | 26031554084 |

Dosen pengampu: Siska Puspitaningsih, S.Kom., M.Kom.

## Dokumen & video
- Laporan akhir: [`Laporan_Akhir_Perpustakaan_Mini.pdf`](Laporan_Akhir_Perpustakaan_Mini.pdf)
- Implementasi program: [`Implementasi_Program.pdf`](Implementasi_Program.pdf)
- Video presentasi (YouTube): <https://youtu.be/iZ1GlpWe2BU>
