r"""
PERPUSTAKAAN MINI - Logika Program (perpustakaan.py)
Proyek UAS Pemrograman Dasar - Program Studi Sains Data, FMIPA, Universitas Negeri Surabaya

PENJELASAN PROGRAM
==================
Berkas ini adalah "otak" aplikasi Perpustakaan Mini: semua aturan dan data ada di
sini, TANPA kode tampilan. Tampilan (GUI tkinter) ada di perpustakaan_tkinter_modern.py
dan hanya memanggil class di berkas ini. Pemisahan ini membuat logika mudah diuji
tanpa GUI dan bisa dipakai oleh tampilan lain.

Isi berkas (urut dari atas):
  1. Konstanta   : KATEGORI (tuple), FOLDER_PROGRAM, FILE_DATA, BATAS_HARI,
                   DENDA_PER_HARI, FORMAT_WAKTU. Aturan perpustakaan diubah di sini.
  2. format_rupiah(), buku_dari_dict() : fungsi bantu.
  3. class Buku        : menyimpan data SATU buku (id, judul, penulis, tahun, kategori, stok).
  4. class Perpustakaan: menyimpan SEMUA buku dan riwayat, berisi seluruh aturan:
       - CRUD buku : tambah_buku, semua_buku, cari_buku, ambil_buku, ubah_buku, hapus_buku
       - Peminjaman: pinjam_buku, kembalikan_buku, hitung_denda, daftar_pinjaman_detail
       - Informasi : total_stok, daftar_peminjaman_aktif, statistik_kategori
       - File      : simpan_ke_file, muat_dari_file (JSON), ekspor_buku_csv,
                     ekspor_riwayat_csv (CSV)
       - Data contoh: isi_data_contoh, isi_pinjaman_contoh

Struktur data yang dipakai:
  daftar_buku : dict  {id_buku: objek Buku}  -> cari buku langsung lewat ID
  id_terpakai : set                         -> cegah ID ganda (cek keanggotaan cepat)
  riwayat     : list of tuple (aksi, id_buku, nama, waktu)
                aksi = "PINJAM" atau "KEMBALI"; dari sini pinjaman aktif dan denda dihitung
  KATEGORI    : tuple (data tetap yang tidak boleh berubah)

Aturan peminjaman:
  - Lama pinjam BATAS_HARI = 7 hari sejak waktu pinjam.
  - Denda DENDA_PER_HARI = Rp1.000 untuk tiap HARI PENUH setelah jatuh tempo.
  - Waktu ditulis sebagai teks "tahun-bulan-tanggal jam:menit", contoh 2026-11-19 08:40.
  - Jika satu orang meminjam buku yang sama beberapa kali, pengembalian menutup
    pinjaman yang paling lama lebih dulu (antrean FIFO).

Pola nilai kembali:
  Method yang bisa gagal mengembalikan tuple (berhasil, pesan), misalnya
  (True, "Buku 'Laskar Pelangi' berhasil ditambahkan.") atau (False, "ID B001 sudah dipakai.").
  Dengan begitu tampilan tinggal menampilkan pesan, tanpa perlu tahu aturannya.

Penyimpanan data (JSON):
  - simpan_ke_file menulis ke file sementara (.tmp) dulu, baru menggantikan file asli
    (os.replace), sehingga file lama tidak rusak kalau program mati saat menyimpan.
  - muat_dari_file hanya mengganti data di memori jika SELURUH isi file valid.

Konsep Pemrograman Dasar yang diterapkan:
  variabel dan konstanta, if/elif/else, for, fungsi, list, tuple, set, dictionary,
  class dan objek (OOP), baca-tulis file JSON dan CSV, penanganan kesalahan
  (try/except), serta modul datetime untuk jatuh tempo dan denda.

Mencoba tanpa GUI (di terminal atau IDLE):
    >>> from perpustakaan import Perpustakaan
    >>> p = Perpustakaan()
    >>> p.tambah_buku("B001", "Laskar Pelangi", "Andrea Hirata", 2005, "Fiksi", 2)
    (True, "Buku 'Laskar Pelangi' berhasil ditambahkan.")
    >>> p.pinjam_buku("B001", "Budi", "2026-11-19 08:40")
    (True, "Budi meminjam 'Laskar Pelangi'.\nBatas pengembalian: 2026-11-26 (7 hari).")
    >>> p.kembalikan_buku("B001", "Budi", "2026-12-08 14:00")
    (True, "Budi mengembalikan 'Laskar Pelangi'.\nTerlambat 12 hari. Denda: Rp 12.000.")
"""

# Modul csv: membaca/menulis file CSV (dibuka di Excel).
import csv
# Modul json: menyimpan/memuat data dalam format JSON.
import json
# Modul os: urusan file dan folder (cek file, ganti nama, path).
import os
# datetime = tanggal+jam; timedelta = selisih waktu (dipakai hitung jatuh tempo).
from datetime import datetime, timedelta

# tkinter hanya dibutuhkan oleh versi GUI tkinter di file ini. Dibuat opsional
# supaya file ini tetap bisa dipakai (sebagai logika) oleh GUI lain, misalnya
# perpustakaan_pyside.py, di komputer yang tidak punya tkinter.
# Coba impor tkinter; kalau gagal (tidak terpasang), program tetap jalan.
try:
    # Impor tkinter dengan nama pendek tk.
    import tkinter as tk
    # Impor ttk (widget bertema) dan messagebox (kotak pesan).
    from tkinter import ttk, messagebox
