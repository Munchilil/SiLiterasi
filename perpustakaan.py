"""
Perpustakaan Mini - Kerangka Project UAS Pemrograman Dasar
Materi: Loop, List/Tuple/Set/Dict, OOP, Tkinter

Urutan pengerjaan yang disarankan:
  1. Lengkapi class Buku
  2. Lengkapi class Perpustakaan, tes lewat terminal (fungsi uji_terminal)
  3. Baru buat GUI (class AplikasiGUI)
"""

import csv
import json
import os
from datetime import datetime, timedelta

# tkinter hanya dibutuhkan oleh versi GUI tkinter di file ini. Dibuat opsional
# supaya file ini tetap bisa dipakai (sebagai logika) oleh GUI lain, misalnya
# perpustakaan_pyside.py, di komputer yang tidak punya tkinter.
try:
    import tkinter as tk
    from tkinter import ttk, messagebox
except ImportError:
    tk = ttk = messagebox = None


# ======================================================================
# TUPLE: data tetap yang tidak boleh berubah
# ======================================================================
KATEGORI = ("Fiksi", "Sains", "Sejarah", "Teknologi", "Lainnya")

# File data disimpan di folder yang sama dengan program ini, jadi tetap
# ketemu walaupun program dijalankan dari folder lain.
FOLDER_PROGRAM = os.path.dirname(os.path.abspath(__file__))
FILE_DATA = os.path.join(FOLDER_PROGRAM, "data_perpustakaan.json")

# Aturan peminjaman (ubah angka di sini kalau aturan perpustakaan berubah)
BATAS_HARI = 7           # lama pinjam yang diperbolehkan (hari)
DENDA_PER_HARI = 1000    # denda per hari keterlambatan (rupiah)
FORMAT_WAKTU = "%Y-%m-%d %H:%M"


def format_rupiah(jumlah):
    """Ubah angka jadi teks rupiah, contoh: 5000 -> 'Rp 5.000'."""
    return "Rp " + f"{jumlah:,}".replace(",", ".")


# ======================================================================
# CLASS 1: Buku  (OOP)
# ======================================================================
class Buku:
    def __init__(self, id_buku, judul, penulis, tahun, kategori, stok):
        self.id_buku = id_buku
        self.judul = judul
        self.penulis = penulis
        self.tahun = tahun
        self.kategori = kategori
        self.stok = stok

    def info(self):
        """Kembalikan data buku sebagai tuple, siap dimasukkan ke tabel."""
        return (self.id_buku, self.judul, self.penulis,
                self.tahun, self.kategori, self.stok)

    def __str__(self):
        return f"{self.id_buku} - {self.judul} ({self.penulis})"

    def ke_dict(self):
        """Ubah objek jadi dict biasa, karena JSON hanya bisa menyimpan
        tipe dasar (dict, list, teks, angka), bukan objek buatan kita."""
        return {
            "id_buku": self.id_buku,
            "judul": self.judul,
            "penulis": self.penulis,
            "tahun": self.tahun,
            "kategori": self.kategori,
            "stok": self.stok,
        }


def buku_dari_dict(data):
    """Kebalikan ke_dict: bangun objek Buku dari dict hasil baca JSON.
    Akan error (KeyError/ValueError) kalau datanya tidak lengkap."""
    return Buku(data["id_buku"], data["judul"], data["penulis"],
                int(data["tahun"]), data["kategori"], int(data["stok"]))