# Jika modul tkinter tidak ada, Python melempar ImportError.
except ImportError:
    # Isi ketiganya None supaya nama tetap ada tetapi tidak dipakai.
    tk = ttk = messagebox = None


# ======================================================================
# TUPLE: data tetap yang tidak boleh berubah
# ======================================================================
# TUPLE kategori buku: data tetap, tidak bisa diubah saat program jalan.
KATEGORI = ("Fiksi", "Sains", "Sejarah", "Teknologi", "Lainnya")

# File data disimpan di folder yang sama dengan program ini, jadi tetap
# ketemu walaupun program dijalankan dari folder lain.
# Folder tempat file ini berada (path absolut), agar file data selalu ketemu.
FOLDER_PROGRAM = os.path.dirname(os.path.abspath(__file__))
# Gabungkan folder program + nama file JSON menjadi path lengkap file data.
FILE_DATA = os.path.join(FOLDER_PROGRAM, "data_perpustakaan.json")

# Aturan peminjaman (ubah angka di sini kalau aturan perpustakaan berubah)
# Lama pinjam maksimal: 7 hari.
BATAS_HARI = 7           # lama pinjam yang diperbolehkan (hari)
# Denda Rp1.000 untuk tiap hari penuh keterlambatan.
DENDA_PER_HARI = 1000    # denda per hari keterlambatan (rupiah)
# Pola penulisan waktu: tahun-bulan-tanggal jam:menit.
FORMAT_WAKTU = "%Y-%m-%d %H:%M"


# Fungsi pembantu: mengubah angka menjadi teks rupiah.
def format_rupiah(jumlah):
    # Docstring: keterangan singkat fungsi.
    """Ubah angka jadi teks rupiah, contoh: 5000 -> 'Rp 5.000'."""
    # f"{jumlah:,}" memberi pemisah ribuan koma (5,000).
    # replace mengganti koma jadi titik (5.000), lalu diberi awalan 'Rp '.
    return "Rp " + f"{jumlah:,}".replace(",", ".")


# ======================================================================
# CLASS 1: Buku  (OOP)
# ======================================================================
# Class Buku: cetak biru (blueprint) untuk satu buku.
class Buku:
    # Konstruktor: dijalankan otomatis saat Buku(...) dibuat; self = objek itu sendiri.
    def __init__(self, id_buku, judul, penulis, tahun, kategori, stok):
        # Simpan ID buku sebagai atribut objek.
        self.id_buku = id_buku
        # Simpan judul buku.
        self.judul = judul
        # Simpan nama penulis.
        self.penulis = penulis
        # Simpan tahun terbit.
        self.tahun = tahun
        # Simpan kategori buku.
        self.kategori = kategori
        # Simpan jumlah stok buku.
        self.stok = stok

    # Method info: mengambil data buku untuk ditampilkan.
    def info(self):
        """Kembalikan data buku sebagai tuple, siap dimasukkan ke tabel."""
        # Kembalikan semua atribut dalam satu TUPLE (urutannya = urutan kolom tabel).
        return (self.id_buku, self.judul, self.penulis,
                self.tahun, self.kategori, self.stok)

    # Method khusus __str__: menentukan teks saat objek di-print.
    def __str__(self):
        # Format teks: 'B001 - Judul (Penulis)'.
        return f"{self.id_buku} - {self.judul} ({self.penulis})"

    # Method ke_dict: ubah objek Buku jadi dictionary.
    def ke_dict(self):
        """Ubah objek jadi dict biasa, karena JSON hanya bisa menyimpan
        tipe dasar (dict, list, teks, angka), bukan objek buatan kita."""
        # Kembalikan dict dengan pasangan nama_field: nilai.
        return {
            # Kunci 'id_buku' berisi ID buku.
            "id_buku": self.id_buku,
            # Kunci 'judul' berisi judul.
            "judul": self.judul,
            # Kunci 'penulis' berisi penulis.
            "penulis": self.penulis,
            # Kunci 'tahun' berisi tahun terbit.
            "tahun": self.tahun,
            # Kunci 'kategori' berisi kategori.
            "kategori": self.kategori,
            # Kunci 'stok' berisi stok.
            "stok": self.stok,
        }


# Fungsi kebalikan ke_dict: dari dict (hasil baca JSON) jadi objek Buku.
def buku_dari_dict(data):
    """Kebalikan ke_dict: bangun objek Buku dari dict hasil baca JSON.
    Akan error (KeyError/ValueError) kalau datanya tidak lengkap."""
    # Buat objek Buku dari nilai-nilai dalam dict...
    return Buku(data["id_buku"], data["judul"], data["penulis"],
                # ...tahun dan stok dipaksa jadi int; jika kunci hilang akan KeyError.
                int(data["tahun"]), data["kategori"], int(data["stok"]))