# ======================================================================
# CLASS 2: Perpustakaan  (logika CRUD, TANPA kode Tkinter)
# ======================================================================
class Perpustakaan:
    def __init__(self):
        self.daftar_buku = {}      # DICT  : {id_buku: objek Buku}
        self.id_terpakai = set()   # SET   : cegah ID duplikat
        self.riwayat = []          # LIST  : catatan pinjam/kembali

    # ---------- VALIDASI (dipakai Create dan Update) ----------
    def _validasi(self, judul, penulis, tahun, kategori, stok):
        """
        Cek input yang sama untuk tambah & ubah.
        Berhasil -> (True, (judul, penulis, tahun, stok)) yang sudah bersih
        Gagal    -> (False, "pesan error")
        """
        judul = str(judul).strip()
        penulis = str(penulis).strip()
        if judul == "" or penulis == "":
            return (False, "Judul dan penulis tidak boleh kosong.")

        try:
            tahun = int(tahun)
            stok = int(stok)
        except ValueError:
            return (False, "Tahun dan stok harus berupa angka.")

        if stok < 0:
            return (False, "Stok tidak boleh negatif.")
        if tahun < 1000 or tahun > 2100:
            return (False, "Tahun tidak valid.")
        if kategori not in KATEGORI:
            return (False, "Kategori tidak valid.")

        return (True, (judul, penulis, tahun, stok))

    # ---------- CREATE ----------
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
        id_buku = str(id_buku).strip()
        if id_buku == "":
            return (False, "ID tidak boleh kosong.")

        # 2. Validasi field lain (dipakai juga oleh ubah_buku)
        ok, hasil = self._validasi(judul, penulis, tahun, kategori, stok)
        if not ok:
            return (False, hasil)          # hasil = pesan error
        judul, penulis, tahun, stok = hasil  # hasil = data yang sudah bersih

        # 3. Cegah ID duplikat (pengecekan set sangat cepat)
        if id_buku in self.id_terpakai:
            return (False, f"ID {id_buku} sudah dipakai.")

        # 4. Simpan: objek ke dict, ID ke set
        buku_baru = Buku(id_buku, judul, penulis, tahun, kategori, stok)
        self.daftar_buku[id_buku] = buku_baru
        self.id_terpakai.add(id_buku)
        return (True, f"Buku '{judul}' berhasil ditambahkan.")

    # ---------- READ ----------
    def semua_buku(self):
        """Kembalikan list semua objek Buku (loop atau .values())."""
        daftar = []
        for buku in self.daftar_buku.values():
            daftar.append(buku)
        return daftar

    def cari_buku(self, kata_kunci):
        """
        Loop semua buku, cocokkan kata_kunci (huruf kecil semua)
        dengan judul atau penulis. Kembalikan list hasil.
        """
        kata_kunci = kata_kunci.strip().lower()
        hasil = []
        for buku in self.daftar_buku.values():
            if kata_kunci in buku.judul.lower() or kata_kunci in buku.penulis.lower():
                hasil.append(buku)
        return hasil

    def ambil_buku(self, id_buku):
        """Ambil satu buku berdasarkan ID (None jika tidak ada)."""
        return self.daftar_buku.get(id_buku)

    # ---------- UPDATE ----------
    def ubah_buku(self, id_buku, judul, penulis, tahun, kategori, stok):
        """Cari buku by ID, ganti atributnya. Validasi seperti tambah_buku."""
        buku = self.ambil_buku(id_buku)
        if buku is None:
            return (False, f"Buku dengan ID {id_buku} tidak ditemukan.")

        ok, hasil = self._validasi(judul, penulis, tahun, kategori, stok)
        if not ok:
            return (False, hasil)
        judul, penulis, tahun, stok = hasil

        # ID tidak diubah, hanya atribut lain
        buku.judul = judul
        buku.penulis = penulis
        buku.tahun = tahun
        buku.kategori = kategori
        buku.stok = stok
        return (True, f"Buku '{judul}' berhasil diubah.")

    # ---------- DELETE ----------
    def hapus_buku(self, id_buku):
        """
        Hapus dari self.daftar_buku DAN dari self.id_terpakai.
        (Opsional) tolak jika buku sedang dipinjam.
        """
        buku = self.ambil_buku(id_buku)
        if buku is None:
            return (False, f"Buku dengan ID {id_buku} tidak ditemukan.")

        if self._hitung_pinjaman(id_buku) > 0:
            return (False, "Buku masih dipinjam, tidak bisa dihapus.")

        del self.daftar_buku[id_buku]
        self.id_terpakai.remove(id_buku)
        return (True, f"Buku '{buku.judul}' berhasil dihapus.")

    # ---------- FITUR TAMBAHAN ----------
    def _hitung_pinjaman(self, id_buku, nama=None):
        """
        Hitung berapa eksemplar buku ini yang SEDANG dipinjam,
        dengan loop pada riwayat. Jika nama diisi, hitung milik nama itu saja.
        Tiap catatan riwayat berupa tuple: (aksi, id_buku, nama, waktu).
        """
        jumlah = 0
        for aksi, id_catat, nama_catat, _waktu in self.riwayat:
            if id_catat != id_buku:
                continue
            if nama is not None and nama_catat != nama:
                continue
            if aksi == "PINJAM":
                jumlah += 1
            elif aksi == "KEMBALI":
                jumlah -= 1
        return jumlah

    def pinjam_buku(self, id_buku, nama_peminjam, waktu=None):
        """Stok dikurangi 1 (jika > 0), catat ke self.riwayat.
        waktu (opsional) dipakai untuk pengujian; biasanya dibiarkan kosong
        sehingga memakai waktu saat ini."""
        nama_peminjam = str(nama_peminjam).strip()
        if nama_peminjam == "":
            return (False, "Nama peminjam tidak boleh kosong.")

        buku = self.ambil_buku(id_buku)
        if buku is None:
            return (False, f"Buku dengan ID {id_buku} tidak ditemukan.")
        if buku.stok <= 0:
            return (False, "Stok habis, buku tidak bisa dipinjam.")

        if waktu is None:
            waktu = self._waktu_sekarang()
        buku.stok -= 1
        self.riwayat.append(("PINJAM", id_buku, nama_peminjam, waktu))

        jatuh_tempo = self._jatuh_tempo(waktu).strftime("%Y-%m-%d")
        return (True, f"{nama_peminjam} meminjam '{buku.judul}'.\n"
                      f"Batas pengembalian: {jatuh_tempo} ({BATAS_HARI} hari).")

    def kembalikan_buku(self, id_buku, nama_peminjam, waktu=None):
        """Stok ditambah 1, catat ke self.riwayat, hitung denda jika terlambat."""
        nama_peminjam = str(nama_peminjam).strip()
        buku = self.ambil_buku(id_buku)
        if buku is None:
            return (False, f"Buku dengan ID {id_buku} tidak ditemukan.")

        # Pastikan orang ini memang sedang meminjam buku tersebut
        if self._hitung_pinjaman(id_buku, nama_peminjam) <= 0:
            return (False, f"{nama_peminjam} tidak sedang meminjam buku ini.")

        # Denda dihitung dari pinjaman TERTUA yang belum dikembalikan (FIFO)
        waktu_pinjam = self._pinjaman_aktif(id_buku, nama_peminjam)[0]
        if waktu is None:
            waktu = self._waktu_sekarang()
        hari_terlambat, denda = self.hitung_denda(waktu_pinjam, waktu)

        buku.stok += 1
        self.riwayat.append(("KEMBALI", id_buku, nama_peminjam, waktu))

        pesan = f"{nama_peminjam} mengembalikan '{buku.judul}'."
        if denda > 0:
            pesan += (f"\nTerlambat {hari_terlambat} hari. "
                      f"Denda: {format_rupiah(denda)}.")
        else:
            pesan += "\nTepat waktu, tidak ada denda."
        return (True, pesan)

    def total_stok(self):
        """Hitung total stok semua buku dengan loop."""
        total = 0
        for buku in self.daftar_buku.values():
            total += buku.stok
        return total

    def _waktu_sekarang(self):
        """Waktu saat ini sebagai teks, contoh: '2026-11-26 14:30'."""
        return datetime.now().strftime(FORMAT_WAKTU)

    # ---------- BATAS WAKTU & DENDA ----------
    def _jatuh_tempo(self, waktu_pinjam):
        """Waktu pinjam (teks) + BATAS_HARI hari -> objek datetime jatuh tempo."""
        mulai = datetime.strptime(waktu_pinjam, FORMAT_WAKTU)
        return mulai + timedelta(days=BATAS_HARI)

    def hitung_denda(self, waktu_pinjam, waktu_kembali=None):
        """
        Hitung keterlambatan dan denda.
        Aturan: denda = DENDA_PER_HARI x jumlah HARI PENUH setelah jatuh tempo.
        Kembalikan tuple (hari_terlambat, denda). Tepat waktu -> (0, 0).
        """
        if waktu_kembali is None:
            sekarang = datetime.now()
        else:
            sekarang = datetime.strptime(waktu_kembali, FORMAT_WAKTU)

        selisih = sekarang - self._jatuh_tempo(waktu_pinjam)
        if selisih.days > 0:
            return (selisih.days, selisih.days * DENDA_PER_HARI)
        return (0, 0)

    def _pinjaman_aktif(self, id_buku, nama):
        """
        List waktu pinjam (teks) yang BELUM dikembalikan oleh nama ini untuk
        buku ini, urut dari yang paling lama. Tiap KEMBALI menutup pinjaman
        paling lama (antrean FIFO).
        """
        antrean = []
        for aksi, id_catat, nama_catat, waktu in self.riwayat:
            if id_catat != id_buku or nama_catat != nama:
                continue
            if aksi == "PINJAM":
                antrean.append(waktu)
            elif aksi == "KEMBALI" and len(antrean) > 0:
                antrean.pop(0)
        return antrean

    def daftar_pinjaman_detail(self, waktu_acuan=None):
        """
        Satu baris per eksemplar yang sedang dipinjam, lengkap dengan denda
        berjalan (jika sudah lewat jatuh tempo).
        Kembalikan list of tuple:
        (id_buku, judul, nama, tgl_pinjam, jatuh_tempo, hari_terlambat, denda)
        Diurutkan dari jatuh tempo paling dekat.
        """
        antrean = {}   # DICT kunci TUPLE: {(id_buku, nama): [waktu pinjam, ...]}
        for aksi, id_buku, nama, waktu in self.riwayat:
            kunci = (id_buku, nama)
            if aksi == "PINJAM":
                antrean.setdefault(kunci, []).append(waktu)
            elif aksi == "KEMBALI" and len(antrean.get(kunci, [])) > 0:
                antrean[kunci].pop(0)

        hasil = []
        for (id_buku, nama), daftar_waktu in antrean.items():
            buku = self.ambil_buku(id_buku)
            if buku is not None:
                judul = buku.judul
            else:
                judul = "(buku sudah dihapus)"
            for waktu in daftar_waktu:
                jatuh_tempo = self._jatuh_tempo(waktu)
                hari, denda = self.hitung_denda(waktu, waktu_acuan)
                hasil.append((id_buku, judul, nama, waktu,
                              jatuh_tempo.strftime("%Y-%m-%d"), hari, denda))

        hasil.sort(key=lambda baris: baris[4])   # urut tanggal jatuh tempo
        return hasil

    # ---------- INFORMASI TAMBAHAN ----------
    def daftar_peminjaman_aktif(self):
        """
        Siapa yang sedang meminjam buku apa.
        Kembalikan list of tuple: (id_buku, judul, nama, jumlah)
        """
        hitung = {}   # DICT dengan kunci TUPLE: {(id_buku, nama): jumlah}
        for aksi, id_buku, nama, _waktu in self.riwayat:
            kunci = (id_buku, nama)
            if aksi == "PINJAM":
                hitung[kunci] = hitung.get(kunci, 0) + 1
            elif aksi == "KEMBALI":
                hitung[kunci] = hitung.get(kunci, 0) - 1

        hasil = []
        for (id_buku, nama), jumlah in hitung.items():
            if jumlah > 0:
                buku = self.ambil_buku(id_buku)
                if buku is not None:
                    judul = buku.judul
                else:
                    judul = "(buku sudah dihapus)"
                hasil.append((id_buku, judul, nama, jumlah))
        return hasil

    def statistik_kategori(self):
        """
        Ringkasan per kategori.
        Kembalikan dict {kategori: (jumlah_judul, total_stok)}.
        Semua kategori di tuple KATEGORI selalu muncul (nilai 0 jika kosong).
        """
        hitung = {}
        for kategori in KATEGORI:
            hitung[kategori] = [0, 0]   # [jumlah judul, total stok]

        for buku in self.daftar_buku.values():
            hitung[buku.kategori][0] += 1
            hitung[buku.kategori][1] += buku.stok

        hasil = {}
        for kategori, (jumlah_judul, total_stok) in hitung.items():
            hasil[kategori] = (jumlah_judul, total_stok)
        return hasil

    # ---------- PENYIMPANAN DATA PERMANEN (JSON) ----------
    def simpan_ke_file(self, nama_file=FILE_DATA):
        """
        Simpan semua buku dan riwayat ke file JSON.
        Ditulis dulu ke file sementara (.tmp), baru menggantikan file asli,
        supaya file lama tidak rusak kalau program mati saat menyimpan.
        Kembalikan (True/False, pesan).
        """
        # Objek -> dict, tuple -> list (JSON tidak punya objek maupun tuple)
        daftar_buku = []
        for buku in self.daftar_buku.values():
            daftar_buku.append(buku.ke_dict())

        daftar_riwayat = []
        for catatan in self.riwayat:
            daftar_riwayat.append(list(catatan))

        data = {"buku": daftar_buku, "riwayat": daftar_riwayat}

        file_sementara = nama_file + ".tmp"
        try:
            with open(file_sementara, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            os.replace(file_sementara, nama_file)
        except OSError as error:
            return (False, f"Gagal menyimpan data: {error}")

        return (True, f"{len(daftar_buku)} buku disimpan.")

    def muat_dari_file(self, nama_file=FILE_DATA):
        """
        Muat buku dan riwayat dari file JSON.
        Data lama di memori baru diganti kalau SELURUH isi file valid,
        jadi file yang rusak tidak akan merusak data yang sedang dipakai.
        Kembalikan (True/False, pesan).
        """
        if not os.path.exists(nama_file):
            return (False, "File data belum ada.")

        buku_baru = {}
        riwayat_baru = []
        try:
            with open(nama_file, "r", encoding="utf-8") as f:
                data = json.load(f)

            for item in data["buku"]:
                buku = buku_dari_dict(item)
                if buku.id_buku in buku_baru:
                    raise ValueError(f"ID ganda di file: {buku.id_buku}")

                # Pakai aturan validasi yang sama dengan tambah/ubah buku
                ok, hasil = self._validasi(buku.judul, buku.penulis,
                                           buku.tahun, buku.kategori, buku.stok)
                if not ok:
                    raise ValueError(f"buku {buku.id_buku}: {hasil}")
                buku_baru[buku.id_buku] = buku

            for catatan in data["riwayat"]:
                aksi, id_buku, nama, waktu = catatan
                riwayat_baru.append((aksi, id_buku, nama, waktu))
        except (OSError, ValueError, KeyError, TypeError) as error:
            return (False, f"File data rusak atau tidak bisa dibaca: {error}")

        # Semua valid -> baru ganti data di memori
        self.daftar_buku = buku_baru
        self.id_terpakai = set(buku_baru.keys())   # bangun ulang set dari dict
        self.riwayat = riwayat_baru
        return (True, f"{len(buku_baru)} buku dimuat dari file.")

    # ---------- EKSPOR CSV (bisa dibuka di Excel) ----------
    def ekspor_buku_csv(self, nama_file):
        """Tulis daftar buku ke file CSV. Kembalikan (True/False, pesan)."""
        try:
            # utf-8-sig supaya Excel membaca huruf dengan benar
            with open(nama_file, "w", newline="", encoding="utf-8-sig") as f:
                tulis = csv.writer(f)
                tulis.writerow(("ID", "Judul", "Penulis", "Tahun",
                                "Kategori", "Stok"))
                for buku in self.daftar_buku.values():
                    tulis.writerow(buku.info())
        except OSError as error:
            return (False, f"Gagal mengekspor: {error}")
        return (True, f"{len(self.daftar_buku)} buku diekspor ke CSV.")

    def ekspor_riwayat_csv(self, nama_file):
        """Tulis riwayat pinjam/kembali ke file CSV."""
        try:
            with open(nama_file, "w", newline="", encoding="utf-8-sig") as f:
                tulis = csv.writer(f)
                tulis.writerow(("Aksi", "ID Buku", "Nama", "Waktu"))
                for catatan in self.riwayat:
                    tulis.writerow(catatan)
        except OSError as error:
            return (False, f"Gagal mengekspor: {error}")
        return (True, f"{len(self.riwayat)} catatan diekspor ke CSV.")

    def isi_data_contoh(self):
        """Isi 5-10 buku contoh supaya demo tidak mulai dari kosong."""
        # List of tuple: tiap tuple = (id, judul, penulis, tahun, kategori, stok)
        data_contoh = [
            ("B001", "Laskar Pelangi", "Andrea Hirata", 2005, "Fiksi", 3),
            ("B002", "Bumi Manusia", "Pramoedya Ananta Toer", 1980, "Sejarah", 2),
            ("B003", "Sapiens", "Yuval Noah Harari", 2011, "Sejarah", 4),
            ("B004", "Kosmos", "Carl Sagan", 1980, "Sains", 2),
            ("B005", "Python Crash Course", "Eric Matthes", 2015, "Teknologi", 5),
        ]
        for data in data_contoh:
            self.tambah_buku(*data)   # *data = membongkar tuple jadi argumen

    def isi_pinjaman_contoh(self):
        """Dua pinjaman contoh supaya fitur denda langsung terlihat saat demo:
        satu sudah terlambat, satu masih aman."""
        sekarang = datetime.now()
        lampau = (sekarang - timedelta(days=BATAS_HARI + 5)).strftime(FORMAT_WAKTU)
        baru = (sekarang - timedelta(days=3)).strftime(FORMAT_WAKTU)
        self.pinjam_buku("B001", "Budi", lampau)   # terlambat 5 hari
        self.pinjam_buku("B003", "Sari", baru)     # masih dalam batas