# ======================================================================
# CLASS 2: Perpustakaan  (logika CRUD, TANPA kode Tkinter)
# ======================================================================
# Class Perpustakaan: pusat logika, menyimpan semua buku dan riwayat.
class Perpustakaan:
    # Konstruktor: menyiapkan tiga struktur data kosong.
    def __init__(self):
        # Dictionary: cari buku langsung lewat ID.
        self.daftar_buku = {}      # DICT  : {id_buku: objek Buku}
        # Set: mencegah ID ganda (cek keanggotaan sangat cepat).
        self.id_terpakai = set()   # SET   : cegah ID duplikat
        # List: catatan semua kejadian pinjam/kembali berurutan.
        self.riwayat = []          # LIST  : catatan pinjam/kembali

    # ---------- VALIDASI (dipakai Create dan Update) ----------
    # Method internal (awalan _) untuk memeriksa input; dipakai tambah dan ubah.
    def _validasi(self, judul, penulis, tahun, kategori, stok):
        """
        Cek input yang sama untuk tambah & ubah.
        Berhasil -> (True, (judul, penulis, tahun, stok)) yang sudah bersih
        Gagal    -> (False, "pesan error")
        """
        # Ubah judul ke teks, buang spasi di awal/akhir.
        judul = str(judul).strip()
        # Sama untuk penulis.
        penulis = str(penulis).strip()
        # Jika judul atau penulis kosong...
        if judul == "" or penulis == "":
            # ...gagal: kembalikan (False, pesan error).
            return (False, "Judul dan penulis tidak boleh kosong.")

        # try: coba ubah ke angka; kalau gagal ditangkap di except.
        try:
            # Ubah tahun menjadi bilangan bulat.
            tahun = int(tahun)
            # Ubah stok menjadi bilangan bulat.
            stok = int(stok)
        # Jika bukan angka (mis. 'abc'), Python melempar ValueError.
        except ValueError:
            # Gagal: beri pesan bahwa tahun/stok harus angka.
            return (False, "Tahun dan stok harus berupa angka.")

        # Stok tidak boleh minus.
        if stok < 0:
            # Gagal: stok negatif.
            return (False, "Stok tidak boleh negatif.")
        # Tahun harus masuk akal: antara 1000 dan 2100.
        if tahun < 1000 or tahun > 2100:
            # Gagal: tahun di luar rentang.
            return (False, "Tahun tidak valid.")
        # Kategori harus salah satu isi tuple KATEGORI.
        if kategori not in KATEGORI:
            # Gagal: kategori tidak dikenal.
            return (False, "Kategori tidak valid.")

        # Semua lolos: kembalikan True plus data yang sudah bersih.
        return (True, (judul, penulis, tahun, stok))

    # ---------- CREATE ----------
    # CREATE: menambah buku baru.
    def tambah_buku(self, id_buku, judul, penulis, tahun, kategori, stok):
        """
        Langkah:
        1. Validasi: semua terisi? tahun & stok angka? stok >= 0?
        2. Cek id_buku belum ada di self.id_terpakai
        3. Buat objek Buku, simpan di self.daftar_buku
        4. Tambahkan id_buku ke self.id_terpakai
        Kembalikan (True, "pesan sukses") atau (False, "pesan error")
        """
        # 1. ID wajib diisi
        # Ubah ID ke teks dan buang spasi pinggir.
        id_buku = str(id_buku).strip()
        # Jika ID kosong...
        if id_buku == "":
            # ...gagal dengan pesan.
            return (False, "ID tidak boleh kosong.")

        # 2. Validasi field lain (dipakai juga oleh ubah_buku)
        # Validasi field lain lewat _validasi; ok = berhasil/tidak, hasil = data atau pesan.
        ok, hasil = self._validasi(judul, penulis, tahun, kategori, stok)
        # Jika validasi gagal...
        if not ok:
            # ...teruskan pesan error ke pemanggil.
            return (False, hasil)          # hasil = pesan error
        # Berhasil: bongkar tuple hasil ke empat variabel bersih.
        judul, penulis, tahun, stok = hasil  # hasil = data yang sudah bersih

        # 3. Cegah ID duplikat (pengecekan set sangat cepat)
        # Jika ID sudah ada di set id_terpakai (duplikat)...
        if id_buku in self.id_terpakai:
            # ...gagal: ID sudah dipakai.
            return (False, f"ID {id_buku} sudah dipakai.")

        # 4. Simpan: objek ke dict, ID ke set
        # Buat objek Buku baru dari data yang valid.
        buku_baru = Buku(id_buku, judul, penulis, tahun, kategori, stok)
        # Simpan ke dictionary dengan kunci ID.
        self.daftar_buku[id_buku] = buku_baru
        # Catat ID ke set agar tidak bisa dipakai lagi.
        self.id_terpakai.add(id_buku)
        # Kembalikan sukses beserta pesan.
        return (True, f"Buku '{judul}' berhasil ditambahkan.")

    # ---------- READ ----------
    # READ: ambil seluruh buku.
    def semua_buku(self):
        """Kembalikan list semua objek Buku (loop atau .values())."""
        # Siapkan list kosong untuk menampung hasil.
        daftar = []
        # Loop setiap objek Buku di dictionary.
        for buku in self.daftar_buku.values():
            # Masukkan buku ke list.
            daftar.append(buku)
        # Kembalikan list semua buku.
        return daftar

    # READ: cari buku berdasarkan kata kunci.
    def cari_buku(self, kata_kunci):
        """
        Loop semua buku, cocokkan kata_kunci (huruf kecil semua)
        dengan judul atau penulis. Kembalikan list hasil.
        """
        # Rapikan kata kunci: buang spasi, jadikan huruf kecil (pencarian tidak peka huruf besar/kecil).
        kata_kunci = kata_kunci.strip().lower()
        # List kosong untuk hasil pencarian.
        hasil = []
        # Periksa setiap buku satu per satu.
        for buku in self.daftar_buku.values():
            # Cocok jika kata kunci ada di judul ATAU penulis (keduanya dikecilkan).
            if kata_kunci in buku.judul.lower() or kata_kunci in buku.penulis.lower():
                # Tambahkan buku yang cocok ke hasil.
                hasil.append(buku)
        # Kembalikan list buku yang cocok (bisa kosong).
        return hasil

    # READ: ambil satu buku dari ID.
    def ambil_buku(self, id_buku):
        """Ambil satu buku berdasarkan ID (None jika tidak ada)."""
        # dict.get mengembalikan objek Buku, atau None bila ID tidak ada (tanpa error).
        return self.daftar_buku.get(id_buku)

    # ---------- UPDATE ----------
    # UPDATE: mengubah data buku.
    def ubah_buku(self, id_buku, judul, penulis, tahun, kategori, stok):
        """Cari buku by ID, ganti atributnya. Validasi seperti tambah_buku."""
        # Ambil buku berdasarkan ID.
        buku = self.ambil_buku(id_buku)
        # Jika tidak ditemukan (None)...
        if buku is None:
            # ...gagal dengan pesan.
            return (False, f"Buku dengan ID {id_buku} tidak ditemukan.")

        # Validasi data baru memakai aturan yang sama seperti tambah_buku.
        ok, hasil = self._validasi(judul, penulis, tahun, kategori, stok)
        # Jika tidak valid...
        if not ok:
            # ...hentikan dan kembalikan pesan error.
            return (False, hasil)
        # Ambil data bersih hasil validasi.
        judul, penulis, tahun, stok = hasil

        # ID tidak diubah, hanya atribut lain
        # Ganti judul lama dengan yang baru.
        buku.judul = judul
        # Ganti penulis.
        buku.penulis = penulis
        # Ganti tahun.
        buku.tahun = tahun
        # Ganti kategori.
        buku.kategori = kategori
        # Ganti stok.
        buku.stok = stok
        # Sukses: kembalikan pesan.
        return (True, f"Buku '{judul}' berhasil diubah.")

    # ---------- DELETE ----------
    # DELETE: menghapus buku.
    def hapus_buku(self, id_buku):
        """
        Hapus dari self.daftar_buku DAN dari self.id_terpakai.
        (Opsional) tolak jika buku sedang dipinjam.
        """
        # Cari buku yang akan dihapus.
        buku = self.ambil_buku(id_buku)
        # Jika tidak ada...
        if buku is None:
            # ...gagal: ID tidak ditemukan.
            return (False, f"Buku dengan ID {id_buku} tidak ditemukan.")

        # Jika masih ada eksemplar yang dipinjam (jumlah > 0)...
        if self._hitung_pinjaman(id_buku) > 0:
            # ...tolak penghapusan.
            return (False, "Buku masih dipinjam, tidak bisa dihapus.")

        # Hapus buku dari dictionary.
        del self.daftar_buku[id_buku]
        # Hapus ID dari set agar ID bisa dipakai lagi.
        self.id_terpakai.remove(id_buku)
        # Kembalikan pesan sukses.
        return (True, f"Buku '{buku.judul}' berhasil dihapus.")

    # ---------- FITUR TAMBAHAN ----------
    # Hitung berapa eksemplar buku yang sedang dipinjam (opsional per nama).
    def _hitung_pinjaman(self, id_buku, nama=None):
        """
        Hitung berapa eksemplar buku ini yang SEDANG dipinjam,
        dengan loop pada riwayat. Jika nama diisi, hitung milik nama itu saja.
        Tiap catatan riwayat berupa tuple: (aksi, id_buku, nama, waktu).
        """
        # Penghitung dimulai dari 0.
        jumlah = 0
        # Loop riwayat; tiap catatan dibongkar ke 4 variabel (_waktu tidak dipakai).
        for aksi, id_catat, nama_catat, _waktu in self.riwayat:
            # Lewati catatan milik buku lain.
            if id_catat != id_buku:
                # continue = langsung ke catatan berikutnya.
                continue
            # Jika dicari per nama dan nama tidak cocok...
            if nama is not None and nama_catat != nama:
                # ...lewati juga.
                continue
            # PINJAM menambah jumlah yang sedang dipinjam...
            if aksi == "PINJAM":
                # ...tambah 1.
                jumlah += 1
            # KEMBALI mengurangi...
            elif aksi == "KEMBALI":
                # ...kurangi 1.
                jumlah -= 1
        # Hasil akhir: pinjam dikurangi kembali.
        return jumlah

    # Meminjam buku: stok berkurang, kejadian dicatat.
    def pinjam_buku(self, id_buku, nama_peminjam, waktu=None):
        """Stok dikurangi 1 (jika > 0), catat ke self.riwayat.
        waktu (opsional) dipakai untuk pengujian; biasanya dibiarkan kosong
        sehingga memakai waktu saat ini."""
        # Bersihkan nama peminjam dari spasi pinggir.
        nama_peminjam = str(nama_peminjam).strip()
        # Nama tidak boleh kosong.
        if nama_peminjam == "":
            # Gagal: nama kosong.
            return (False, "Nama peminjam tidak boleh kosong.")

        # Ambil buku yang akan dipinjam.
        buku = self.ambil_buku(id_buku)
        # Jika tidak ada...
        if buku is None:
            # ...gagal: ID tidak ditemukan.
            return (False, f"Buku dengan ID {id_buku} tidak ditemukan.")
        # Jika stok sudah 0 atau kurang...
        if buku.stok <= 0:
            # ...gagal: stok habis.
            return (False, "Stok habis, buku tidak bisa dipinjam.")

        # Jika waktu tidak diberikan...
        if waktu is None:
            # ...pakai waktu sekarang.
            waktu = self._waktu_sekarang()
        # Kurangi stok 1 (satu eksemplar keluar).
        buku.stok -= 1
        # Catat ke riwayat sebagai TUPLE: (aksi, id, nama, waktu).
        self.riwayat.append(("PINJAM", id_buku, nama_peminjam, waktu))

        # Hitung tanggal jatuh tempo lalu format jadi teks tahun-bulan-tanggal.
        jatuh_tempo = self._jatuh_tempo(waktu).strftime("%Y-%m-%d")
        # Kembalikan sukses + pesan; \n = baris baru, dua f-string disambung otomatis.
        return (True, f"{nama_peminjam} meminjam '{buku.judul}'.\n"
                      f"Batas pengembalian: {jatuh_tempo} ({BATAS_HARI} hari).")

    # Mengembalikan buku: stok bertambah, denda dihitung jika telat.
    def kembalikan_buku(self, id_buku, nama_peminjam, waktu=None):
        """Stok ditambah 1, catat ke self.riwayat, hitung denda jika terlambat."""
        # Bersihkan nama peminjam.
        nama_peminjam = str(nama_peminjam).strip()
        # Ambil objek buku.
        buku = self.ambil_buku(id_buku)
        # Jika buku tidak ada...
        if buku is None:
            # ...gagal dengan pesan.
            return (False, f"Buku dengan ID {id_buku} tidak ditemukan.")

        # Pastikan orang ini memang sedang meminjam buku tersebut
        # Pastikan orang ini memang sedang meminjam buku ini (hitungan > 0).
        if self._hitung_pinjaman(id_buku, nama_peminjam) <= 0:
            # Jika tidak, tolak pengembalian.
            return (False, f"{nama_peminjam} tidak sedang meminjam buku ini.")

        # Denda dihitung dari pinjaman TERTUA yang belum dikembalikan (FIFO)
        # Ambil waktu pinjam TERTUA yang belum dikembalikan (indeks [0], aturan FIFO).
        waktu_pinjam = self._pinjaman_aktif(id_buku, nama_peminjam)[0]
        # Jika waktu kembali tidak diberikan...
        if waktu is None:
            # ...pakai waktu sekarang.
            waktu = self._waktu_sekarang()
        # Hitung (hari_terlambat, denda); tuple langsung dibongkar ke dua variabel.
        hari_terlambat, denda = self.hitung_denda(waktu_pinjam, waktu)

        # Tambah stok 1 (buku kembali ke rak).
        buku.stok += 1
        # Catat pengembalian ke riwayat.
        self.riwayat.append(("KEMBALI", id_buku, nama_peminjam, waktu))

        # Awali pesan dengan kalimat pengembalian.
        pesan = f"{nama_peminjam} mengembalikan '{buku.judul}'."
        # Jika ada denda...
        if denda > 0:
            # ...tambahkan info keterlambatan dan nominal denda (dalam rupiah).
            pesan += (f"\nTerlambat {hari_terlambat} hari. "
                      f"Denda: {format_rupiah(denda)}.")
        # Kalau tidak ada denda...
        else:
            # ...tambahkan keterangan tepat waktu.
            pesan += "\nTepat waktu, tidak ada denda."
        # Kembalikan sukses beserta pesan lengkap.
        return (True, pesan)

    # Menjumlahkan stok semua buku.
    def total_stok(self):
        """Hitung total stok semua buku dengan loop."""
        # Mulai dari 0.
        total = 0
        # Loop semua buku.
        for buku in self.daftar_buku.values():
            # Tambahkan stok tiap buku ke total.
            total += buku.stok
        # Kembalikan total.
        return total

    # Ambil waktu saat ini sebagai teks.
    def _waktu_sekarang(self):
        """Waktu saat ini sebagai teks, contoh: '2026-11-26 14:30'."""
        # now() = waktu sekarang; strftime mengubahnya ke teks sesuai FORMAT_WAKTU.
        return datetime.now().strftime(FORMAT_WAKTU)

    # ---------- BATAS WAKTU & DENDA ----------
    # Hitung batas akhir pengembalian.
    def _jatuh_tempo(self, waktu_pinjam):
        """Waktu pinjam (teks) + BATAS_HARI hari -> objek datetime jatuh tempo."""
        # strptime: ubah teks waktu pinjam jadi objek datetime.
        mulai = datetime.strptime(waktu_pinjam, FORMAT_WAKTU)
        # Tambah BATAS_HARI hari -> waktu jatuh tempo.
        return mulai + timedelta(days=BATAS_HARI)

    # Hitung keterlambatan (hari) dan denda.
    def hitung_denda(self, waktu_pinjam, waktu_kembali=None):
        """
        Hitung keterlambatan dan denda.
        Aturan: denda = DENDA_PER_HARI x jumlah HARI PENUH setelah jatuh tempo.
        Kembalikan tuple (hari_terlambat, denda). Tepat waktu -> (0, 0).
        """
        # Jika waktu kembali tidak diberikan...
        if waktu_kembali is None:
            # ...pakai waktu sekarang.
            sekarang = datetime.now()
        # Jika diberikan...
        else:
            # ...ubah teksnya jadi datetime.
            sekarang = datetime.strptime(waktu_kembali, FORMAT_WAKTU)

        # Selisih waktu kembali dikurangi jatuh tempo (objek timedelta).
        selisih = sekarang - self._jatuh_tempo(waktu_pinjam)
        # .days = jumlah HARI PENUH; > 0 berarti terlambat.
        if selisih.days > 0:
            # Kembalikan (hari terlambat, hari x denda per hari).
            return (selisih.days, selisih.days * DENDA_PER_HARI)
        # Selain itu tepat waktu: (0, 0).
        return (0, 0)

    # Daftar waktu pinjam yang belum dikembalikan oleh satu orang untuk satu buku.
    def _pinjaman_aktif(self, id_buku, nama):
        """
        List waktu pinjam (teks) yang BELUM dikembalikan oleh nama ini untuk
        buku ini, urut dari yang paling lama. Tiap KEMBALI menutup pinjaman
        paling lama (antrean FIFO).
        """
        # Antrean kosong (list) untuk menampung waktu pinjam.
        antrean = []
        # Telusuri riwayat dari yang paling lama.
        for aksi, id_catat, nama_catat, waktu in self.riwayat:
            # Lewati catatan buku/orang lain.
            if id_catat != id_buku or nama_catat != nama:
                # continue: ke catatan berikutnya.
                continue
            # PINJAM: masuk ke antrean...
            if aksi == "PINJAM":
                # ...simpan waktunya di ujung antrean.
                antrean.append(waktu)
            # KEMBALI (dan antrean tidak kosong): menutup pinjaman...
            elif aksi == "KEMBALI" and len(antrean) > 0:
                # ...pop(0) membuang yang paling lama (FIFO).
                antrean.pop(0)
        # Sisa antrean = pinjaman yang masih aktif.
        return antrean

    # Daftar detail semua pinjaman aktif lengkap dengan denda berjalan.
    def daftar_pinjaman_detail(self, waktu_acuan=None):
        """
        Satu baris per eksemplar yang sedang dipinjam, lengkap dengan denda
        berjalan (jika sudah lewat jatuh tempo).
        Kembalikan list of tuple:
        (id_buku, judul, nama, tgl_pinjam, jatuh_tempo, hari_terlambat, denda)
        Diurutkan dari jatuh tempo paling dekat.
        """
        # Dictionary: kunci tuple (id_buku, nama) -> list waktu pinjam.
        antrean = {}   # DICT kunci TUPLE: {(id_buku, nama): [waktu pinjam, ...]}
        # Loop riwayat.
        for aksi, id_buku, nama, waktu in self.riwayat:
            # Gabungkan ID dan nama jadi satu kunci tuple.
            kunci = (id_buku, nama)
            # Jika PINJAM...
            if aksi == "PINJAM":
                # ...setdefault membuat list kosong bila kunci baru, lalu tambahkan waktu.
                antrean.setdefault(kunci, []).append(waktu)
            # Jika KEMBALI dan ada pinjaman untuk kunci itu...
            elif aksi == "KEMBALI" and len(antrean.get(kunci, [])) > 0:
                # ...buang pinjaman tertua.
                antrean[kunci].pop(0)

        # List untuk hasil akhir.
        hasil = []
        # Loop tiap pasangan (id, nama) beserta list waktunya.
        for (id_buku, nama), daftar_waktu in antrean.items():
            # Ambil objek buku.
            buku = self.ambil_buku(id_buku)
            # Jika bukunya masih ada...
            if buku is not None:
                # ...pakai judul aslinya.
                judul = buku.judul
            # Kalau sudah dihapus...
            else:
                # ...pakai teks pengganti.
                judul = "(buku sudah dihapus)"
            # Satu baris per eksemplar yang dipinjam.
            for waktu in daftar_waktu:
                # Hitung jatuh tempo eksemplar ini.
                jatuh_tempo = self._jatuh_tempo(waktu)
                # Hitung hari terlambat dan denda sampai waktu_acuan (None = sekarang).
                hari, denda = self.hitung_denda(waktu, waktu_acuan)
                # Tambahkan satu tuple 7 kolom ke hasil.
                hasil.append((id_buku, judul, nama, waktu,
                              jatuh_tempo.strftime("%Y-%m-%d"), hari, denda))

        # Urutkan hasil berdasarkan kolom ke-4 (tanggal jatuh tempo); lambda = fungsi mini.
        hasil.sort(key=lambda baris: baris[4])   # urut tanggal jatuh tempo
        # Kembalikan daftar terurut.
        return hasil

    # ---------- INFORMASI TAMBAHAN ----------
    # Ringkasan siapa meminjam buku apa dan berapa eksemplar.
    def daftar_peminjaman_aktif(self):
        """
        Siapa yang sedang meminjam buku apa.
        Kembalikan list of tuple: (id_buku, judul, nama, jumlah)
        """
        # Dictionary penghitung: (id_buku, nama) -> jumlah.
        hitung = {}   # DICT dengan kunci TUPLE: {(id_buku, nama): jumlah}
        # Loop riwayat.
        for aksi, id_buku, nama, _waktu in self.riwayat:
            # Kunci gabungan ID dan nama.
            kunci = (id_buku, nama)
            # PINJAM...
            if aksi == "PINJAM":
                # ...tambah 1 (get memberi 0 jika kunci belum ada).
                hitung[kunci] = hitung.get(kunci, 0) + 1
            # KEMBALI...
            elif aksi == "KEMBALI":
                # ...kurangi 1.
                hitung[kunci] = hitung.get(kunci, 0) - 1

        # List hasil.
        hasil = []
        # Loop tiap kunci dan jumlahnya.
        for (id_buku, nama), jumlah in hitung.items():
            # Hanya yang jumlahnya masih positif (masih dipinjam).
            if jumlah > 0:
                # Ambil objek buku.
                buku = self.ambil_buku(id_buku)
                # Jika buku masih ada...
                if buku is not None:
                    # ...ambil judulnya.
                    judul = buku.judul
                # Jika sudah dihapus...
                else:
                    # ...pakai teks pengganti.
                    judul = "(buku sudah dihapus)"
                # Tambahkan tuple (id, judul, nama, jumlah).
                hasil.append((id_buku, judul, nama, jumlah))
        # Kembalikan hasil.
        return hasil

    # Statistik per kategori.
    def statistik_kategori(self):
        """
        Ringkasan per kategori.
        Kembalikan dict {kategori: (jumlah_judul, total_stok)}.
        Semua kategori di tuple KATEGORI selalu muncul (nilai 0 jika kosong).
        """
        # Dictionary penampung hitungan.
        hitung = {}
        # Untuk tiap kategori resmi...
        for kategori in KATEGORI:
            # ...mulai dengan [0 judul, 0 stok] agar semua kategori muncul.
            hitung[kategori] = [0, 0]   # [jumlah judul, total stok]

        # Loop semua buku.
        for buku in self.daftar_buku.values():
            # Tambah 1 pada jumlah judul kategori buku ini.
            hitung[buku.kategori][0] += 1
            # Tambahkan stok buku ke total stok kategorinya.
            hitung[buku.kategori][1] += buku.stok

        # Dictionary hasil akhir.
        hasil = {}
        # Bongkar list [judul, stok] ke dua variabel.
        for kategori, (jumlah_judul, total_stok) in hitung.items():
            # Simpan sebagai tuple (jumlah_judul, total_stok).
            hasil[kategori] = (jumlah_judul, total_stok)
        # Kembalikan statistik.
        return hasil

    # ---------- PENYIMPANAN DATA PERMANEN (JSON) ----------
    # Menyimpan data ke file JSON.
    def simpan_ke_file(self, nama_file=FILE_DATA):
        """
        Simpan semua buku dan riwayat ke file JSON.
        Ditulis dulu ke file sementara (.tmp), baru menggantikan file asli,
        supaya file lama tidak rusak kalau program mati saat menyimpan.
        Kembalikan (True/False, pesan).
        """
        # Objek -> dict, tuple -> list (JSON tidak punya objek maupun tuple)
        # List untuk buku dalam bentuk dict.
        daftar_buku = []
        # Loop semua buku.
        for buku in self.daftar_buku.values():
            # Ubah tiap objek ke dict (JSON tidak mengerti objek).
            daftar_buku.append(buku.ke_dict())

        # List untuk riwayat.
        daftar_riwayat = []
        # Loop catatan riwayat.
        for catatan in self.riwayat:
            # Ubah tuple jadi list (JSON tidak punya tuple).
            daftar_riwayat.append(list(catatan))

        # Satukan semuanya dalam satu dictionary.
        data = {"buku": daftar_buku, "riwayat": daftar_riwayat}

        # Nama file sementara = nama asli + '.tmp'.
        file_sementara = nama_file + ".tmp"
        # try: operasi file bisa gagal (disk penuh, izin, dll).
        try:
            # Buka file sementara untuk ditulis; 'with' menutupnya otomatis.
            with open(file_sementara, "w", encoding="utf-8") as f:
                # Tulis data sebagai JSON rapi (indent=2), huruf non-ASCII tetap utuh.
                json.dump(data, f, indent=2, ensure_ascii=False)
            # Ganti file asli dengan file sementara dalam satu langkah aman.
            os.replace(file_sementara, nama_file)
        # Jika terjadi kesalahan file (OSError)...
        except OSError as error:
            # ...kembalikan gagal beserta penyebabnya.
            return (False, f"Gagal menyimpan data: {error}")

        # Berhasil: laporkan jumlah buku yang disimpan.
        return (True, f"{len(daftar_buku)} buku disimpan.")

    # Memuat data dari file JSON.
    def muat_dari_file(self, nama_file=FILE_DATA):
        """
        Muat buku dan riwayat dari file JSON.
        Data lama di memori baru diganti kalau SELURUH isi file valid,
        jadi file yang rusak tidak akan merusak data yang sedang dipakai.
        Kembalikan (True/False, pesan).
        """
        # Jika file belum ada...
        if not os.path.exists(nama_file):
            # ...gagal dengan pesan.
            return (False, "File data belum ada.")

        # Tampung buku sementara (belum menyentuh data aktif).
        buku_baru = {}
        # Tampung riwayat sementara.
        riwayat_baru = []
        # try: isi file bisa rusak.
        try:
            # Buka file untuk dibaca.
            with open(nama_file, "r", encoding="utf-8") as f:
                # Ubah teks JSON jadi dict/list Python.
                data = json.load(f)

            # Loop tiap data buku di file.
            for item in data["buku"]:
                # Bangun objek Buku dari dict.
                buku = buku_dari_dict(item)
                # Jika ID sudah muncul sebelumnya di file...
                if buku.id_buku in buku_baru:
                    # ...lempar ValueError (ID ganda) -> ditangkap di except.
                    raise ValueError(f"ID ganda di file: {buku.id_buku}")

                # Pakai aturan validasi yang sama dengan tambah/ubah buku
                # Periksa isi buku dengan aturan validasi yang sama...
                ok, hasil = self._validasi(buku.judul, buku.penulis,
                                           buku.tahun, buku.kategori, buku.stok)
                # Jika tidak valid...
                if not ok:
                    # ...lempar ValueError dengan pesan.
                    raise ValueError(f"buku {buku.id_buku}: {hasil}")
                # Simpan buku valid ke dictionary sementara.
                buku_baru[buku.id_buku] = buku

            # Loop catatan riwayat di file.
            for catatan in data["riwayat"]:
                # Bongkar tiap catatan ke 4 variabel (gagal bila jumlahnya salah).
                aksi, id_buku, nama, waktu = catatan
                # Simpan sebagai tuple ke riwayat sementara.
                riwayat_baru.append((aksi, id_buku, nama, waktu))
        # Tangkap berbagai jenis kesalahan: file, nilai, kunci hilang, tipe salah.
        except (OSError, ValueError, KeyError, TypeError) as error:
            # Kembalikan gagal; data lama di memori tetap aman.
            return (False, f"File data rusak atau tidak bisa dibaca: {error}")

        # Semua valid -> baru ganti data di memori
        # Semua valid: baru ganti dictionary buku aktif.
        self.daftar_buku = buku_baru
        # Bangun ulang set ID dari kunci dictionary.
        self.id_terpakai = set(buku_baru.keys())   # bangun ulang set dari dict
        # Ganti riwayat aktif.
        self.riwayat = riwayat_baru
        # Kembalikan sukses dan jumlah buku.
        return (True, f"{len(buku_baru)} buku dimuat dari file.")

    # ---------- EKSPOR CSV (bisa dibuka di Excel) ----------
    # Ekspor daftar buku ke CSV.
    def ekspor_buku_csv(self, nama_file):
        """Tulis daftar buku ke file CSV. Kembalikan (True/False, pesan)."""
        # try: penulisan file bisa gagal.
        try:
            # utf-8-sig supaya Excel membaca huruf dengan benar
            # Buka file; newline='' mencegah baris kosong ganda; utf-8-sig agar Excel membaca huruf benar.
            with open(nama_file, "w", newline="", encoding="utf-8-sig") as f:
                # Buat penulis CSV.
                tulis = csv.writer(f)
                # Tulis baris judul kolom.
                tulis.writerow(("ID", "Judul", "Penulis", "Tahun",
                                "Kategori", "Stok"))
                # Loop semua buku.
                for buku in self.daftar_buku.values():
                    # Tulis satu baris per buku memakai tuple dari info().
                    tulis.writerow(buku.info())
        # Jika gagal menulis...
        except OSError as error:
            # ...kembalikan gagal.
            return (False, f"Gagal mengekspor: {error}")
        # Berhasil: laporkan jumlah buku.
        return (True, f"{len(self.daftar_buku)} buku diekspor ke CSV.")

    # Ekspor riwayat ke CSV.
    def ekspor_riwayat_csv(self, nama_file):
        """Tulis riwayat pinjam/kembali ke file CSV."""
        # try: tangani kegagalan file.
        try:
            # Buka file CSV untuk ditulis.
            with open(nama_file, "w", newline="", encoding="utf-8-sig") as f:
                # Buat penulis CSV.
                tulis = csv.writer(f)
                # Tulis baris judul kolom.
                tulis.writerow(("Aksi", "ID Buku", "Nama", "Waktu"))
                # Loop semua catatan.
                for catatan in self.riwayat:
                    # Tulis satu baris per catatan.
                    tulis.writerow(catatan)
        # Jika gagal...
        except OSError as error:
            # ...kembalikan pesan gagal.
            return (False, f"Gagal mengekspor: {error}")
        # Berhasil: laporkan jumlah catatan.
        return (True, f"{len(self.riwayat)} catatan diekspor ke CSV.")

    # Mengisi data contoh agar demo tidak kosong.
    def isi_data_contoh(self):
        """Isi 5-10 buku contoh supaya demo tidak mulai dari kosong."""
        # List of tuple: tiap tuple = (id, judul, penulis, tahun, kategori, stok)
        # List of tuple: (id, judul, penulis, tahun, kategori, stok).
        data_contoh = [
            # Buku contoh 1.
            ("B001", "Laskar Pelangi", "Andrea Hirata", 2005, "Fiksi", 3),
            # Buku contoh 2.
            ("B002", "Bumi Manusia", "Pramoedya Ananta Toer", 1980, "Sejarah", 2),
            # Buku contoh 3.
            ("B003", "Sapiens", "Yuval Noah Harari", 2011, "Sejarah", 4),
            # Buku contoh 4.
            ("B004", "Kosmos", "Carl Sagan", 1980, "Sains", 2),
            # Buku contoh 5.
            ("B005", "Python Crash Course", "Eric Matthes", 2015, "Teknologi", 5),
        ]
        # Loop tiap tuple data contoh.
        for data in data_contoh:
            # Panggil tambah_buku; tanda * membongkar tuple menjadi argumen terpisah.
            self.tambah_buku(*data)   # *data = membongkar tuple jadi argumen

    # Membuat dua pinjaman contoh (satu telat, satu aman).
    def isi_pinjaman_contoh(self):
        """Dua pinjaman contoh supaya fitur denda langsung terlihat saat demo:
        satu sudah terlambat, satu masih aman."""
        # Ambil waktu sekarang.
        sekarang = datetime.now()
        # Waktu 12 hari lalu (BATAS_HARI + 5) dijadikan teks: sudah lewat jatuh tempo.
        lampau = (sekarang - timedelta(days=BATAS_HARI + 5)).strftime(FORMAT_WAKTU)
        # Waktu 3 hari lalu: masih dalam batas.
        baru = (sekarang - timedelta(days=3)).strftime(FORMAT_WAKTU)
        # Budi meminjam B001 dengan waktu lampau.
        self.pinjam_buku("B001", "Budi", lampau)   # terlambat 5 hari
        # Sari meminjam B003 dengan waktu baru.
        self.pinjam_buku("B003", "Sari", baru)     # masih dalam batas