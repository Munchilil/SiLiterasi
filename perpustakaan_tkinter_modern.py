"""
PERPUSTAKAAN MINI (SiLiterasi) - Tampilan tkinter (perpustakaan_tkinter_modern.py)
Proyek UAS Pemrograman Dasar - Program Studi Sains Data, FMIPA, Universitas Negeri Surabaya
Versi modern dengan palet warna cokelat perpustakaan dan sentuhan merah muda.

PENJELASAN PROGRAM
==================
Berkas ini adalah TAMPILAN aplikasi: jendela login, jendela utama, tabel, form, dan
dialog. Semua aturan perpustakaan (validasi, stok, denda, penyimpanan) ada di
perpustakaan.py; berkas ini hanya memanggilnya, tidak mengubahnya.

Cara pakai:
    1. Tidak perlu instal apa pun (tkinter sudah bawaan Python)
    2. Taruh file ini SATU FOLDER dengan perpustakaan.py
    3. Jalankan:  python perpustakaan_tkinter_modern.py

Pembagian tugas berkas:
    perpustakaan.py                  -> logika (class Buku & Perpustakaan)
    perpustakaan_tkinter_modern.py   -> tampilan dan login (file ini)

Isi berkas (urut dari atas):
    1. WARNA, VARIAN, STATUS_TAG, FONT : semua pengaturan warna dan huruf di satu tempat
    2. EntryModern    : kolom isian dengan teks petunjuk (placeholder), bisa dikunci
    3. PelengkapNama  : autocomplete nama peminjam
    4. PanelGulir     : panel yang bisa digulir
    5. TabelModern    : tabel (Treeview) yang bisa diurutkan dengan klik judul kolom
    6. buat_tombol_modern : fungsi pembuat tombol berwarna
    7. ManajemenAkun  : akun pengguna, hash kata sandi, verifikasi login
    8. dialog_ganti_sandi, JendelaLogin, tampilkan_login : bagian login
    9. AplikasiGUI    : jendela utama (header, kartu ringkasan, form, tabel, menu, dialog)
   10. main()         : pintu masuk program

Alur program:
    main() -> ManajemenAkun() memuat akun -> tampilkan_login() menampilkan JendelaLogin
    -> jika berhasil, AplikasiGUI dibuka dan root.mainloop() menunggu aksi pengguna
    -> Logout mengulang dari jendela login; menutup jendela mengakhiri program.

Pola setiap tombol di AplikasiGUI (aksi_tambah, aksi_pinjam, dst.):
    baca isi form -> panggil method Perpustakaan -> tampilkan pesan (tampilkan_hasil)
    -> kalau berhasil: simpan_otomatis() ke JSON -> muat_tabel() agar tabel dan
    kartu ringkasan diperbarui.

Cara kerja tampilan modern:
    - Semua warna ada di SATU tempat: dict WARNA. Mau ganti warna utama? Ubah di sana.
    - Warna tombol dipilih lewat "varian" (primary, success, danger, ...): dict VARIAN.
    - Tabel dan kolom pilihan (Combobox) digaya lewat ttk.Style, murni kode Python.
    - Layout: header di atas, kartu ringkasan, panel form di kiri, tabel di kanan.

Fitur login:
    - Saat program dibuka, muncul jendela login lebih dulu.
    - Akun awal: username "admin", kata sandi "admin123". Kata sandi sementara
      ini WAJIB diganti pada login pertama.
    - Data akun disimpan di data_pengguna.json (satu folder). Kata sandi TIDAK
      disimpan sebagai teks biasa, melainkan hash PBKDF2 (SHA-256, 200.000 putaran)
      dengan garam acak yang berbeda untuk tiap akun.
    - Ada 2 peran: "admin" (boleh kelola pengguna) dan "petugas".
    - Salah kata sandi 5 kali -> login dikunci 30 detik.
    - Menu Akun: Ganti Kata Sandi, Kelola Pengguna (admin), Logout.

Kemudahan saat mengembalikan buku (sama seperti versi PySide6):
    - Klik sebuah baris di jendela "Sedang Dipinjam" -> ID buku dan nama peminjam
      langsung terisi di form utama, tinggal tekan "Kembalikan".
    - Kolom nama peminjam punya autocomplete: muncul saran nama yang sudah ada
      di riwayat (data JSON) saat mengetik.
    - Tombol "Kembalikan" dengan nama kosong: program mencari sendiri siapa yang
      sedang meminjam buku itu (kalau lebih dari satu orang, Anda diminta memilih).

Konsep Pemrograman Dasar yang diterapkan:
    GUI (tkinter), class dan pewarisan (EntryModern, TabelModern, JendelaLogin),
    percabangan dan perulangan (termasuk while True pada main), dictionary dan list,
    pengolahan file JSON dan CSV, penanganan kesalahan (try/except), dan fungsi.
"""

# hashlib: fungsi hash (dipakai PBKDF2 untuk mengacak kata sandi).
import hashlib
# hmac: membandingkan hash dengan aman (compare_digest).
import hmac
# json: baca/tulis file akun berformat JSON.
import json
# os: cek file, gabung path, ganti nama file.
import os
# re: regular expression, dipakai memeriksa format username.
import re
# secrets: pembuat angka/teks acak yang aman (untuk garam).
import secrets
# sys: info sistem, dipakai mendeteksi Windows di main().
import sys
# Impor tkinter dengan nama pendek tk (pustaka GUI bawaan Python).
import tkinter as tk
# ttk = widget bertema; messagebox = kotak pesan; filedialog = dialog pilih file.
from tkinter import ttk, messagebox, filedialog

# Logika diambil dari file perpustakaan.py (satu folder)
# Impor logika dan konstanta dari perpustakaan.py (harus satu folder).
from perpustakaan import Perpustakaan, KATEGORI, FILE_DATA, FOLDER_PROGRAM


# ======================================================================
# WARNA DAN GAYA: semua ada di sini
# ======================================================================
# Dictionary WARNA: semua warna aplikasi di satu tempat agar mudah diganti.
WARNA = {
    # Palet "perpustakaan kayu" : cokelat hangat + sentuhan dusty rose
    # Warna latar jendela.
    "latar": "#F5ECE2",        # latar jendela (krem perkamen)
    # Warna kartu/panel.
    "putih": "#FFFBF7",        # kartu dan panel (gading hangat)
    # Warna garis tipis.
    "garis": "#E7D6C4",        # garis tipis / border
    # Warna border kolom input.
    "border_input": "#D8C2AC",
    # Warna teks utama.
    "teks": "#3E2723",         # cokelat espresso
    # Warna teks redup.
    "teks_redup": "#8D6E63",
    # Warna teks petunjuk (placeholder).
    "placeholder": "#B79F8E",
    # Warna header.
    "header": "#5D4037",       # cokelat walnut
    # Warna subjudul di header.
    "header_sub": "#F2C4CE",   # pink lembut di atas header
    # Warna border input saat fokus.
    "fokus": "#C9778A",        # border kolom input saat diklik (dusty rose)
    # Warna baris yang dipilih.
    "pilih": "#F7DDE2",        # baris terpilih (pink pucat)
    # Warna judul kolom tabel.
    "heading_tabel": "#EFDFCF",
    # Warna kolom input yang terkunci.
    "input_terkunci": "#F1E5D8",
}

# DICT: nama varian -> (warna tombol, warna saat disorot mouse, warna tulisan)
# Dictionary VARIAN: nama varian -> (warna normal, warna hover, warna teks).
VARIAN = {
    # Varian utama.
    "primary": ("#8B5A3C", "#6F452B", "white"),   # cokelat pelana
    # Varian sukses (hijau).
    "success": ("#6B8E5A", "#567348", "white"),   # hijau sage
    # Varian peringatan.
    "warning": ("#C98A3B", "#A87029", "white"),   # karamel
    # Varian bahaya (merah).
    "danger":  ("#B3443F", "#923632", "white"),   # merah bata
    # Varian merah muda.
    "teal":    ("#BE6B80", "#A55569", "white"),   # dusty rose (pengganti teal)
    # Varian untuk tombol di header.
    "header":  ("#5D4037", "#7B5547", "white"),
    # Varian tombol biasa (terang).
    "biasa":   ("#FFFBF7", "#F5E6DA", "#5D4037"),
}

# DICT: status -> nama tag warna baris di tabel.
# (Treeview mewarnai satu BARIS penuh, bukan satu sel.)
# Status "aman" (Tersedia/Aman) tidak diwarnai supaya tabel tetap tenang.
# STATUS_TAG: status baris -> nama tag warna di tabel.
STATUS_TAG = {
    # Stok sisa 1 diberi warna oranye.
    "Terbatas": "oranye",
    # Stok habis diberi warna merah.
    "Habis": "merah",
    # Pinjaman terlambat diberi warna merah.
    "Terlambat": "merah",
}
# TAG_WARNA: nama tag -> warna tulisan sebenarnya.
TAG_WARNA = {
    # Warna tag oranye.
    "oranye": "#A8641A",
    # Warna tag merah.
    "merah": "#B3443F",
}

# Font standar (nama, ukuran).
FONT = ("Segoe UI", 10)
# Font tebal.
FONT_TEBAL = ("Segoe UI", 10, "bold")
# Font kecil tebal untuk label.
FONT_KECIL = ("Segoe UI", 8, "bold")
# Font judul bagian.
FONT_JUDUL_BAGIAN = ("Segoe UI", 12, "bold")
# Font angka besar di kartu ringkasan.
FONT_ANGKA = ("Segoe UI", 22, "bold")
# Font judul aplikasi.
FONT_JUDUL_APP = ("Segoe UI", 18, "bold")


# ======================================================================
# KOMPONEN: kolom input dengan placeholder (teks petunjuk abu-abu)
# ======================================================================
# EntryModern mewarisi tk.Entry (pewarisan/inheritance): Entry biasa + placeholder.
class EntryModern(tk.Entry):
    """
    tk.Entry yang tampil modern (border tipis, berubah warna saat diklik) dan
    punya placeholder. get() mengembalikan "" kalau yang tampil hanya placeholder,
    jadi kode lain bisa memakainya seperti Entry biasa.
    """
    # Konstruktor; placeholder = teks petunjuk.
    def __init__(self, induk, placeholder=""):
        # super().__init__ menjalankan konstruktor tk.Entry dengan gaya modern berikut.
        super().__init__(
            induk, font=FONT, relief="flat", bd=0,
            bg=WARNA["putih"], fg=WARNA["teks"],
            insertbackground=WARNA["teks"],
            readonlybackground=WARNA["input_terkunci"],
            highlightthickness=1,
            highlightbackground=WARNA["border_input"],
            highlightcolor=WARNA["fokus"])
        # Simpan teks placeholder.
        self.placeholder = placeholder
        # Penanda: apakah placeholder sedang tampil.
        self.placeholder_aktif = False
        # Penanda: apakah kolom sedang diklik/fokus.
        self.sedang_fokus = False
        # Saat kolom mendapat fokus, jalankan saat_fokus_masuk.
        self.bind("<FocusIn>", self.saat_fokus_masuk)
        # Saat kolom kehilangan fokus, jalankan saat_fokus_keluar.
        self.bind("<FocusOut>", self.saat_fokus_keluar)
        # Tampilkan placeholder di awal.
        self.pasang_placeholder()

    # ---------- placeholder ----------
    # Pasang placeholder bila kolom kosong.
    def pasang_placeholder(self):
        # Syarat: ada placeholder, belum tampil, dan kolom benar-benar kosong.
        if self.placeholder != "" and not self.placeholder_aktif and \
                tk.Entry.get(self) == "":
            # Isi kolom dengan teks placeholder.
            tk.Entry.insert(self, 0, self.placeholder)
            # Warnai tulisan abu-abu.
            self.config(fg=WARNA["placeholder"])
            # Tandai placeholder aktif.
            self.placeholder_aktif = True

    # Buang placeholder saat pengguna mulai mengetik.
    def buang_placeholder(self):
        # Hanya jika placeholder sedang tampil...
        if self.placeholder_aktif:
            # ...hapus seluruh isi kolom.
            tk.Entry.delete(self, 0, "end")
            # Kembalikan warna tulisan normal.
            self.config(fg=WARNA["teks"])
            # Tandai placeholder tidak aktif.
            self.placeholder_aktif = False

    # Event: kolom diklik/fokus.
    def saat_fokus_masuk(self, event):
        # Catat bahwa kolom sedang fokus.
        self.sedang_fokus = True
        # Jika kolom tidak terkunci...
        if str(self.cget("state")) == "normal":
            # ...buang placeholder agar bisa mengetik.
            self.buang_placeholder()

    # Event: fokus meninggalkan kolom.
    def saat_fokus_keluar(self, event):
        # Catat tidak lagi fokus.
        self.sedang_fokus = False
        # Jika kolom tidak terkunci...
        if str(self.cget("state")) == "normal":
            # ...pasang placeholder lagi bila kosong.
            self.pasang_placeholder()

    # ---------- pemakaian dari luar ----------
    # get() ditimpa: mengembalikan teks isian.
    def get(self):
        # Jika yang tampil hanya placeholder...
        if self.placeholder_aktif:
            # ...anggap kolom kosong.
            return ""
        # Selain itu ambil isi sebenarnya dari tk.Entry.
        return tk.Entry.get(self)

    # Mengganti seluruh isi kolom lewat kode.
    def isi(self, teks):
        """Ganti seluruh isi kolom (juga bisa dipakai saat kolom terkunci)."""
        # Simpan status kolom (normal/readonly) sekarang.
        keadaan = str(self.cget("state"))
        # Buka kunci sementara agar bisa diisi.
        self.config(state="normal")
        # Buang placeholder bila ada.
        self.buang_placeholder()
        # Hapus isi lama.
        tk.Entry.delete(self, 0, "end")
        # Masukkan teks baru (diubah ke str).
        tk.Entry.insert(self, 0, str(teks))
        # Jika teks baru kosong dan kolom tidak fokus...
        if str(teks) == "" and not self.sedang_fokus:
            # ...tampilkan placeholder lagi.
            self.pasang_placeholder()
        # Kembalikan status kolom seperti semula.
        self.config(state=keadaan)

    # Mengosongkan kolom.
    def kosongkan(self):
        # Cukup isi dengan teks kosong.
        self.isi("")

    # Mengunci/membuka kolom.
    def kunci(self, terkunci):
        """True = hanya bisa dibaca (dipakai untuk kolom ID saat mengedit)."""
        # Jika harus dikunci...
        if terkunci:
            # ...set readonly (hanya bisa dibaca).
            self.config(state="readonly")
        # Jika tidak dikunci...
        else:
            # ...kembalikan ke normal.
            self.config(state="normal")
            # Jika kosong dan tidak fokus...
            if tk.Entry.get(self) == "" and not self.sedang_fokus:
                # ...pasang placeholder.
                self.pasang_placeholder()


# ======================================================================
# KOMPONEN: autocomplete untuk kolom nama peminjam
# ======================================================================
# Class PelengkapNama: autocomplete nama (daftar saran muncul saat mengetik).
class PelengkapNama:
    """
    Autocomplete sederhana: saat mengetik, daftar saran (Listbox) muncul tepat
    di bawah kolom. Klik saran, atau tekan panah bawah lalu Enter, untuk memilih.
    fungsi_daftar = fungsi yang mengembalikan list semua nama yang mungkin.
    """
    # Konstruktor: kolom input, wadah, fungsi sumber daftar, maks baris saran.
    def __init__(self, entry, induk, fungsi_daftar, maks_baris=6):
        # Simpan kolom input yang dipantau.
        self.entry = entry
        # Simpan fungsi yang menghasilkan semua nama.
        self.fungsi_daftar = fungsi_daftar
        # Simpan batas jumlah baris saran.
        self.maks_baris = maks_baris

        # Buat Listbox (kotak saran), awalnya belum ditampilkan.
        self.kotak = tk.Listbox(
            induk, height=1, font=FONT, bd=0, activestyle="none",
            exportselection=False, bg=WARNA["putih"], fg=WARNA["teks"],
            selectbackground=WARNA["pilih"], selectforeground=WARNA["teks"],
            highlightthickness=1, highlightbackground=WARNA["border_input"])

        # Setiap tombol dilepas: perbarui saran.
        entry.bind("<KeyRelease>", self.saat_ketik)
        # Panah bawah: geser pilihan ke bawah.
        entry.bind("<Down>", self.saat_panah_bawah)
        # Panah atas: geser pilihan ke atas.
        entry.bind("<Up>", self.saat_panah_atas)
        # Enter: pilih saran.
        entry.bind("<Return>", self.saat_enter)
        # Escape: sembunyikan saran.
        entry.bind("<Escape>", self.sembunyikan)
        # add="+" : TAMBAHKAN pengikatan. Tanpa ini, bind() menimpa pengikatan
        # <FocusOut> milik EntryModern (pengelola placeholder) yang sudah ada.
        # add='+' menambah pengikatan tanpa menimpa FocusOut milik EntryModern.
        entry.bind("<FocusOut>", self.saat_fokus_keluar, add="+")
        # Klik saran: pilih saran itu.
        self.kotak.bind("<ButtonRelease-1>", self.saat_diklik)

    # Cek apakah kotak saran sedang tampil.
    def terlihat(self):
        # winfo_ismapped() True jika terlihat.
        return self.kotak.winfo_ismapped()

    # Sembunyikan kotak saran.
    def sembunyikan(self, event=None):
        # place_forget() melepas kotak dari layar.
        self.kotak.place_forget()

    # Saat fokus hilang...
    def saat_fokus_keluar(self, event):
        # Ditunda sebentar supaya klik pada saran sempat diproses dulu
        # ...tunda 150 ms agar klik pada saran sempat diproses, baru sembunyikan.
        self.entry.after(150, self.sembunyikan)

    # Dipanggil tiap tombol dilepas di kolom nama.
    def saat_ketik(self, event):
        # Abaikan tombol navigasi (ditangani fungsi lain)
        # Abaikan tombol navigasi (ditangani fungsi lain)...
        if event.keysym in ("Up", "Down", "Return", "Escape", "Tab"):
            # ...keluar dari fungsi.
            return

        # Ambil ketikan: buang spasi, huruf kecil.
        ketikan = self.entry.get().strip().lower()
        # Jika kosong...
        if ketikan == "":
            # ...sembunyikan saran...
            self.sembunyikan()
            # ...dan selesai.
            return

        # List penampung nama yang cocok.
        cocok = []
        # Loop semua nama yang mungkin.
        for nama in self.fungsi_daftar():
            # Cocok jika ketikan ada di bagian mana pun nama.
            if ketikan in nama.lower():      # cocok di bagian mana saja
                # Tambahkan ke daftar cocok.
                cocok.append(nama)

        # Sembunyikan kalau tak ada yang cocok, atau satu-satunya saran sudah
        # sama persis dengan yang diketik
        # Jika tidak ada yang cocok, atau satu-satunya saran sudah sama persis...
        if len(cocok) == 0 or (len(cocok) == 1 and cocok[0].lower() == ketikan):
            # ...sembunyikan saran...
            self.sembunyikan()
            # ...dan selesai.
            return

        # Kosongkan isi kotak saran lama.
        self.kotak.delete(0, "end")
        # Loop nama yang cocok.
        for nama in cocok:
            # Masukkan ke kotak saran.
            self.kotak.insert("end", nama)
        # Atur tinggi kotak: sebanyak saran, maksimal maks_baris.
        self.kotak.config(height=min(len(cocok), self.maks_baris))
        # place(in_=entry): posisi relatif terhadap kolom nama, tepat di bawahnya
        # Letakkan kotak tepat di bawah kolom input.
        self.kotak.place(in_=self.entry, x=0, y=0, relx=0, rely=1.0, relwidth=1.0)
        # Angkat kotak ke lapisan paling depan.
        self.kotak.lift()

    # Menggeser pilihan saran ke atas/bawah (arah +1 / -1).
    def geser_pilihan(self, arah):
        # Jumlah saran.
        jumlah = self.kotak.size()
        # Indeks saran yang sedang dipilih.
        sekarang = self.kotak.curselection()
        # Jika belum ada yang dipilih...
        if len(sekarang) == 0:
            # ...mulai dari baris pertama (arah bawah) atau terakhir (arah atas).
            indeks = 0 if arah > 0 else jumlah - 1
        # Jika sudah ada pilihan...
        else:
            # ...geser sesuai arah, dijaga agar tetap dalam batas 0..jumlah-1.
            indeks = max(0, min(jumlah - 1, sekarang[0] + arah))
        # Hapus pilihan lama.
        self.kotak.selection_clear(0, "end")
        # Pilih indeks baru.
        self.kotak.selection_set(indeks)
        # Aktifkan indeks baru.
        self.kotak.activate(indeks)
        # Gulir agar baris terlihat.
        self.kotak.see(indeks)

    # Event panah bawah.
    def saat_panah_bawah(self, event):
        # Jika kotak saran tampil...
        if self.terlihat():
            # ...geser pilihan ke bawah.
            self.geser_pilihan(1)
            # 'break' = hentikan penanganan bawaan Tk.
            return "break"

    # Event panah atas.
    def saat_panah_atas(self, event):
        # Jika kotak saran tampil...
        if self.terlihat():
            # ...geser pilihan ke atas.
            self.geser_pilihan(-1)
            # Hentikan penanganan bawaan.
            return "break"

    # Event tombol Enter.
    def saat_enter(self, event):
        # Jika saran tampil dan ada yang terpilih...
        if self.terlihat() and len(self.kotak.curselection()) > 0:
            # ...pakai saran itu.
            self.pilih()
            # Hentikan penanganan bawaan Enter.
            return "break"

    # Event klik pada saran.
    def saat_diklik(self, event):
        # Pilih saran yang diklik.
        self.pilih()

    # Memasukkan saran terpilih ke kolom input.
    def pilih(self):
        # Ambil indeks yang dipilih.
        pilihan = self.kotak.curselection()
        # Jika tidak ada...
        if len(pilihan) == 0:
            # ...keluar.
            return
        # Ambil teks nama yang dipilih.
        nama = self.kotak.get(pilihan[0])
        # Isi kolom input dengan nama itu.
        self.entry.isi(nama)
        # Sembunyikan kotak saran.
        self.sembunyikan()
        # Kembalikan fokus ke kolom input.
        self.entry.focus_set()
        # Pindahkan kursor ke akhir teks.
        self.entry.icursor("end")


# ======================================================================
# KOMPONEN: panel yang bisa digulir (dipakai untuk panel form di kiri)
# ======================================================================
# PanelGulir mewarisi tk.Frame: panel yang bisa digulir.
class PanelGulir(tk.Frame):
    """
    Panel dengan lebar tetap. Kalau isinya lebih tinggi dari jendela, muncul
    scrollbar dan roda mouse bisa dipakai, jadi isi tidak pernah terpotong.
    Letakkan widget di dalam atribut .isi
    """
    # Konstruktor: induk dan lebar panel.
    def __init__(self, induk, lebar):
        # Buat Frame dengan lebar tetap.
        super().__init__(induk, bg=WARNA["latar"], width=lebar)
        # Kunci lebar sesuai parameter.
        self.pack_propagate(False)       # lebar dikunci sesuai parameter

        # Canvas = area gambar yang bisa digulir.
        self.kanvas = tk.Canvas(self, bg=WARNA["latar"], highlightthickness=0,
                                bd=0)
        # Scrollbar vertikal yang terhubung ke canvas.
        self.bar = ttk.Scrollbar(self, orient="vertical",
                                 command=self.kanvas.yview,
                                 style="Modern.Vertical.TScrollbar")
        # Hubungkan posisi canvas ke scrollbar.
        self.kanvas.configure(yscrollcommand=self.bar.set)
        # Penanda: scrollbar belum terlihat.
        self.bar_terlihat = False

        # Frame isi (tempat widget diletakkan) di dalam canvas.
        self.isi = tk.Frame(self.kanvas, bg=WARNA["latar"])
        # Tempelkan frame isi ke canvas di pojok kiri atas.
        self.jendela_isi = self.kanvas.create_window(
            (0, 0), window=self.isi, anchor="nw")
        # Tampilkan canvas memenuhi panel.
        self.kanvas.pack(side="left", fill="both", expand=True)

        # Jika ukuran isi berubah, perbarui area gulir.
        self.isi.bind("<Configure>", self.perbarui)
        # Jika ukuran canvas berubah, sesuaikan lebar isi.
        self.kanvas.bind("<Configure>", self.saat_kanvas_berubah)

        # Roda mouse (Windows/macOS: MouseWheel, Linux: Button-4/5)
        # Roda mouse Windows/macOS.
        self.bind_all("<MouseWheel>", self.saat_roda)
        # Roda mouse Linux (naik).
        self.bind_all("<Button-4>", self.saat_roda_linux)
        # Roda mouse Linux (turun).
        self.bind_all("<Button-5>", self.saat_roda_linux)

    # Dipanggil saat ukuran canvas berubah.
    def saat_kanvas_berubah(self, event):
        # Isi selalu selebar kanvas
        # Lebarkan isi sebesar canvas.
        self.kanvas.itemconfigure(self.jendela_isi, width=event.width)
        # Perbarui scrollbar.
        self.perbarui()

    # Memperbarui area gulir dan menampilkan/menyembunyikan scrollbar.
    def perbarui(self, event=None):
        # Atur area yang bisa digulir sesuai ukuran isi.
        self.kanvas.configure(scrollregion=self.kanvas.bbox("all"))
        # Perlu gulir bila tinggi isi > tinggi canvas.
        perlu_gulir = self.isi.winfo_reqheight() > self.kanvas.winfo_height()
        # Jika perlu gulir dan scrollbar belum tampil...
        if perlu_gulir and not self.bar_terlihat:
            # ...tampilkan scrollbar...
            self.bar.pack(side="right", fill="y")
            # ...catat sudah tampil.
            self.bar_terlihat = True
        # Jika tidak perlu gulir tetapi scrollbar masih tampil...
        elif not perlu_gulir and self.bar_terlihat:
            # ...sembunyikan scrollbar...
            self.bar.pack_forget()
            # ...catat tersembunyi...
            self.bar_terlihat = False
            # ...dan kembalikan posisi ke atas.
            self.kanvas.yview_moveto(0)

    # Cek apakah mouse berada di atas panel ini.
    def pointer_di_dalam(self):
        """True jika kursor mouse sedang berada di atas panel ini."""
        # Ambil koordinat mouse di layar.
        x, y = self.winfo_pointerxy()
        # Cari widget yang berada di bawah mouse.
        widget = self.winfo_containing(x, y)
        # Telusuri ke atas lewat induk-induknya.
        while widget is not None:
            # Jika salah satunya adalah panel ini...
            if widget is self:
                # ...mouse ada di dalam panel.
                return True
            # Naik ke induk berikutnya.
            widget = widget.master
        # Tidak ketemu: mouse di luar panel.
        return False

    # Event roda mouse (Windows/macOS).
    def saat_roda(self, event):
        # Hanya gulir jika scrollbar tampil dan mouse di atas panel.
        if self.bar_terlihat and self.pointer_di_dalam():
            # delta > 0 berarti roda ke atas: gulir ke atas, selain itu ke bawah.
            self.kanvas.yview_scroll(-1 if event.delta > 0 else 1, "units")

    # Event roda mouse (Linux).
    def saat_roda_linux(self, event):
        # Hanya gulir jika scrollbar tampil dan mouse di atas panel.
        if self.bar_terlihat and self.pointer_di_dalam():
            # Button-4 = ke atas, Button-5 = ke bawah.
            self.kanvas.yview_scroll(-1 if event.num == 4 else 1, "units")


# ======================================================================
# KOMPONEN: tabel (Treeview) dengan urut kolom dan pilihan baris
# ======================================================================
# TabelModern mewarisi tk.Frame: tabel yang bisa diurutkan lewat klik judul kolom.
class TabelModern(tk.Frame):
    """
    Tabel bergaya modern.
    - Klik judul kolom untuk mengurutkan (tanda panah muncul di judul).
    - Angka diurutkan sebagai angka, teks diurutkan sebagai teks.
    - Data asli (tuple) disimpan sendiri di self.baris, jadi tidak bergantung
      pada teks yang dikembalikan Treeview.
    """
    # Konstruktor: nama kolom, lebar kolom, kolom yang melebar, tinggi baris.
    def __init__(self, induk, nama_kolom, lebar_kolom, kolom_melebar=None,
                 tinggi=10):
        # Buat Frame dasar.
        super().__init__(induk, bg=WARNA["putih"])
        # Simpan nama kolom sebagai list.
        self.nama_kolom = list(nama_kolom)
        # List data asli (tiap baris berupa tuple).
        self.baris = []             # LIST of TUPLE: data asli
        # Dictionary: id baris Treeview -> tuple data asli.
        self.peta = {}              # DICT: iid Treeview -> tuple data asli
        # Indeks kolom yang menentukan warna baris.
        self.kolom_status = None    # indeks kolom yang menentukan warna baris
        # Kolom yang sedang dipakai mengurutkan (awal: kolom 0).
        self.urut_kolom = 0
        # False = urut naik, True = urut turun.
        self.urut_turun = False
        # Fungsi yang dipanggil saat pilihan baris berubah.
        self.saat_pilih = None      # fungsi yang dipanggil saat pilihan berubah

        # List id internal kolom.
        self.id_kolom = []
        # Untuk tiap kolom...
        for i in range(len(self.nama_kolom)):
            # ...buat id 'k0', 'k1', dst.
            self.id_kolom.append(f"k{i}")

        # Buat Treeview (tabel) tanpa kolom pohon, satu baris dipilih sekali.
        self.tree = ttk.Treeview(self, columns=self.id_kolom, show="headings",
                                 selectmode="browse", height=tinggi,
                                 style="Modern.Treeview")
        # Atur setiap kolom: judul, klik judul, dan lebar.
        for i, nama in enumerate(self.nama_kolom):
            # lambda k=i: nilai i "dibekukan" per tombol, bukan nilai terakhir loop
            # Judul kolom; saat diklik panggil urutkan(k). lambda k=i membekukan nilai i.
            self.tree.heading(self.id_kolom[i], text=nama, anchor="w",
                              command=lambda k=i: self.urutkan(k))
            # Atur lebar kolom; hanya kolom 'melebar' yang ikut mengembang.
            self.tree.column(self.id_kolom[i], width=lebar_kolom[i], minwidth=40,
                             anchor="w", stretch=(i == kolom_melebar))

        # Scrollbar vertikal untuk tabel.
        bar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview,
                            style="Modern.Vertical.TScrollbar")
        # Hubungkan posisi tabel ke scrollbar.
        self.tree.configure(yscrollcommand=bar.set)
        # Tampilkan tabel di kiri, memenuhi ruang.
        self.tree.pack(side="left", fill="both", expand=True)
        # Tampilkan scrollbar di kanan.
        bar.pack(side="right", fill="y")

        # Untuk tiap tag warna...
        for nama_tag, warna in TAG_WARNA.items():
            # ...daftarkan warna tulisannya di tabel.
            self.tree.tag_configure(nama_tag, foreground=warna)

        # Saat pilihan baris berubah, panggil saat_pilihan_berubah.
        self.tree.bind("<<TreeviewSelect>>", self.saat_pilihan_berubah)

    # ---------- mengisi ----------
    # Mengisi tabel dari list of tuple.
    def isi(self, daftar_baris, kolom_status=None):
        """Isi tabel dari list of tuple. kolom_status = indeks kolom yang
        isinya (mis. 'Habis') menentukan warna baris."""
        # Simpan salinan data asli.
        self.baris = list(daftar_baris)
        # Simpan indeks kolom status.
        self.kolom_status = kolom_status

        # Kolom yang seluruh isinya angka dirata-tengahkan
        # Periksa tiap kolom: apakah isinya angka semua.
        for i in range(len(self.nama_kolom)):
            # Asumsikan semua angka (jika data tidak kosong).
            semua_angka = len(self.baris) > 0
            # Telusuri tiap baris data.
            for baris in self.baris:
                # Jika ada nilai yang bukan int...
                if not isinstance(baris[i], int):
                    # ...berarti bukan kolom angka.
                    semua_angka = False
            # Kolom angka dirata-tengahkan, kolom teks rata kiri.
            posisi = "center" if semua_angka else "w"
            # Terapkan rata isi kolom.
            self.tree.column(self.id_kolom[i], anchor=posisi)
            # Terapkan rata judul kolom.
            self.tree.heading(self.id_kolom[i], anchor=posisi)

        # Gambar ulang tabel.
        self.tampilkan()

    # Kunci pengurutan: nilai yang dipakai membandingkan baris.
    def kunci_urut(self, baris):
        # Ambil nilai di kolom pengurutan.
        nilai = baris[self.urut_kolom]
        # Jika angka...
        if isinstance(nilai, int):
            # ...urutkan sebagai angka.
            return nilai
        # Jika teks, urutkan sebagai teks huruf kecil.
        return str(nilai).lower()

    # Menggambar ulang semua baris sesuai urutan.
    def tampilkan(self):
        """Gambar ulang semua baris sesuai urutan yang aktif."""
        # Untuk setiap baris lama di tabel...
        for iid in self.tree.get_children():
            # ...hapus.
            self.tree.delete(iid)
        # Kosongkan peta id baris.
        self.peta = {}

        # Urutkan data sesuai kolom dan arah yang aktif.
        terurut = sorted(self.baris, key=self.kunci_urut, reverse=self.urut_turun)
        # Telusuri data terurut dengan nomor urut.
        for nomor, baris in enumerate(terurut):
            # Buat id baris 'r0', 'r1', dst.
            iid = f"r{nomor}"
            # Awalnya tanpa tag warna.
            tag = ()
            # Jika ada kolom status...
            if self.kolom_status is not None:
                # ...cari nama tag dari status baris (None jika aman).
                nama_tag = STATUS_TAG.get(baris[self.kolom_status])
                # Jika ada tag warna...
                if nama_tag is not None:
                    # ...pakai tag itu.
                    tag = (nama_tag,)
            # Masukkan baris ke tabel beserta tag warnanya.
            self.tree.insert("", "end", iid=iid, values=baris, tags=tag)
            # Catat data asli baris ini di peta.
            self.peta[iid] = baris

        # Perbarui tanda panah di judul kolom.
        self.perbarui_panah()

    # Memberi tanda panah naik/turun pada kolom pengurutan.
    def perbarui_panah(self):
        # Telusuri tiap kolom.
        for i, nama in enumerate(self.nama_kolom):
            # Mulai dari nama kolom biasa.
            teks = nama
            # Jika ini kolom pengurutan...
            if i == self.urut_kolom:
                # ...tambahkan panah (turun atau naik).
                teks = nama + ("  \u25BC" if self.urut_turun else "  \u25B2")
            # Pasang teks judul.
            self.tree.heading(self.id_kolom[i], text=teks)

    # Dipanggil saat judul kolom diklik.
    def urutkan(self, kolom):
        """Dipanggil saat judul kolom diklik. Klik lagi = balik arah."""
        # Ingat baris yang sedang dipilih.
        terpilih = self.baris_terpilih()
        # Jika kolom yang sama diklik lagi...
        if self.urut_kolom == kolom:
            # ...balik arah urutan.
            self.urut_turun = not self.urut_turun
        # Jika kolom berbeda...
        else:
            # ...pakai kolom baru...
            self.urut_kolom = kolom
            # ...mulai dari urut naik.
            self.urut_turun = False
        # Gambar ulang tabel.
        self.tampilkan()
        # Jika sebelumnya ada baris terpilih...
        if terpilih is not None:            # pulihkan baris yang tadi terpilih
            # ...cari barisnya di tabel baru.
            for iid, baris in self.peta.items():
                # Jika datanya sama...
                if baris == terpilih:
                    # ...pilih lagi baris itu...
                    self.tree.selection_set(iid)
                    # ...dan gulir sampai terlihat...
                    self.tree.see(iid)
                    # ...lalu berhenti mencari.
                    break

    # ---------- pilihan ----------
    # Dipanggil saat pilihan baris berubah.
    def saat_pilihan_berubah(self, event):
        # Jika ada fungsi pendengar...
        if self.saat_pilih is not None:
            # ...panggil.
            self.saat_pilih()

    # Ambil data asli baris terpilih.
    def baris_terpilih(self):
        """Tuple data asli dari baris terpilih, atau None."""
        # Ambil id baris terpilih.
        pilihan = self.tree.selection()
        # Jika tidak ada...
        if len(pilihan) == 0:
            # ...kembalikan None.
            return None
        # Kembalikan tuple data asli.
        return self.peta.get(pilihan[0])

    # Memilih baris berdasarkan nilai suatu kolom.
    def pilih_berdasarkan(self, kolom, nilai):
        """Pilih baris yang kolom ke-'kolom'-nya sama dengan nilai.
        Kembalikan True jika ketemu."""
        # Telusuri semua baris.
        for iid, baris in self.peta.items():
            # Jika nilai kolom sama dengan yang dicari...
            if str(baris[kolom]) == nilai:
                # ...pilih baris itu...
                self.tree.selection_set(iid)
                # ...gulir sampai terlihat...
                self.tree.see(iid)
                # ...kembalikan True (ketemu).
                return True
        # Tidak ketemu: False.
        return False

    # Membatalkan pilihan baris.
    def lepas_pilihan(self):
        # Untuk tiap baris terpilih...
        for iid in self.tree.selection():
            # ...lepaskan pilihan.
            self.tree.selection_remove(iid)

    # Jumlah baris di tabel.
    def jumlah_baris(self):
        # Panjang peta = jumlah baris.
        return len(self.peta)

    # Memasang aksi saat baris diklik.
    def pasang_klik(self, fungsi):
        """Baris yang diklik dikirim ke fungsi sebagai list teks."""
        # Kursor berubah jadi tangan.
        self.tree.config(cursor="hand2")

        # Fungsi di dalam fungsi untuk menangani klik.
        def saat_klik(event):
            # Abaikan klik selain pada sel (mis. judul kolom).
            if self.tree.identify_region(event.x, event.y) != "cell":
                # Keluar.
                return
            # Cari id baris yang diklik.
            iid = self.tree.identify_row(event.y)
            # Jika baris valid...
            if iid in self.peta:
                # ...siapkan list teks.
                nilai = []
                # Telusuri tiap isi baris...
                for isi in self.peta[iid]:
                    # ...ubah ke teks.
                    nilai.append(str(isi))
                # Kirim ke fungsi yang dipasang.
                fungsi(nilai)

        # Jalankan saat_klik ketika tombol mouse dilepas di tabel.
        self.tree.bind("<ButtonRelease-1>", saat_klik)


# ======================================================================
# TOMBOL MODERN (fungsi biasa, dipakai jendela login dan jendela utama)
# ======================================================================
# Fungsi pembuat tombol berwarna.
def buat_tombol_modern(induk, teks, perintah, varian="biasa"):
    """Buat satu tombol. varian menentukan warna (lihat dict VARIAN)."""
    # Ambil warna dari VARIAN: normal, hover, teks.
    warna, warna_hover, warna_teks = VARIAN[varian]
    # Tombol biasa...
    if varian == "biasa":
        # ...pakai garis border input.
        garis = WARNA["border_input"]
    # Tombol header...
    elif varian == "header":
        # ...pakai garis merah muda.
        garis = "#E3A8B6"
    # Selain itu...
    else:
        # ...garis sewarna tombol.
        garis = warna

    # Buat tombol tk.Button lengkap dengan gaya.
    tombol = tk.Button(
        induk, text=teks, command=perintah, font=FONT_TEBAL,
        bg=warna, fg=warna_teks, activebackground=warna_hover,
        activeforeground=warna_teks, relief="flat", bd=0, cursor="hand2",
        highlightthickness=1, highlightbackground=garis, padx=14, pady=7)
    # Efek sorot: warna berubah saat mouse di atas tombol
    # Mouse masuk: ganti ke warna hover.
    tombol.bind("<Enter>", lambda event: tombol.config(bg=warna_hover))
    # Mouse keluar: kembali ke warna normal.
    tombol.bind("<Leave>", lambda event: tombol.config(bg=warna))
    # Kembalikan tombol.
    return tombol


# ======================================================================
# AKUN PENGGUNA: penyimpanan + kata sandi ter-hash
# ======================================================================
# Path file data akun.
FILE_PENGGUNA = os.path.join(FOLDER_PROGRAM, "data_pengguna.json")
# TUPLE peran yang tersedia.
PERAN = ("admin", "petugas")
# Jumlah putaran hash PBKDF2 (makin besar makin sulit ditebak).
PUTARAN_HASH = 200_000     # makin besar makin lambat ditebak (brute force)
# Batas salah kata sandi sebelum dikunci.
MAKS_PERCOBAAN = 5         # salah sebanyak ini -> login dikunci
# Lama penguncian login (detik).
DETIK_KUNCI = 30           # lama login dikunci (detik)
# Panjang minimal kata sandi.
MIN_SANDI = 6
# Kata sandi awal akun admin.
SANDI_AWAL = "admin123"


# Class ManajemenAkun: mengelola akun dan kata sandi (disimpan sebagai hash).
class ManajemenAkun:
    """
    Menyimpan akun di file JSON. Struktur data:
        self.pengguna = {username: {"nama", "peran", "garam", "hash", "wajib_ganti"}}
    Kata sandi tidak pernah disimpan apa adanya: yang disimpan adalah hash
    PBKDF2 dari (kata sandi + garam acak), jadi isi file tidak bisa dibaca balik.
    """
    # Konstruktor.
    def __init__(self, nama_file=FILE_PENGGUNA):
        # Simpan nama file akun.
        self.nama_file = nama_file
        # Dictionary akun: username -> data.
        self.pengguna = {}
        # Pesan untuk jendela login.
        self.catatan = ""          # pesan untuk jendela login (mis. file rusak)
        # Muat akun dari file.
        self.muat()
        # Jika belum ada akun sama sekali...
        if len(self.pengguna) == 0:
            # ...buat akun admin awal (wajib ganti sandi)...
            self.catat("admin", "Administrator", SANDI_AWAL, "admin", True)
            # ...dan simpan.
            self.simpan()

    # ---------- bagian dalam ----------
    # Menghitung hash kata sandi.
    def _hash(self, kata_sandi, garam_hex):
        # PBKDF2-HMAC dengan SHA-256: sandi + garam diacak berulang kali.
        hasil = hashlib.pbkdf2_hmac(
            "sha256", kata_sandi.encode("utf-8"),
            bytes.fromhex(garam_hex), PUTARAN_HASH)
        # Ubah hasil biner jadi teks heksadesimal.
        return hasil.hex()

    # Membuat/menimpa data satu akun.
    def catat(self, username, nama, kata_sandi, peran, wajib_ganti):
        # Buat garam acak 16 byte (heks).
        garam = secrets.token_hex(16)
        # Simpan data akun: nama, peran, garam, hash, dan status wajib ganti.
        self.pengguna[username] = {
            "nama": nama, "peran": peran, "garam": garam,
            "hash": self._hash(kata_sandi, garam), "wajib_ganti": wajib_ganti}

    # Salinan data akun TANPA hash/garam.
    def _salinan(self, username):
        # Ambil data akun.
        data = self.pengguna[username]
        # Kembalikan dict yang aman ditampilkan.
        return {"username": username, "nama": data["nama"],
                "peran": data["peran"], "wajib_ganti": data["wajib_ganti"]}

    # ---------- file ----------
    # Memuat akun dari file.
    def muat(self):
        # Jika file belum ada...
        if not os.path.exists(self.nama_file):
            # ...tidak ada yang dimuat.
            return
        # try: file bisa rusak.
        try:
            # Buka file akun.
            with open(self.nama_file, "r", encoding="utf-8") as f:
                # Ubah JSON jadi dict.
                data = json.load(f)
            # Dictionary hasil sementara.
            hasil = {}
            # Telusuri tiap akun.
            for username, d in data.items():
                # Susun ulang data dengan tipe yang dipastikan benar.
                hasil[username] = {
                    "nama": str(d["nama"]), "peran": d["peran"],
                    "garam": d["garam"], "hash": d["hash"],
                    "wajib_ganti": bool(d.get("wajib_ganti", False))}
                # Pastikan garam valid (heks), kalau tidak ValueError.
                bytes.fromhex(d["garam"])      # pastikan garam valid
            # Semua valid: pakai sebagai data akun.
            self.pengguna = hasil
        # Tangkap semua jenis kesalahan baca/format.
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            # File rusak: amankan, lalu mulai dengan akun awal
            # Coba amankan file rusak...
            try:
                # ...dengan mengganti namanya jadi .rusak.
                os.replace(self.nama_file, self.nama_file + ".rusak")
            # Jika gagal...
            except OSError:
                # ...abaikan.
                pass
            # Mulai dengan akun kosong.
            self.pengguna = {}
            # Simpan pesan untuk jendela login.
            self.catatan = ("File akun rusak dan diamankan sebagai "
                            "data_pengguna.json.rusak. Akun awal dibuat ulang.")

    # Menyimpan akun ke file.
    def simpan(self):
        # Nama file sementara.
        sementara = self.nama_file + ".tmp"
        # try: penulisan bisa gagal.
        try:
            # Buka file sementara.
            with open(sementara, "w", encoding="utf-8") as f:
                # Tulis akun sebagai JSON.
                json.dump(self.pengguna, f, indent=2, ensure_ascii=False)
            # Ganti file asli dengan file sementara (penulisan aman).
            os.replace(sementara, self.nama_file)       # tulis aman (atomik)
            # Berhasil.
            return True, "Data akun tersimpan."
        # Jika gagal...
        except OSError as galat:
            # ...kembalikan pesan galat.
            return False, f"Gagal menyimpan data akun: {galat}"

    # ---------- pemakaian dari luar ----------
    # Memeriksa username + kata sandi.
    def verifikasi(self, username, kata_sandi):
        """Kembalikan dict pengguna kalau cocok, None kalau salah."""
        # Rapikan username: tanpa spasi, huruf kecil.
        username = username.strip().lower()
        # Ambil data akun (None jika tidak ada).
        data = self.pengguna.get(username)
        # Hash tetap dihitung walau username tidak ada, supaya waktu prosesnya
        # sama dan orang luar tidak bisa menebak username mana yang valid.
        # Pakai garam asli, atau garam palsu jika username tidak ada.
        garam = data["garam"] if data is not None else "00" * 16
        # Hitung hash sandi yang dicoba (selalu dihitung agar waktunya sama).
        hash_dicoba = self._hash(kata_sandi, garam)
        # Jika username tidak ada...
        if data is None:
            # ...gagal.
            return None
        # Bandingkan hash dengan cara aman terhadap serangan waktu.
        if not hmac.compare_digest(hash_dicoba, data["hash"]):
            # Jika tidak cocok: gagal.
            return None
        # Cocok: kembalikan data akun.
        return self._salinan(username)

    # Ambil data akun berdasarkan username.
    def ambil(self, username):
        # Jika akun ada...
        if username in self.pengguna:
            # ...kembalikan salinannya.
            return self._salinan(username)
        # Jika tidak: None.
        return None

    # Apakah admin masih memakai sandi awal.
    def masih_akun_awal(self):
        """True selama akun admin bawaan belum mengganti kata sandinya."""
        # Ambil data admin.
        data = self.pengguna.get("admin")
        # True jika admin ada dan masih wajib ganti sandi.
        return data is not None and data["wajib_ganti"]

    # Membuat akun baru dengan validasi.
    def buat_akun(self, username, nama, kata_sandi, peran):
        # Rapikan username.
        username = username.strip().lower()
        # Rapikan nama.
        nama = nama.strip()
        # Username harus 3-20 karakter huruf kecil/angka/garis bawah.
        if not re.fullmatch(r"[a-z0-9_]{3,20}", username):
            # Gagal: format username salah.
            return False, "Username 3-20 karakter: huruf kecil, angka, atau garis bawah."
        # Jika username sudah ada...
        if username in self.pengguna:
            # ...gagal.
            return False, "Username sudah dipakai."
        # Nama wajib diisi dan maksimal 40 karakter.
        if nama == "" or len(nama) > 40:
            # Gagal: nama tidak valid.
            return False, "Nama lengkap wajib diisi (maksimal 40 karakter)."
        # Peran harus ada di tuple PERAN.
        if peran not in PERAN:
            # Gagal: peran tidak dikenal.
            return False, "Peran tidak dikenal."
        # Kata sandi minimal MIN_SANDI karakter.
        if len(kata_sandi) < MIN_SANDI:
            # Gagal: sandi terlalu pendek.
            return False, f"Kata sandi minimal {MIN_SANDI} karakter."
        # Akun buatan admin wajib ganti kata sandi saat login pertama
        # Buat akun; wajib ganti sandi saat login pertama.
        self.catat(username, nama, kata_sandi, peran, True)
        # Simpan ke file.
        ok, pesan = self.simpan()
        # Jika gagal menyimpan...
        if not ok:
            # ...kembalikan pesan gagal.
            return False, pesan
        # Berhasil.
        return True, f"Akun {username} dibuat."

    # Mengganti kata sandi.
    def ganti_sandi(self, username, sandi_lama, sandi_baru):
        # Verifikasi sandi lama dulu; jika salah...
        if self.verifikasi(username, sandi_lama) is None:
            # ...gagal.
            return False, "Kata sandi saat ini salah."
        # Sandi baru minimal MIN_SANDI karakter.
        if len(sandi_baru) < MIN_SANDI:
            # Gagal: terlalu pendek.
            return False, f"Kata sandi baru minimal {MIN_SANDI} karakter."
        # Sandi baru tidak boleh sama dengan yang lama.
        if sandi_baru == sandi_lama:
            # Gagal: sama dengan sandi lama.
            return False, "Kata sandi baru harus berbeda dari yang lama."
        # Ambil data akun.
        data = self.pengguna[username]
        # Buat ulang hash dengan sandi baru; wajib_ganti jadi False.
        self.catat(username, data["nama"], sandi_baru, data["peran"], False)
        # Simpan dan kembalikan hasilnya.
        return self.simpan()

    # Menghapus akun; parameter oleh = pengguna yang sedang login.
    def hapus_akun(self, username, oleh):
        """oleh = username yang sedang login (tidak boleh menghapus dirinya)."""
        # Jika akun tidak ada...
        if username not in self.pengguna:
            # ...gagal.
            return False, "Akun tidak ditemukan."
        # Jika mencoba menghapus akun sendiri...
        if username == oleh:
            # ...tolak.
            return False, "Anda tidak bisa menghapus akun yang sedang dipakai."
        # Hitung jumlah admin dari 0.
        jumlah_admin = 0
        # Telusuri semua akun.
        for data in self.pengguna.values():
            # Jika perannya admin...
            if data["peran"] == "admin":
                # ...tambah 1.
                jumlah_admin += 1
        # Jangan hapus admin terakhir...
        if self.pengguna[username]["peran"] == "admin" and jumlah_admin <= 1:
            # ...tolak dengan pesan.
            return False, "Harus tersisa minimal satu admin."
        # Hapus akun dari dictionary.
        del self.pengguna[username]
        # Simpan perubahan.
        ok, pesan = self.simpan()
        # Jika gagal menyimpan...
        if not ok:
            # ...kembalikan pesan gagal.
            return False, pesan
        # Berhasil.
        return True, f"Akun {username} dihapus."

    # Daftar akun untuk tabel.
    def daftar_baris(self):
        """LIST of TUPLE (username, nama, peran) untuk ditampilkan di tabel."""
        # List penampung.
        baris = []
        # Telusuri tiap akun.
        for username, data in self.pengguna.items():
            # Tambahkan tuple (username, nama, peran).
            baris.append((username, data["nama"], data["peran"]))
        # Kembalikan daftar.
        return baris


# ======================================================================
# DIALOG GANTI KATA SANDI (dipakai jendela login dan jendela utama)
# ======================================================================
# Dialog untuk mengganti kata sandi; kembalikan True jika berhasil.
def dialog_ganti_sandi(induk, akun, username, sandi_lama=None, wajib=False):
    """
    Kembalikan True kalau kata sandi berhasil diganti.
    sandi_lama diisi -> kolom 'kata sandi saat ini' disembunyikan (dipakai saat
    login pertama, karena kata sandi sementara baru saja diketik).
    """
    # Buat jendela dialog baru (Toplevel).
    dialog = tk.Toplevel(induk)
    # Beri judul jendela.
    dialog.title("Ganti kata sandi")
    # Warna latar jendela.
    dialog.configure(bg=WARNA["latar"])
    # Ukuran jendela tidak bisa diubah.
    dialog.resizable(False, False)
    # Dialog muncul di atas jendela induk.
    dialog.transient(induk)
    # Dictionary hasil (dipakai di fungsi dalam).
    hasil = {"berhasil": False}

    # Frame isi dialog.
    isi = tk.Frame(dialog, bg=WARNA["latar"])
    # Tampilkan dengan jarak tepi.
    isi.pack(fill="both", expand=True, padx=20, pady=18)

    # Pilih judul sesuai mode wajib atau biasa.
    judul = "Buat kata sandi baru" if wajib else "Ganti kata sandi"
    # Label judul dialog.
    tk.Label(isi, text=judul, font=FONT_JUDUL_BAGIAN, anchor="w",
             bg=WARNA["latar"], fg=WARNA["teks"]).pack(fill="x")
    # Jika wajib ganti sandi...
    if wajib:
        # ...tampilkan label penjelasan.
        tk.Label(isi, text="Ini login pertama Anda. Ganti kata sandi sementara\n"
                           "sebelum melanjutkan.",
                 font=("Segoe UI", 9), anchor="w", justify="left",
                 bg=WARNA["latar"], fg=WARNA["teks_redup"]).pack(fill="x", pady=(2, 0))

    # List semua kolom sandi (untuk tombol 'Tampilkan').
    daftar_kolom = []          # semua kolom sandi (untuk tombol 'Tampilkan')

    # Fungsi dalam: membuat satu label + kolom sandi.
    def tambah_kolom(teks_label):
        # Buat label.
        tk.Label(isi, text=teks_label, font=FONT_KECIL, anchor="w",
                 bg=WARNA["latar"], fg=WARNA["teks_redup"]).pack(fill="x", pady=(12, 3))
        # Buat kolom input.
        entry = EntryModern(isi)
        # Sembunyikan karakter dengan titik.
        entry.config(show="\u2022", width=34)
        # Tampilkan kolom.
        entry.pack(fill="x", ipady=6)
        # Catat di daftar kolom.
        daftar_kolom.append(entry)
        # Kembalikan kolom.
        return entry

    # Awalnya kolom sandi lama kosong (None).
    entry_lama = None
    # Jika sandi lama belum diketahui...
    if sandi_lama is None:
        # ...buat kolomnya.
        entry_lama = tambah_kolom("KATA SANDI SAAT INI")
    # Kolom sandi baru.
    entry_baru = tambah_kolom(f"KATA SANDI BARU (MIN. {MIN_SANDI} KARAKTER)")
    # Kolom ulangi sandi baru.
    entry_ulang = tambah_kolom("ULANGI KATA SANDI BARU")

    # Variabel tk (True/False) untuk kotak centang.
    tampil = tk.BooleanVar(value=False)

    # Fungsi: menampilkan/menyembunyikan sandi.
    def ubah_tampil():
        # Telusuri semua kolom sandi.
        for entry in daftar_kolom:
            # Tampilkan teks asli atau titik sesuai centang.
            entry.config(show="" if tampil.get() else "\u2022")

    # Buat kotak centang 'Tampilkan kata sandi'.
    tk.Checkbutton(
        isi, text="Tampilkan kata sandi", variable=tampil, command=ubah_tampil,
        font=("Segoe UI", 9), bg=WARNA["latar"], fg=WARNA["teks_redup"],
        activebackground=WARNA["latar"], activeforeground=WARNA["teks"],
        selectcolor=WARNA["putih"], bd=0, highlightthickness=0,
        cursor="hand2").pack(anchor="w", pady=(10, 0))

    # Label untuk pesan galat (merah).
    label_galat = tk.Label(isi, text="", font=("Segoe UI", 9), anchor="w",
                           justify="left", wraplength=320, bg=WARNA["latar"],
                           fg=VARIAN["danger"][0])
    # Tampilkan label galat.
    label_galat.pack(fill="x", pady=(8, 0))

    # Fungsi: dijalankan saat tombol Simpan ditekan.
    def simpan(event=None):
        # Ambil sandi lama (dari parameter atau dari kolom).
        lama = sandi_lama if sandi_lama is not None else entry_lama.get()
        # Ambil sandi baru.
        baru = entry_baru.get()
        # Jika pengulangan tidak sama...
        if baru != entry_ulang.get():
            # ...tampilkan galat...
            label_galat.config(text="Kata sandi baru dan pengulangannya tidak sama.")
            # ...dan berhenti.
            return
        # Minta ManajemenAkun mengganti sandi.
        ok, pesan = akun.ganti_sandi(username, lama, baru)
        # Jika gagal...
        if not ok:
            # ...tampilkan pesan...
            label_galat.config(text=pesan)
            # ...dan berhenti.
            return
        # Tandai berhasil.
        hasil["berhasil"] = True
        # Tutup dialog.
        dialog.destroy()

    # Frame untuk deretan tombol.
    baris = tk.Frame(isi, bg=WARNA["latar"])
    # Tampilkan frame.
    baris.pack(fill="x", pady=(12, 0))
    # Tombol Batal menutup dialog.
    buat_tombol_modern(baris, "Batal", dialog.destroy, "biasa").pack(side="right")
    # Tombol Simpan menjalankan fungsi simpan.
    buat_tombol_modern(baris, "Simpan", simpan, "primary").pack(side="right", padx=8)

    # Letakkan di tengah jendela induk
    # Hitung ukuran dialog.
    dialog.update_idletasks()
    # Hitung posisi x agar dialog di tengah jendela induk.
    x = induk.winfo_rootx() + max(0, (induk.winfo_width() - dialog.winfo_reqwidth()) // 2)
    # Hitung posisi y.
    y = induk.winfo_rooty() + max(0, (induk.winfo_height() - dialog.winfo_reqheight()) // 2)
    # Pindahkan dialog ke posisi itu.
    dialog.geometry(f"+{x}+{y}")

    # Enter = Simpan.
    dialog.bind("<Return>", simpan)
    # Escape = tutup dialog.
    dialog.bind("<Escape>", lambda event: dialog.destroy())
    # try: grab_set bisa gagal di beberapa sistem.
    try:
        # Kunci jendela induk selama dialog terbuka.
        dialog.grab_set()
    # Jika terjadi TclError...
    except tk.TclError:
        # ...abaikan.
        pass
    # Fokus ke kolom pertama.
    daftar_kolom[0].focus_set()
    # Tahan program sampai dialog ditutup.
    dialog.wait_window()
    # Kembalikan apakah sandi berhasil diganti.
    return hasil["berhasil"]


# ======================================================================
# JENDELA LOGIN
# ======================================================================
# JendelaLogin mewarisi tk.Tk (jendela utama pertama).
class JendelaLogin(tk.Tk):
    """
    Jendela pertama yang muncul. Setelah berhasil masuk, self.hasil berisi
    dict pengguna (username, nama, peran). Kalau jendela ditutup tanpa masuk,
    self.hasil tetap None.
    """
    # Konstruktor; terima objek akun.
    def __init__(self, akun):
        # Jalankan konstruktor tk.Tk.
        super().__init__()
        # Simpan objek akun.
        self.akun = akun
        # Hasil login (None sampai berhasil).
        self.hasil = None
        # Hitungan salah sandi berturut-turut.
        self.gagal = 0             # jumlah salah kata sandi berturut-turut
        # Sisa detik penguncian.
        self.sisa_kunci = 0        # detik tersisa saat login dikunci

        # Judul jendela.
        self.title("SiLiterasi - Masuk")
        # Warna latar.
        self.configure(bg=WARNA["latar"])
        # Ukuran tetap.
        self.resizable(False, False)
        # Susun tampilan.
        self.bangun()
        # Enter memicu proses login.
        self.bind("<Return>", self.proses_login)

        # Letakkan di tengah layar
        # Hitung ukuran jendela.
        self.update_idletasks()
        # Posisi x: tengah layar.
        x = (self.winfo_screenwidth() - self.winfo_reqwidth()) // 2
        # Posisi y: sepertiga dari atas.
        y = (self.winfo_screenheight() - self.winfo_reqheight()) // 3
        # Pindahkan jendela.
        self.geometry(f"+{x}+{y}")
        # Fokus awal ke kolom username.
        self.entry_user.focus_set()

    # Membangun isi jendela login.
    def bangun(self):
        # Frame header.
        header = tk.Frame(self, bg=WARNA["header"])
        # Tampilkan header selebar jendela.
        header.pack(fill="x")
        # Judul aplikasi di header.
        tk.Label(header, text="SiLiterasi", font=FONT_JUDUL_APP,
                 bg=WARNA["header"], fg="white").pack(pady=(24, 0))
        # Subjudul di header.
        tk.Label(header, text="Masuk untuk mengelola perpustakaan", font=FONT,
                 bg=WARNA["header"], fg=WARNA["header_sub"]).pack(pady=(2, 24))

        # Frame isi.
        isi = tk.Frame(self, bg=WARNA["latar"])
        # Tampilkan dengan jarak tepi.
        isi.pack(fill="both", expand=True, padx=28, pady=22)

        # Kartu putih berbingkai.
        kartu = tk.Frame(isi, bg=WARNA["putih"], highlightthickness=1,
                         highlightbackground=WARNA["garis"])
        # Tampilkan kartu.
        kartu.pack(fill="x")
        # Frame dalam kartu.
        dalam = tk.Frame(kartu, bg=WARNA["putih"])
        # Tampilkan dengan jarak dalam.
        dalam.pack(fill="x", padx=22, pady=20)

        # Label 'NAMA PENGGUNA'.
        tk.Label(dalam, text="NAMA PENGGUNA", font=FONT_KECIL, anchor="w",
                 bg=WARNA["putih"], fg=WARNA["teks_redup"]).pack(fill="x")
        # Kolom username dengan placeholder.
        self.entry_user = EntryModern(dalam, "mis. admin")
        # Atur lebar kolom.
        self.entry_user.config(width=34)
        # Tampilkan kolom.
        self.entry_user.pack(fill="x", ipady=6, pady=(4, 14))

        # Label 'KATA SANDI'.
        tk.Label(dalam, text="KATA SANDI", font=FONT_KECIL, anchor="w",
                 bg=WARNA["putih"], fg=WARNA["teks_redup"]).pack(fill="x")
        # Kolom kata sandi.
        self.entry_sandi = EntryModern(dalam)
        # Sembunyikan karakter sandi.
        self.entry_sandi.config(show="\u2022")
        # Tampilkan kolom.
        self.entry_sandi.pack(fill="x", ipady=6, pady=(4, 6))

        # Variabel centang 'Tampilkan kata sandi'.
        self.tampil = tk.BooleanVar(value=False)
        # Buat kotak centangnya.
        tk.Checkbutton(
            dalam, text="Tampilkan kata sandi", variable=self.tampil,
            command=self.ubah_tampil, font=("Segoe UI", 9), bg=WARNA["putih"],
            fg=WARNA["teks_redup"], activebackground=WARNA["putih"],
            activeforeground=WARNA["teks"], selectcolor=WARNA["putih"], bd=0,
            highlightthickness=0, cursor="hand2").pack(anchor="w")

        # Label pesan galat (merah), berisi catatan file akun jika ada.
        self.label_galat = tk.Label(
            dalam, text=self.akun.catatan, font=("Segoe UI", 9), anchor="w",
            justify="left", wraplength=330, bg=WARNA["putih"],
            fg=VARIAN["danger"][0])
        # Tampilkan label galat.
        self.label_galat.pack(fill="x", pady=(8, 8))

        # Tombol Masuk.
        self.tombol_masuk = buat_tombol_modern(dalam, "Masuk", self.proses_login,
                                               "primary")
        # Tampilkan tombol.
        self.tombol_masuk.pack(fill="x", ipady=3)

        # Jika admin masih memakai sandi awal...
        if self.akun.masih_akun_awal():
            # ...tampilkan petunjuk akun awal.
            tk.Label(isi, text=f'Akun awal: admin / {SANDI_AWAL}\n'
                               'Kata sandi wajib diganti setelah masuk.',
                     font=("Segoe UI", 9), justify="center",
                     bg=WARNA["latar"], fg=WARNA["teks_redup"]).pack(pady=(14, 0))

    # Menampilkan/menyembunyikan sandi.
    def ubah_tampil(self):
        # Atur karakter sandi sesuai kotak centang.
        self.entry_sandi.config(show="" if self.tampil.get() else "\u2022")

    # Menampilkan pesan galat.
    def tampilkan_galat(self, teks):
        # Ubah teks label galat.
        self.label_galat.config(text=teks)

    # Memproses login; dipanggil tombol Masuk atau Enter.
    def proses_login(self, event=None):
        # Jika sedang dikunci...
        if self.sisa_kunci > 0:
            # ...abaikan.
            return
        # Ambil username.
        username = self.entry_user.get().strip()
        # Ambil kata sandi.
        sandi = self.entry_sandi.get()
        # Jika salah satunya kosong...
        if username == "" or sandi == "":
            # ...beri pesan...
            self.tampilkan_galat("Isi nama pengguna dan kata sandi.")
            # ...dan berhenti.
            return

        # Verifikasi ke ManajemenAkun.
        pengguna = self.akun.verifikasi(username, sandi)
        # Jika salah...
        if pengguna is None:
            # ...tambah hitungan gagal...
            self.gagal += 1
            # ...kosongkan kolom sandi...
            self.entry_sandi.kosongkan()
            # ...kembalikan fokus ke kolom sandi.
            self.entry_sandi.focus_set()
            # Jika sudah mencapai batas percobaan...
            if self.gagal >= MAKS_PERCOBAAN:
                # ...kunci login.
                self.mulai_kunci()
            # Jika belum...
            else:
                # ...hitung sisa percobaan...
                sisa = MAKS_PERCOBAAN - self.gagal
                # ...tampilkan pesan dengan sisa percobaan.
                self.tampilkan_galat(
                    f"Nama pengguna atau kata sandi salah. Sisa percobaan: {sisa}")
            # Berhenti.
            return

        # Jika akun wajib ganti sandi...
        if pengguna["wajib_ganti"]:
            # ...buka dialog ganti sandi.
            berhasil = dialog_ganti_sandi(
                self, self.akun, pengguna["username"],
                sandi_lama=sandi, wajib=True)
            # Jika tidak jadi diganti...
            if not berhasil:
                # ...tampilkan pesan...
                self.tampilkan_galat("Kata sandi harus diganti untuk melanjutkan.")
                # ...kosongkan sandi...
                self.entry_sandi.kosongkan()
                # ...dan berhenti.
                return
            # Ambil data akun terbaru.
            pengguna = self.akun.ambil(pengguna["username"])

        # Simpan hasil login berhasil.
        self.hasil = pengguna
        # Tutup jendela login.
        self.destroy()

    # ---------- kunci sementara setelah terlalu sering salah ----------
    # Memulai penguncian login.
    def mulai_kunci(self):
        # Atur sisa detik kunci.
        self.sisa_kunci = DETIK_KUNCI
        # Nonaktifkan tombol Masuk.
        self.tombol_masuk.config(state="disabled")
        # Mulai hitung mundur.
        self.hitung_mundur()

    # Hitung mundur tiap detik.
    def hitung_mundur(self):
        # Jika waktu kunci habis...
        if self.sisa_kunci <= 0:
            # ...reset hitungan gagal...
            self.gagal = 0
            # ...aktifkan tombol Masuk...
            self.tombol_masuk.config(state="normal")
            # ...hapus pesan...
            self.tampilkan_galat("")
            # ...dan berhenti.
            return
        # Tampilkan sisa detik.
        self.tampilkan_galat(
            f"Terlalu banyak percobaan. Coba lagi dalam {self.sisa_kunci} detik.")
        # Kurangi sisa detik.
        self.sisa_kunci -= 1
        # Jadwalkan pemanggilan lagi 1000 ms (1 detik) kemudian.
        self.after(1000, self.hitung_mundur)


# Fungsi: menampilkan jendela login.
def tampilkan_login(akun):
    """Tampilkan jendela login. Kembalikan dict pengguna, atau None jika ditutup."""
    # Buat jendela login.
    jendela = JendelaLogin(akun)
    # Jalankan loop event sampai jendela ditutup.
    jendela.mainloop()
    # Kembalikan hasil login (None jika ditutup).
    return jendela.hasil


# ======================================================================
# CLASS APLIKASI UTAMA
# ======================================================================
# Class AplikasiGUI: jendela utama (header, kartu ringkasan, form, tabel, menu, dialog).
class AplikasiGUI:
    # Konstruktor: root = jendela Tk, pengguna = akun login, akun = objek ManajemenAkun.
    def __init__(self, root, pengguna, akun):
        # Simpan jendela utama.
        self.root = root
        # Simpan data pengguna yang sedang login.
        self.pengguna = pengguna       # DICT: username, nama, peran
        # Simpan objek manajemen akun.
        self.akun = akun               # objek ManajemenAkun
        # Penanda: True bila jendela ditutup lewat Logout (bukan keluar program).
        self.minta_logout = False      # True kalau jendela ditutup lewat Logout
        # Judul jendela memuat nama pengguna.
        self.root.title(f"SiLiterasi - {pengguna['nama']}")
        # Ukuran awal jendela.
        self.root.geometry("1200x780")
        # Ukuran minimal jendela.
        self.root.minsize(1000, 600)
        # Warna latar jendela.
        self.root.configure(bg=WARNA["latar"])

        # Buat objek logika Perpustakaan (dari perpustakaan.py).
        self.perpus = Perpustakaan()   # objek logika
        # Atur gaya tampilan ttk.
        self.siapkan_gaya()
        # Muat data (atau data contoh).
        self.siapkan_data()

        # Dictionary: nama field -> widget input form.
        self.entries = {}              # DICT: nama field -> widget input
        # Dictionary: nama kartu -> label angka.
        self.kartu = {}                # DICT: nama kartu -> label angka

        # Buat menu bar.
        self.buat_menu()
        # Susun seluruh tampilan.
        self.buat_tampilan()
        # Isi tabel dan kartu ringkasan.
        self.muat_tabel()

    # ==================================================================
    # PERSIAPAN
    # ==================================================================
    # Mengatur gaya ttk: tabel, scrollbar, combobox.
    def siapkan_gaya(self):
        """Atur tampilan Treeview, Combobox, dan Scrollbar lewat ttk.Style."""
        # Objek pengatur gaya.
        gaya = ttk.Style()
        # Pakai tema 'clam' karena warnanya bisa diubah.
        gaya.theme_use("clam")      # tema dasar yang warnanya bisa diubah

        # Tabel
        # Buat tata letak tabel tanpa border bawaan.
        gaya.layout("Modern.Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
        # Atur warna dan tinggi baris tabel.
        gaya.configure("Modern.Treeview", background=WARNA["putih"],
                       fieldbackground=WARNA["putih"], foreground=WARNA["teks"],
                       rowheight=38, borderwidth=0, font=FONT)
        # Warna baris saat dipilih (pemetaan keadaan -> warna).
        gaya.map("Modern.Treeview",
                 background=[("selected", WARNA["pilih"])],
                 foreground=[("selected", WARNA["teks"])])
        # Atur gaya judul kolom tabel.
        gaya.configure("Modern.Treeview.Heading",
                       background=WARNA["heading_tabel"], foreground="#6D4C41",
                       font=FONT_TEBAL, relief="flat", borderwidth=0,
                       padding=(8, 9))
        # Warna judul kolom saat disorot mouse.
        gaya.map("Modern.Treeview.Heading",
                 background=[("active", "#E8D5C4")])

        # Scrollbar
        # Atur gaya scrollbar.
        gaya.configure("Modern.Vertical.TScrollbar", background="#D7BFA8",
                       troughcolor=WARNA["putih"], bordercolor=WARNA["putih"],
                       arrowcolor=WARNA["teks_redup"], relief="flat")
        # Warna scrollbar saat disorot.
        gaya.map("Modern.Vertical.TScrollbar",
                 background=[("active", "#B8977C")])

        # Combobox (kolom pilihan kategori)
        # Atur gaya Combobox (kolom pilihan kategori).
        gaya.configure("Modern.TCombobox", fieldbackground=WARNA["putih"],
                       background=WARNA["putih"], foreground=WARNA["teks"],
                       bordercolor=WARNA["border_input"],
                       lightcolor=WARNA["putih"], darkcolor=WARNA["putih"],
                       arrowcolor=WARNA["teks_redup"], padding=(8, 7))
        # Warna Combobox saat readonly.
        gaya.map("Modern.TCombobox",
                 fieldbackground=[("readonly", WARNA["putih"])],
                 background=[("readonly", WARNA["putih"])],
                 foreground=[("readonly", WARNA["teks"])],
                 selectbackground=[("readonly", WARNA["putih"])],
                 selectforeground=[("readonly", WARNA["teks"])])
        # Daftar pilihan yang terbuka dari Combobox
        # Font daftar turun Combobox.
        self.root.option_add("*TCombobox*Listbox.font", FONT)
        # Warna latar pilihan di daftar turun.
        self.root.option_add("*TCombobox*Listbox.selectBackground", WARNA["pilih"])
        # Warna tulisan pilihan di daftar turun.
        self.root.option_add("*TCombobox*Listbox.selectForeground", WARNA["teks"])

    # Memuat data saat program dimulai.
    def siapkan_data(self):
        """Muat data dari file JSON. Kalau belum ada, pakai data contoh."""
        # Jika file data belum ada (pertama kali dijalankan)...
        if not os.path.exists(FILE_DATA):
            # ...isi buku contoh...
            self.perpus.isi_data_contoh()
            # ...isi pinjaman contoh...
            self.perpus.isi_pinjaman_contoh()
            # ...simpan ke file...
            self.simpan_otomatis()
            # ...dan selesai.
            return

        # Coba muat dari file JSON.
        ok, pesan = self.perpus.muat_dari_file()
        # Jika berhasil...
        if ok:
            # ...selesai.
            return

        # File ada tapi rusak: amankan dulu agar tidak tertimpa, lalu mulai baru
        # Gagal memuat: coba amankan file yang rusak.
        try:
            # Ganti nama file rusak menjadi .rusak.
            os.replace(FILE_DATA, FILE_DATA + ".rusak")
            # Catatan sukses mengamankan.
            catatan = "File lama diamankan sebagai data_perpustakaan.json.rusak."
        # Jika pengamanan gagal...
        except OSError:
            # ...catatan gagal.
            catatan = "File lama tidak bisa diamankan."
        # Tampilkan peringatan ke pengguna.
        messagebox.showwarning(
            "Data tidak bisa dimuat",
            f"{pesan}\n\n{catatan}\nProgram memulai dengan data contoh.")
        # Mulai dengan buku contoh...
        self.perpus.isi_data_contoh()
        # ...dan pinjaman contoh...
        self.perpus.isi_pinjaman_contoh()
        # ...lalu simpan.
        self.simpan_otomatis()

    # Menyimpan otomatis setiap ada perubahan.
    def simpan_otomatis(self):
        """Dipanggil setiap selesai mengubah data."""
        # Simpan ke JSON lewat logika Perpustakaan.
        ok, pesan = self.perpus.simpan_ke_file()
        # Jika gagal...
        if not ok:
            # ...tampilkan peringatan.
            messagebox.showwarning("Gagal menyimpan", pesan)

    # ==================================================================
    # BAGIAN TAMPILAN
    # ==================================================================
    # Membuat menu bar.
    def buat_menu(self):
        """Menu File: ekspor CSV dan keluar."""
        # Menu bar utama.
        bar_menu = tk.Menu(self.root)
        # Menu 'File' (tearoff=0 menghilangkan garis putus-putus).
        menu_file = tk.Menu(bar_menu, tearoff=0)

        # LIST of TUPLE: (teks menu, fungsi yang dipanggil)
        # List of tuple: (teks menu, fungsi).
        daftar_menu = [
            # Menu ekspor daftar buku.
            ("Ekspor Daftar Buku (CSV)...", self.aksi_ekspor_buku),
            # Menu ekspor riwayat.
            ("Ekspor Riwayat (CSV)...", self.aksi_ekspor_riwayat),
        ]
        # Telusuri daftar menu.
        for teks, perintah in daftar_menu:
            # Tambahkan tiap item ke menu File.
            menu_file.add_command(label=teks, command=perintah)
        # Garis pemisah.
        menu_file.add_separator()
        # Item 'Keluar' menutup jendela.
        menu_file.add_command(label="Keluar", command=self.root.destroy)

        # Pasang menu File ke menu bar.
        bar_menu.add_cascade(label="File", menu=menu_file)

        # Menu 'Akun'.
        menu_akun = tk.Menu(bar_menu, tearoff=0)
        # Item ganti kata sandi.
        menu_akun.add_command(label="Ganti Kata Sandi...",
                              command=self.aksi_ganti_sandi)
        # Hanya admin yang melihat menu kelola pengguna.
        if self.pengguna["peran"] == "admin":
            # Tambahkan item kelola pengguna.
            menu_akun.add_command(label="Kelola Pengguna...",
                                  command=self.aksi_kelola_pengguna)
        # Garis pemisah.
        menu_akun.add_separator()
        # Item logout.
        menu_akun.add_command(label="Logout", command=self.aksi_logout)
        # Pasang menu Akun ke menu bar.
        bar_menu.add_cascade(label="Akun", menu=menu_akun)
        # Pasang menu bar ke jendela.
        self.root.config(menu=bar_menu)

    # Merakit seluruh tampilan utama.
    def buat_tampilan(self):
        """Rakit: header -> (kartu ringkasan, panel kiri + panel kanan) -> status."""
        # Header di atas.
        self.buat_header().pack(fill="x")

        # Status bar dipasang SEBELUM isi, supaya selalu terlihat di bawah
        # Bar status di bawah.
        status = tk.Frame(self.root, bg=WARNA["putih"],
                          highlightbackground=WARNA["garis"], highlightthickness=1)
        # Tampilkan bar status di dasar jendela.
        status.pack(side="bottom", fill="x")
        # Label status (jumlah judul yang tampil).
        self.label_status = tk.Label(status, text="", font=FONT, anchor="e",
                                     bg=WARNA["putih"], fg=WARNA["teks_redup"])
        # Tampilkan label di kanan.
        self.label_status.pack(side="right", padx=12, pady=4)

        # Frame isi utama.
        isi = tk.Frame(self.root, bg=WARNA["latar"])
        # Tampilkan dengan jarak tepi.
        isi.pack(fill="both", expand=True, padx=20, pady=16)

        # Kartu ringkasan di atas.
        self.buat_kartu_ringkasan(isi).pack(fill="x")

        # Frame bawah untuk panel kiri dan kanan.
        bawah = tk.Frame(isi, bg=WARNA["latar"])
        # Tampilkan frame bawah.
        bawah.pack(fill="both", expand=True, pady=(14, 0))
        # Panel form di kiri.
        self.buat_panel_kiri(bawah).pack(side="left", fill="y")
        # Panel tabel di kanan (melebar).
        self.buat_panel_kanan(bawah).pack(side="left", fill="both", expand=True,
                                          padx=(14, 0))

    # ---------- Komponen kecil (dipakai berulang) ----------
    # Pembungkus pembuat tombol.
    def buat_tombol(self, induk, teks, perintah, varian="biasa"):
        """Buat satu tombol. varian menentukan warna (lihat dict VARIAN)."""
        # Panggil fungsi buat_tombol_modern.
        return buat_tombol_modern(induk, teks, perintah, varian)

    # Menyusun beberapa tombol sejajar sama lebar.
    def buat_baris_tombol(self, induk, daftar_tombol):
        """Susun beberapa tombol sejajar sama lebar. Tiap item: (teks, fungsi, varian)."""
        # Frame untuk deretan tombol.
        baris = tk.Frame(induk, bg=WARNA["putih"])
        # Telusuri daftar tombol beserta nomor kolom.
        for kolom, (teks, perintah, varian) in enumerate(daftar_tombol):
            # Buat tombol.
            tombol = self.buat_tombol(baris, teks, perintah, varian)
            # Letakkan di grid satu baris.
            tombol.grid(row=0, column=kolom, sticky="ew",
                        padx=(0 if kolom == 0 else 8, 0))
            # Semua kolom sama lebar.
            baris.columnconfigure(kolom, weight=1, uniform="tombol")
        # Kembalikan frame tombol.
        return baris

    # Membuat label kecil di atas kolom input.
    def buat_label_kecil(self, induk, teks):
        # Kembalikan label.
        return tk.Label(induk, text=teks, font=FONT_KECIL, anchor="w",
                        bg=WARNA["putih"], fg=WARNA["teks_redup"])

    # ---------- Header ----------
    # Membuat header jendela utama.
    def buat_header(self):
        # Frame header.
        header = tk.Frame(self.root, bg=WARNA["header"])

        # Frame teks judul.
        teks = tk.Frame(header, bg=WARNA["header"])
        # Letakkan di kiri.
        teks.pack(side="left", padx=24, pady=12)
        # Judul aplikasi.
        tk.Label(teks, text="SiLiterasi", font=FONT_JUDUL_APP,
                 bg=WARNA["header"], fg="white", anchor="w").pack(fill="x")
        # Subjudul.
        tk.Label(teks, text="Kelola koleksi buku dan peminjaman", font=FONT,
                 bg=WARNA["header"], fg=WARNA["header_sub"],
                 anchor="w").pack(fill="x")

        # LIST of TUPLE: (teks tombol, fungsi, varian warna)
        # (tombol yang dipasang pertama berada paling kanan)
        # List tombol header: (teks, fungsi, varian).
        daftar_tombol = [
            # Tombol Logout.
            ("Logout", self.aksi_logout, "header"),
            # Tombol Statistik.
            ("Statistik", self.tampil_statistik, "header"),
            # Tombol Sedang Dipinjam.
            ("Sedang Dipinjam", self.tampil_peminjaman_aktif, "header"),
            # Tombol Riwayat.
            ("Riwayat", self.tampil_riwayat, "header"),
        ]
        # Telusuri daftar tombol.
        for teks_tombol, perintah, varian in daftar_tombol:
            # Buat tombol dan letakkan di kanan header.
            self.buat_tombol(header, teks_tombol, perintah, varian).pack(
                side="right", padx=(0, 8) if teks_tombol != "Logout" else (0, 24))

        # Peran dengan huruf awal besar.
        peran = self.pengguna["peran"].capitalize()
        # Label nama pengguna dan peran.
        tk.Label(header, text=f"{self.pengguna['nama']}  \u00b7  {peran}",
                 font=FONT, bg=WARNA["header"], fg=WARNA["header_sub"]).pack(
            side="right", padx=(0, 16))
        # Kembalikan header.
        return header

    # ---------- Kartu ringkasan ----------
    # Membuat empat kartu angka ringkasan.
    def buat_kartu_ringkasan(self, induk):
        """Empat kartu angka di atas tabel. Angkanya diisi di muat_tabel()."""
        # Frame penampung kartu.
        baris = tk.Frame(induk, bg=WARNA["latar"])

        # LIST of TUPLE: (kunci, keterangan, warna aksen di sisi kiri)
        # List kartu: (kunci, keterangan, warna aksen).
        daftar_kartu = [
            # Kartu total judul.
            ("judul", "Total judul", "#8B5A3C"),
            # Kartu total stok.
            ("stok", "Total stok", "#6B8E5A"),
            # Kartu sedang dipinjam.
            ("dipinjam", "Sedang dipinjam", "#D98BA0"),
            # Kartu terlambat.
            ("terlambat", "Terlambat", "#B3443F"),
        ]
        # Telusuri daftar kartu.
        for kolom, (kunci, keterangan, aksen) in enumerate(daftar_kartu):
            # Buat kartu.
            kartu = tk.Frame(baris, bg=WARNA["putih"],
                             highlightbackground=WARNA["garis"],
                             highlightthickness=1)
            # Letakkan kartu di grid.
            kartu.grid(row=0, column=kolom, sticky="nsew",
                       padx=(0 if kolom == 0 else 14, 0))
            # Semua kartu sama lebar.
            baris.columnconfigure(kolom, weight=1, uniform="kartu")

            # Garis warna aksen di sisi kiri kartu.
            tk.Frame(kartu, bg=aksen, width=5).pack(side="left", fill="y")
            # Frame isi kartu.
            dalam = tk.Frame(kartu, bg=WARNA["putih"])
            # Tampilkan isi kartu.
            dalam.pack(side="left", fill="both", expand=True, padx=14, pady=8)

            # Label angka besar (awal '0').
            angka = tk.Label(dalam, text="0", font=FONT_ANGKA, anchor="w",
                             bg=WARNA["putih"], fg=WARNA["teks"])
            # Tampilkan label angka.
            angka.pack(fill="x")
            # Label keterangan kartu.
            tk.Label(dalam, text=keterangan, font=("Segoe UI", 9), anchor="w",
                     bg=WARNA["putih"], fg=WARNA["teks_redup"]).pack(fill="x")

            # Simpan label angka agar bisa diperbarui di muat_tabel.
            self.kartu[kunci] = angka
        # Kembalikan frame kartu.
        return baris

    # ---------- Panel kiri: form ----------
    # Membuat panel form di kiri.
    def buat_panel_kiri(self, induk):
        """Panel form. Dibungkus PanelGulir: kalau jendela terlalu pendek,
        panel bisa digulir sehingga isinya tidak pernah terpotong."""
        # Panel yang bisa digulir, lebar 380.
        gulir = PanelGulir(induk, 380)

        # Panel putih berbingkai.
        panel = tk.Frame(gulir.isi, bg=WARNA["putih"],
                         highlightbackground=WARNA["garis"], highlightthickness=1)
        # Tampilkan panel.
        panel.pack(fill="x", padx=(0, 2), pady=(0, 2))
        # Frame dalam panel.
        dalam = tk.Frame(panel, bg=WARNA["putih"])
        # Tampilkan dengan jarak dalam.
        dalam.pack(fill="x", padx=18, pady=16)

        # Judul bagian 'Data Buku'.
        tk.Label(dalam, text="Data Buku", font=FONT_JUDUL_BAGIAN, anchor="w",
                 bg=WARNA["putih"], fg=WARNA["teks"]).pack(fill="x")
        # Tambahkan form input buku.
        self.buat_form(dalam).pack(fill="x", pady=(4, 0))

        # Baris tombol CRUD: Tambah, Ubah, Hapus.
        self.buat_baris_tombol(dalam, [
            # Tombol Tambah -> aksi_tambah.
            ("Tambah", self.aksi_tambah, "success"),
            # Tombol Ubah -> aksi_ubah.
            ("Ubah", self.aksi_ubah, "warning"),
            # Tombol Hapus -> aksi_hapus.
            ("Hapus", self.aksi_hapus, "danger"),
        ]).pack(fill="x", pady=(12, 8))
        # Baris tombol: Bersihkan Form.
        self.buat_baris_tombol(dalam, [
            ("Bersihkan Form", self.bersihkan_form, "biasa"),
        ]).pack(fill="x")

        # Garis pemisah tipis.
        tk.Frame(dalam, bg=WARNA["garis"], height=1).pack(fill="x", pady=14)

        # Judul bagian 'Peminjaman'.
        tk.Label(dalam, text="Peminjaman", font=FONT_JUDUL_BAGIAN, anchor="w",
                 bg=WARNA["putih"], fg=WARNA["teks"]).pack(fill="x")
        # Label 'NAMA PEMINJAM'.
        self.buat_label_kecil(dalam, "NAMA PEMINJAM").pack(fill="x", pady=(8, 2))
        # Kolom nama peminjam.
        self.entry_peminjam = EntryModern(dalam, "nama orang yang meminjam")
        # Tampilkan kolom.
        self.entry_peminjam.pack(fill="x", ipady=6)
        # Autocomplete: Listbox saran memakai panel gulir sebagai induknya
        # Pasang autocomplete pada kolom nama peminjam.
        self.pelengkap = PelengkapNama(self.entry_peminjam, gulir.isi,
                                       self.saran_nama)

        # Tombol Pinjam dan Kembalikan.
        self.buat_baris_tombol(dalam, [
            # Tombol Pinjam -> aksi_pinjam.
            ("Pinjam", self.aksi_pinjam, "primary"),
            # Tombol Kembalikan -> aksi_kembalikan.
            ("Kembalikan", self.aksi_kembalikan, "teal"),
        ]).pack(fill="x", pady=(10, 0))
        # Kembalikan panel gulir.
        return gulir

    # Membuat form input buku (grid).
    def buat_form(self, induk):
        """Form input: label kecil di atas, kolom input di bawahnya."""
        # Frame grid.
        grid = tk.Frame(induk, bg=WARNA["putih"])
        # Kolom 0 selebar kolom 1.
        grid.columnconfigure(0, weight=1, uniform="form")
        # Kolom 1 sama lebar.
        grid.columnconfigure(1, weight=1, uniform="form")

        # LIST of TUPLE: (teks label, nama field, baris, kolom, lebar kolom, placeholder)
        # Dibuat 4 baris supaya form tidak terlalu tinggi.
        # Daftar field: (label, nama, baris, kolom, lebar kolom, placeholder).
        daftar_field = [
            # Field ID.
            ("ID", "id", 0, 0, 1, "contoh: B001"),
            # Field tahun.
            ("Tahun", "tahun", 0, 1, 1, "contoh: 2020"),
            # Field judul (2 kolom).
            ("Judul", "judul", 1, 0, 2, "judul buku"),
            # Field penulis (2 kolom).
            ("Penulis", "penulis", 2, 0, 2, "nama penulis"),
            # Field kategori (Combobox).
            ("Kategori", "kategori", 3, 0, 1, ""),
            # Field stok.
            ("Stok", "stok", 3, 1, 1, "jumlah"),
        ]

        # LOOP: satu putaran = satu pasang label + input.
        # Tiap pasang memakai 2 baris grid: label di baris*2, input di baris*2+1
        # Telusuri daftar field.
        for teks, nama, baris, kolom, lebar, petunjuk in daftar_field:
            # Kategori memakai Combobox...
            if nama == "kategori":
                # ...berisi tuple KATEGORI, readonly (hanya pilih)...
                widget = ttk.Combobox(grid, values=KATEGORI, state="readonly",
                                      style="Modern.TCombobox", font=FONT)
                # ...pilih kategori pertama sebagai bawaan.
                widget.current(0)
            # Field lain...
            else:
                # ...memakai EntryModern.
                widget = EntryModern(grid, petunjuk)

            # Kolom kiri (yang selebar 1) diberi jarak 10 px ke kolom kanan
            # Beri jarak kanan pada kolom kiri yang selebar 1.
            jarak = (0, 10) if (kolom == 0 and lebar == 1) else (0, 0)
            # Letakkan label di atas kolom.
            self.buat_label_kecil(grid, teks.upper()).grid(
                row=baris * 2, column=kolom, columnspan=lebar, sticky="ew",
                pady=(8, 2), padx=jarak)
            # Letakkan widget input di bawah labelnya.
            widget.grid(row=baris * 2 + 1, column=kolom, columnspan=lebar,
                        sticky="ew", padx=jarak, ipady=6)
            # Simpan widget di dictionary entries.
            self.entries[nama] = widget
        # Kembalikan grid.
        return grid

    # Sumber saran nama untuk autocomplete.
    def saran_nama(self):
        """Semua nama yang pernah tercatat di riwayat (untuk autocomplete)."""
        # Set: tiap nama hanya sekali.
        nama_unik = set()                      # SET: tiap nama hanya sekali
        # Telusuri riwayat.
        for aksi, id_buku, nama, waktu in self.perpus.riwayat:
            # Tambahkan nama ke set.
            nama_unik.add(nama)
        # Kembalikan nama terurut abjad.
        return sorted(nama_unik)

    # ---------- Panel kanan: pencarian + tabel ----------
    # Membuat panel kanan (pencarian + tabel).
    def buat_panel_kanan(self, induk):
        # Panel putih berbingkai.
        panel = tk.Frame(induk, bg=WARNA["putih"],
                         highlightbackground=WARNA["garis"], highlightthickness=1)
        # Frame dalam panel.
        dalam = tk.Frame(panel, bg=WARNA["putih"])
        # Tampilkan dengan jarak dalam.
        dalam.pack(fill="both", expand=True, padx=14, pady=14)

        # Baris pencarian
        # Frame baris pencarian.
        baris = tk.Frame(dalam, bg=WARNA["putih"])
        # Tampilkan baris pencarian.
        baris.pack(fill="x", pady=(0, 10))
        # Kolom pencarian.
        self.entry_cari = EntryModern(
            baris, "Cari judul atau penulis, lalu tekan Enter")
        # Tampilkan kolom pencarian melebar.
        self.entry_cari.pack(side="left", fill="x", expand=True, ipady=6)
        # Enter di kolom pencarian memicu pencarian.
        self.entry_cari.bind("<Return>", lambda event: self.aksi_cari())   # tombol Enter
        # Tombol Cari.
        self.buat_tombol(baris, "Cari", self.aksi_cari, "primary").pack(
            side="left", padx=(8, 0))
        # Tombol Tampilkan Semua.
        self.buat_tombol(baris, "Tampilkan Semua", self.aksi_tampil_semua,
                         "biasa").pack(side="left", padx=(8, 0))

        # Tabel daftar buku (klik judul kolom untuk mengurutkan)
        # Buat tabel utama dengan 7 kolom.
        self.tabel = TabelModern(
            dalam,
            ("ID", "Judul", "Penulis", "Tahun", "Kategori", "Stok", "Status"),
            (80, 300, 200, 80, 110, 70, 110), kolom_melebar=1)
        # Tampilkan tabel.
        self.tabel.pack(fill="both", expand=True)
        # Jika baris dipilih, panggil pilih_baris (mengisi form).
        self.tabel.saat_pilih = self.pilih_baris    # baris dipilih -> isi form
        # Kembalikan panel.
        return panel

    # ==================================================================
    # FUNGSI BANTU
    # ==================================================================
    # Membaca isi form.
    def ambil_form(self):
        """Baca semua isi form, kembalikan sebagai dict {nama_field: teks}."""
        # Dictionary hasil.
        data = {}
        # Telusuri semua widget form.
        for nama, widget in self.entries.items():
            # Ambil teks widget.
            data[nama] = widget.get()
        # Kembalikan dictionary.
        return data

    # Mengosongkan form.
    def bersihkan_form(self):
        """Kosongkan form dan lepaskan pilihan baris di tabel."""
        # Buka kunci kolom ID.
        self.entries["id"].kunci(False)         # ID bisa diketik lagi
        # Telusuri semua field.
        for nama, widget in self.entries.items():
            # Jika field kategori...
            if nama == "kategori":
                # ...kembali ke pilihan pertama.
                widget.current(0)
            # Field lain...
            else:
                # ...kosongkan.
                widget.kosongkan()
        # Kosongkan nama peminjam.
        self.entry_peminjam.kosongkan()
        # Lepas pilihan baris di tabel.
        self.tabel.lepas_pilihan()

    # Menampilkan pesan hasil operasi.
    def tampilkan_hasil(self, ok, pesan):
        """Tampilkan pesan dari Perpustakaan lewat kotak dialog.
        Mengembalikan ok supaya bisa dipakai di if."""
        # Jika berhasil...
        if ok:
            # ...kotak info 'Berhasil'.
            messagebox.showinfo("Berhasil", pesan, parent=self.root)
        # Jika gagal...
        else:
            # ...kotak peringatan 'Gagal'.
            messagebox.showwarning("Gagal", pesan, parent=self.root)
        # Kembalikan ok agar bisa dipakai dalam if.
        return ok

    # Menentukan status stok buku.
    def status_buku(self, buku):
        """Status stok: Habis / Terbatas (sisa 1) / Tersedia."""
        # Stok 0...
        if buku.stok == 0:
            # ...Habis.
            return "Habis"
        # Stok 1...
        elif buku.stok == 1:
            # ...Terbatas.
            return "Terbatas"
        # Selain itu: Tersedia.
        return "Tersedia"

    # Mengisi ulang tabel dan kartu ringkasan.
    def muat_tabel(self, daftar=None):
        """Isi ulang tabel utama dan kartu ringkasan. daftar=None = semua buku."""
        # Jika daftar tidak diberikan...
        if daftar is None:
            # ...pakai semua buku.
            daftar = self.perpus.semua_buku()

        # List baris tabel.
        baris_data = []
        # Telusuri tiap buku.
        for buku in daftar:
            # info() = tuple 6 nilai; tambah status di ujungnya
            # Tuple info buku ditambah status stok sebagai kolom terakhir.
            baris_data.append(buku.info() + (self.status_buku(buku),))
        # Isi tabel; kolom 6 (status) menentukan warna baris.
        self.tabel.isi(baris_data, kolom_status=6)

        # Hitung pinjaman yang sedang berjalan dan yang sudah terlambat
        # Ambil semua pinjaman aktif.
        pinjaman = self.perpus.daftar_pinjaman_detail()
        # Penghitung pinjaman terlambat.
        terlambat = 0
        # Telusuri tiap pinjaman.
        for baris in pinjaman:
            # Jika hari terlambat > 0...
            if baris[5] > 0:        # indeks 5 = hari terlambat
                # ...tambah hitungan terlambat.
                terlambat += 1

        # Perbarui kartu total judul.
        self.kartu["judul"].config(text=str(len(self.perpus.daftar_buku)))
        # Perbarui kartu total stok.
        self.kartu["stok"].config(text=str(self.perpus.total_stok()))
        # Perbarui kartu sedang dipinjam.
        self.kartu["dipinjam"].config(text=str(len(pinjaman)))
        # Perbarui kartu terlambat.
        self.kartu["terlambat"].config(text=str(terlambat))

        # Perbarui teks bar status.
        self.label_status.config(
            text=f"Ditampilkan: {len(daftar)} dari "
                 f"{len(self.perpus.daftar_buku)} judul")

    # Memilih baris berdasarkan ID buku.
    def pilih_id(self, id_buku):
        """Pilih baris yang ID-nya cocok (dipakai setelah pinjam/kembali).
        Kembalikan True jika barisnya ketemu, False jika tidak tampil di tabel."""
        # Pilih baris di kolom ID (indeks 0).
        return self.tabel.pilih_berdasarkan(0, id_buku)

    # Dipanggil saat baris tabel dipilih.
    def pilih_baris(self):
        """Saat baris dipilih: isi form dengan data buku tersebut."""
        # Ambil data baris terpilih.
        baris = self.tabel.baris_terpilih()
        # Jika tidak ada...
        if baris is None:
            # ...keluar.
            return

        # Ambil objek buku dari logika.
        buku = self.perpus.ambil_buku(str(baris[0]))
        # Jika tidak ada...
        if buku is None:
            # ...keluar.
            return

        # Isi form dengan data buku.
        self.isi_form_dari_buku(buku)

    # Mengisi form dari satu buku.
    def isi_form_dari_buku(self, buku):
        """Isi semua kolom form dengan data satu buku."""
        # ID dikunci (read-only) supaya tidak berubah saat mengedit
        # Isi kolom ID.
        self.entries["id"].isi(buku.id_buku)
        # Kunci kolom ID (ID tidak boleh diubah).
        self.entries["id"].kunci(True)

        # Pasangan (nama field, nilai) untuk field lain.
        isian = [("judul", buku.judul), ("penulis", buku.penulis),
                 ("tahun", buku.tahun), ("stok", buku.stok)]
        # Telusuri tiap pasangan.
        for nama, nilai in isian:
            # Isi kolomnya.
            self.entries[nama].isi(nilai)

        # Atur pilihan kategori di Combobox.
        self.entries["kategori"].set(buku.kategori)

    # ---------- Jendela dialog ----------
    # Membuat jendela dialog kecil.
    def buat_dialog(self, judul, lebar, tinggi):
        """Buat jendela kecil (Toplevel) di dekat jendela utama."""
        # Buat jendela Toplevel.
        jendela = tk.Toplevel(self.root)
        # Judul dialog.
        jendela.title(judul)
        # Warna latar.
        jendela.configure(bg=WARNA["latar"])
        # Posisi x dekat jendela utama.
        x = self.root.winfo_rootx() + 60
        # Posisi y dekat jendela utama.
        y = self.root.winfo_rooty() + 80
        # Atur ukuran dan posisi.
        jendela.geometry(f"{lebar}x{tinggi}+{x}+{y}")
        # Dialog muncul di atas jendela utama.
        jendela.transient(self.root)
        # Kembalikan dialog.
        return jendela

    # Menahan program sampai dialog ditutup.
    def tunggu_dialog(self, jendela):
        """Tahan program sampai dialog ditutup (seperti dialog.exec() di Qt)."""
        # try: grab_set bisa gagal.
        try:
            # Kunci jendela utama selama dialog terbuka.
            jendela.grab_set()       # kunci jendela utama selama dialog terbuka
        # Jika TclError...
        except tk.TclError:
            # ...abaikan.
            pass
        # Tunggu sampai dialog ditutup.
        jendela.wait_window()

    # Dialog berisi tabel (Riwayat, Sedang Dipinjam, Statistik).
    def tampilkan_tabel_dialog(self, judul, kolom, daftar_baris, lebar_kolom,
                               kolom_status=None, saat_klik=None):
        """Jendela kecil berisi tabel (dipakai Riwayat, Sedang Dipinjam, Statistik).
        Kalau saat_klik diisi (sebuah fungsi), baris yang diklik dikirim ke fungsi
        itu sebagai list teks, lalu jendela ditutup."""
        # Jika tidak ada data...
        if len(daftar_baris) == 0:
            # ...beri pesan...
            messagebox.showinfo(judul, "Belum ada data.", parent=self.root)
            # ...dan berhenti.
            return

        # Lebar dialog = jumlah lebar kolom + ruang.
        lebar = sum(lebar_kolom) + 60
        # Buat dialog.
        dialog = self.buat_dialog(judul, lebar, 440)

        # Frame isi dialog.
        isi = tk.Frame(dialog, bg=WARNA["latar"])
        # Tampilkan dengan jarak tepi.
        isi.pack(fill="both", expand=True, padx=16, pady=16)

        # Judul dialog.
        tk.Label(isi, text=judul, font=FONT_JUDUL_BAGIAN, anchor="w",
                 bg=WARNA["latar"], fg=WARNA["teks"]).pack(fill="x")
        # Jika baris bisa diklik...
        if saat_klik is not None:
            # ...tampilkan petunjuk klik.
            tk.Label(isi, text="Klik sebuah baris untuk mengisi form di jendela utama.",
                     font=("Segoe UI", 9), anchor="w", bg=WARNA["latar"],
                     fg=WARNA["teks_redup"]).pack(fill="x")

        # Tombol Tutup dipasang DULU di bawah, supaya tidak terpotong kalau jendela pendek
        # Tombol Tutup di dasar dialog.
        self.buat_tombol(isi, "Tutup", dialog.destroy, "primary").pack(
            side="bottom", anchor="e")

        # Bingkai pembungkus tabel.
        bingkai = tk.Frame(isi, bg=WARNA["putih"],
                           highlightbackground=WARNA["garis"], highlightthickness=1)
        # Tampilkan bingkai.
        bingkai.pack(fill="both", expand=True, pady=(10, 10))
        # Buat tabel di dalam bingkai.
        tabel = TabelModern(bingkai, kolom, lebar_kolom,
                            kolom_melebar=len(kolom) - 1)
        # Tampilkan tabel.
        tabel.pack(fill="both", expand=True)
        # Isi tabel dengan data.
        tabel.isi(daftar_baris, kolom_status=kolom_status)

        # Jika ada fungsi klik...
        if saat_klik is not None:
            # ...fungsi dalam: dijalankan saat baris diklik.
            def baris_diklik(nilai):
                # Kirim isi baris ke fungsi klik.
                saat_klik(nilai)
                # Tutup dialog setelah baris diklik.
                dialog.destroy()

            # Pasang aksi klik ke tabel.
            tabel.pasang_klik(baris_diklik)

        # Tunggu sampai dialog ditutup.
        self.tunggu_dialog(dialog)

    # Dialog memilih satu nama dari daftar.
    def pilih_dari_daftar(self, judul, pesan, daftar):
        """Kotak kecil untuk memilih satu nama dari daftar (seperti QInputDialog).
        Kembalikan nama yang dipilih, atau None jika dibatalkan."""
        # Buat dialog kecil.
        dialog = self.buat_dialog(judul, 380, 190)
        # Frame isi.
        isi = tk.Frame(dialog, bg=WARNA["latar"])
        # Tampilkan dengan jarak tepi.
        isi.pack(fill="both", expand=True, padx=16, pady=16)

        # Label pesan.
        tk.Label(isi, text=pesan, font=FONT, anchor="w", justify="left",
                 bg=WARNA["latar"], fg=WARNA["teks"]).pack(fill="x")
        # Combobox berisi daftar nama.
        pilihan = ttk.Combobox(isi, values=daftar, state="readonly",
                               style="Modern.TCombobox", font=FONT)
        # Pilih item pertama sebagai bawaan.
        pilihan.current(0)
        # Tampilkan Combobox.
        pilihan.pack(fill="x", pady=12, ipady=2)

        # Dictionary hasil (None jika dibatalkan).
        hasil = {"nama": None}

        # Fungsi dalam: dipanggil saat tombol OK ditekan.
        def oke():
            # Simpan nama yang dipilih.
            hasil["nama"] = pilihan.get()
            # Tutup dialog.
            dialog.destroy()

        # Frame tombol.
        baris = tk.Frame(isi, bg=WARNA["latar"])
        # Tampilkan frame.
        baris.pack(fill="x")
        # Tombol Batal.
        self.buat_tombol(baris, "Batal", dialog.destroy, "biasa").pack(side="right")
        # Tombol OK.
        self.buat_tombol(baris, "OK", oke, "primary").pack(side="right", padx=8)

        # Tunggu dialog ditutup.
        self.tunggu_dialog(dialog)
        # Kembalikan nama terpilih atau None.
        return hasil["nama"]

    # ==================================================================
    # AKUN: logout, ganti kata sandi, kelola pengguna
    # ==================================================================
    # Aksi Logout.
    def aksi_logout(self):
        # Tanya konfirmasi; jika Ya...
        if messagebox.askyesno("Logout", "Keluar dari akun ini?",
                               parent=self.root):
            # ...tandai minta logout...
            self.minta_logout = True
            # ...dan tutup jendela (main() akan membuka login lagi).
            self.root.destroy()

    # Aksi ganti kata sandi sendiri.
    def aksi_ganti_sandi(self):
        # Buka dialog ganti sandi.
        berhasil = dialog_ganti_sandi(self.root, self.akun,
                                      self.pengguna["username"])
        # Jika berhasil...
        if berhasil:
            # ...beri pesan sukses.
            messagebox.showinfo("Berhasil", "Kata sandi sudah diganti.",
                                parent=self.root)

    # Jendela admin untuk kelola akun.
    def aksi_kelola_pengguna(self):
        """Jendela khusus admin: lihat, tambah, dan hapus akun."""
        # Buat dialog.
        dialog = self.buat_dialog("Kelola Pengguna", 640, 650)
        # Frame isi.
        isi = tk.Frame(dialog, bg=WARNA["latar"])
        # Tampilkan dengan jarak tepi.
        isi.pack(fill="both", expand=True, padx=16, pady=16)

        # Judul dialog.
        tk.Label(isi, text="Kelola Pengguna", font=FONT_JUDUL_BAGIAN, anchor="w",
                 bg=WARNA["latar"], fg=WARNA["teks"]).pack(fill="x")
        # Teks petunjuk awal.
        petunjuk = "Klik sebuah baris untuk memilih akun yang akan dihapus."
        # Label yang menunjukkan akun terpilih.
        label_pilih = tk.Label(isi, text=petunjuk, font=("Segoe UI", 9),
                               anchor="w", bg=WARNA["latar"],
                               fg=WARNA["teks_redup"])
        # Tampilkan label.
        label_pilih.pack(fill="x")

        # Tombol Tutup dipasang DULU di bawah, supaya tidak terpotong
        # Tombol Tutup.
        self.buat_tombol(isi, "Tutup", dialog.destroy, "biasa").pack(
            side="bottom", anchor="e")

        # Bingkai tabel akun.
        bingkai = tk.Frame(isi, bg=WARNA["putih"],
                           highlightbackground=WARNA["garis"], highlightthickness=1)
        # Tampilkan bingkai.
        bingkai.pack(fill="x", pady=(10, 12))
        # Tabel akun: Username, Nama, Peran.
        tabel = TabelModern(bingkai, ("Username", "Nama", "Peran"),
                            (160, 260, 100), kolom_melebar=1, tinggi=5)
        # Tampilkan tabel.
        tabel.pack(fill="x")
        # Dictionary: menyimpan username terpilih (None awalnya).
        terpilih = {"username": None}

        # Fungsi dalam: segarkan tabel akun.
        def segarkan():
            # Isi ulang tabel dari ManajemenAkun.
            tabel.isi(self.akun.daftar_baris())
            # Reset pilihan.
            terpilih["username"] = None
            # Kembalikan teks petunjuk.
            label_pilih.config(text=petunjuk)

        # Fungsi dalam: baris akun diklik.
        def saat_baris_diklik(nilai):
            # Simpan username dari kolom pertama.
            terpilih["username"] = nilai[0]
            # Tampilkan akun terpilih.
            label_pilih.config(text=f"Akun terpilih: {nilai[0]}")

        # Pasang aksi klik pada tabel.
        tabel.pasang_klik(saat_baris_diklik)
        # Isi tabel pertama kali.
        segarkan()

        # ---------- form tambah akun ----------
        # Frame form tambah akun.
        form = tk.Frame(isi, bg=WARNA["putih"],
                        highlightbackground=WARNA["garis"], highlightthickness=1)
        # Tampilkan form.
        form.pack(fill="x")
        # Frame dalam form.
        dalam = tk.Frame(form, bg=WARNA["putih"])
        # Tampilkan dengan jarak dalam.
        dalam.pack(fill="x", padx=14, pady=12)
        # Judul 'Tambah akun baru'.
        tk.Label(dalam, text="Tambah akun baru", font=FONT_TEBAL, anchor="w",
                 bg=WARNA["putih"], fg=WARNA["teks"]).pack(fill="x", pady=(0, 4))

        # Grid kolom input.
        grid = tk.Frame(dalam, bg=WARNA["putih"])
        # Tampilkan grid.
        grid.pack(fill="x")
        # Kolom 0 sama lebar.
        grid.columnconfigure(0, weight=1, uniform="f")
        # Kolom 1 sama lebar.
        grid.columnconfigure(1, weight=1, uniform="f")

        # Kolom username.
        entry_user = EntryModern(grid, "huruf kecil/angka, 3-20")
        # Kolom nama lengkap.
        entry_nama = EntryModern(grid, "nama yang ditampilkan")
        # Kolom kata sandi sementara.
        entry_sandi = EntryModern(grid)
        # Sembunyikan karakter sandi.
        entry_sandi.config(show="\u2022")
        # Combobox peran.
        pilih_peran = ttk.Combobox(grid, values=PERAN, state="readonly",
                                   style="Modern.TCombobox", font=FONT)
        # Pilih 'petugas' sebagai bawaan.
        pilih_peran.current(1)          # bawaan: petugas

        # LIST of TUPLE: (teks label, widget, baris, kolom)
        # Susunan field: (label, widget, baris, kolom).
        susunan = [
            # Username.
            ("USERNAME", entry_user, 0, 0),
            # Nama lengkap.
            ("NAMA LENGKAP", entry_nama, 0, 1),
            # Kata sandi sementara.
            (f"KATA SANDI SEMENTARA (MIN. {MIN_SANDI})", entry_sandi, 2, 0),
            # Peran.
            ("PERAN", pilih_peran, 2, 1),
        ]
        # Telusuri susunan field.
        for teks_label, widget, baris, kolom in susunan:
            # Jarak kiri untuk kolom kedua.
            padx = (0, 0) if kolom == 0 else (10, 0)
            # Letakkan label.
            self.buat_label_kecil(grid, teks_label).grid(
                row=baris, column=kolom, sticky="w", padx=padx, pady=(8, 3))
            # Letakkan widget di bawah label.
            widget.grid(row=baris + 1, column=kolom, sticky="ew", padx=padx,
                        ipady=6 if widget is not pilih_peran else 2)

        # Fungsi dalam: tambah akun.
        def tambah():
            # Minta ManajemenAkun membuat akun dari isian.
            ok, pesan = self.akun.buat_akun(
                entry_user.get(), entry_nama.get(), entry_sandi.get(),
                pilih_peran.get())
            # Jika gagal...
            if not ok:
                # ...tampilkan peringatan...
                messagebox.showwarning("Gagal", pesan, parent=dialog)
                # ...dan berhenti.
                return
            # Tampilkan pesan sukses.
            messagebox.showinfo(
                "Berhasil",
                pesan + "\nPengguna baru diminta mengganti kata sandi "
                        "saat masuk pertama kali.", parent=dialog)
            # Telusuri kolom isian...
            for entry in (entry_user, entry_nama, entry_sandi):
                # ...kosongkan.
                entry.kosongkan()
            # Segarkan tabel akun.
            segarkan()

        # Fungsi dalam: hapus akun terpilih.
        def hapus():
            # Ambil username terpilih.
            username = terpilih["username"]
            # Jika belum ada yang dipilih...
            if username is None:
                # ...beri peringatan...
                messagebox.showwarning("Gagal", "Pilih akun di tabel dulu.",
                                       parent=dialog)
                # ...dan berhenti.
                return
            # Minta konfirmasi (bawaan 'Tidak').
            jawaban = messagebox.askyesno(
                "Konfirmasi", f"Yakin hapus akun {username}?",
                icon="warning", default="no", parent=dialog)
            # Jika tidak jadi...
            if not jawaban:
                # ...berhenti.
                return
            # Hapus akun lewat ManajemenAkun.
            ok, pesan = self.akun.hapus_akun(username, self.pengguna["username"])
            # Jika gagal...
            if not ok:
                # ...tampilkan peringatan...
                messagebox.showwarning("Gagal", pesan, parent=dialog)
                # ...dan berhenti.
                return
            # Segarkan tabel.
            segarkan()

        # Baris tombol Tambah Akun dan Hapus Terpilih.
        self.buat_baris_tombol(dalam, [
            ("Tambah Akun", tambah, "success"),
            ("Hapus Terpilih", hapus, "danger"),
        ]).pack(fill="x", pady=(16, 0))

        # Ukuran jendela mengikuti isinya, supaya tombol tidak terpotong
        # walau skala tampilan Windows (DPI) besar
        # Hitung ukuran dialog.
        dialog.update_idletasks()
        # Atur ukuran dialog sesuai isi (minimal 640 lebar).
        dialog.geometry(f"{max(640, dialog.winfo_reqwidth())}x{dialog.winfo_reqheight()}")

        # Tunggu dialog ditutup.
        self.tunggu_dialog(dialog)

    # ==================================================================
    # AKSI TOMBOL
    # ==================================================================
    # Aksi tombol Tambah.
    def aksi_tambah(self):
        # Baca isi form.
        d = self.ambil_form()
        # Panggil tambah_buku di logika.
        ok, pesan = self.perpus.tambah_buku(
            d["id"], d["judul"], d["penulis"],
            d["tahun"], d["kategori"], d["stok"])
        # Tampilkan pesan; jika berhasil...
        if self.tampilkan_hasil(ok, pesan):
            # ...simpan ke JSON...
            self.simpan_otomatis()
            # ...segarkan tabel...
            self.muat_tabel()
            # ...dan bersihkan form.
            self.bersihkan_form()

    # Aksi tombol Ubah.
    def aksi_ubah(self):
        # Baca isi form.
        d = self.ambil_form()
        # Panggil ubah_buku di logika.
        ok, pesan = self.perpus.ubah_buku(
            d["id"], d["judul"], d["penulis"],
            d["tahun"], d["kategori"], d["stok"])
        # Jika berhasil...
        if self.tampilkan_hasil(ok, pesan):
            # ...simpan...
            self.simpan_otomatis()
            # ...segarkan tabel...
            self.muat_tabel()
            # ...bersihkan form.
            self.bersihkan_form()

    # Aksi tombol Hapus.
    def aksi_hapus(self):
        # Ambil ID dari form.
        id_buku = self.entries["id"].get().strip()
        # Jika kosong...
        if id_buku == "":
            # ...peringatkan pilih buku dulu...
            messagebox.showwarning("Gagal", "Pilih buku di tabel dulu.",
                                   parent=self.root)
            # ...dan berhenti.
            return

        # Minta konfirmasi hapus.
        jawaban = messagebox.askyesno(
            "Konfirmasi", f"Yakin hapus buku {id_buku}?",
            icon="warning", default="no", parent=self.root)
        # Jika tidak jadi...
        if not jawaban:
            # ...berhenti.
            return

        # Panggil hapus_buku di logika.
        ok, pesan = self.perpus.hapus_buku(id_buku)
        # Jika berhasil...
        if self.tampilkan_hasil(ok, pesan):
            # ...simpan...
            self.simpan_otomatis()
            # ...segarkan tabel...
            self.muat_tabel()
            # ...bersihkan form.
            self.bersihkan_form()

    # Aksi tombol Cari.
    def aksi_cari(self):
        # Ambil kata kunci.
        kata_kunci = self.entry_cari.get().strip()
        # Jika kosong...
        if kata_kunci == "":
            # ...tampilkan semua buku...
            self.muat_tabel()
            # ...dan berhenti.
            return

        # Cari buku di logika.
        hasil = self.perpus.cari_buku(kata_kunci)
        # Tampilkan hasil pencarian di tabel.
        self.muat_tabel(hasil)
        # Jika tidak ada hasil...
        if len(hasil) == 0:
            # ...beri pesan.
            messagebox.showinfo("Cari", "Tidak ada buku yang cocok.",
                                parent=self.root)

    # Aksi tombol Tampilkan Semua.
    def aksi_tampil_semua(self):
        # Kosongkan kolom pencarian.
        self.entry_cari.kosongkan()
        # Tampilkan semua buku.
        self.muat_tabel()

    # Aksi tombol Pinjam.
    def aksi_pinjam(self):
        # Ambil ID dari form.
        id_buku = self.entries["id"].get().strip()
        # Ambil nama peminjam.
        nama = self.entry_peminjam.get()
        # Panggil pinjam_buku di logika.
        ok, pesan = self.perpus.pinjam_buku(id_buku, nama)
        # Jika berhasil...
        if self.tampilkan_hasil(ok, pesan):
            # ...simpan...
            self.simpan_otomatis()
            # ...segarkan tabel...
            self.muat_tabel()
            # ...kosongkan nama peminjam...
            self.entry_peminjam.kosongkan()
            # ...pilih lagi baris buku tersebut.
            self.pilih_id(id_buku)   # tetap terpilih, stok di form ikut diperbarui

    # Aksi tombol Kembalikan.
    def aksi_kembalikan(self):
        # Ambil ID dari form.
        id_buku = self.entries["id"].get().strip()
        # Ambil nama peminjam.
        nama = self.entry_peminjam.get().strip()
        # Jika nama kosong...
        if nama == "":
            # Nama dikosongkan: cari sendiri siapa yang meminjam buku ini
            # ...cari sendiri siapa peminjamnya...
            nama = self.tentukan_peminjam(id_buku)
            # ...jika dibatalkan/gagal...
            if nama is None:
                # ...berhenti...
                return
            # ...jika ketemu, isi kolom nama.
            self.entry_peminjam.isi(nama)
        # Panggil kembalikan_buku di logika.
        ok, pesan = self.perpus.kembalikan_buku(id_buku, nama)
        # Jika berhasil...
        if self.tampilkan_hasil(ok, pesan):
            # ...simpan...
            self.simpan_otomatis()
            # ...segarkan tabel...
            self.muat_tabel()
            # ...kosongkan nama...
            self.entry_peminjam.kosongkan()
            # ...pilih lagi baris buku.
            self.pilih_id(id_buku)

    # Daftar nama peminjam buku tertentu.
    def peminjam_buku(self, id_buku):
        """List nama (tanpa duplikat) yang SEDANG meminjam buku ini."""
        # List nama.
        daftar_nama = []
        # Telusuri detail pinjaman aktif (tuple dibongkar ke 7 variabel).
        for (id_catat, judul, nama, tgl, tempo, hari, denda) in \
                self.perpus.daftar_pinjaman_detail():
            # Jika buku sama dan nama belum ada di daftar...
            if id_catat == id_buku and nama not in daftar_nama:
                # ...tambahkan nama.
                daftar_nama.append(nama)
        # Kembalikan daftar nama.
        return daftar_nama

    # Menentukan peminjam saat kolom nama kosong.
    def tentukan_peminjam(self, id_buku):
        """
        Cari tahu siapa yang mengembalikan buku ini saat kolom nama kosong.
        - belum pilih buku        -> peringatan, kembalikan None
        - tidak sedang dipinjam   -> peringatan, kembalikan None
        - dipinjam 1 orang        -> langsung pakai namanya
        - dipinjam beberapa orang -> tanya lewat kotak pilihan (None jika dibatalkan)
        """
        # Jika belum ada buku dipilih...
        if id_buku == "":
            # ...peringatkan...
            messagebox.showwarning("Gagal", "Pilih buku di tabel dulu.",
                                   parent=self.root)
            # ...dan kembalikan None.
            return None

        # Ambil daftar peminjam buku ini.
        daftar_nama = self.peminjam_buku(id_buku)
        # Jika tidak ada yang meminjam...
        if len(daftar_nama) == 0:
            # ...peringatkan...
            messagebox.showwarning(
                "Gagal", "Buku ini tidak sedang dipinjam siapa pun.",
                parent=self.root)
            # ...dan kembalikan None.
            return None
        # Jika hanya satu peminjam...
        if len(daftar_nama) == 1:
            # ...langsung pakai namanya.
            return daftar_nama[0]

        # Jika beberapa peminjam: minta pengguna memilih.
        return self.pilih_dari_daftar(
            "Pilih peminjam",
            f"Buku {id_buku} sedang dipinjam beberapa orang.\n"
            "Siapa yang mengembalikan?",
            daftar_nama)

    # Dipanggil saat baris 'Sedang Dipinjam' diklik.
    def isi_dari_pinjaman(self, nilai):
        """
        Dipanggil saat baris di jendela 'Sedang Dipinjam' diklik.
        nilai = isi baris: nilai[0] = ID buku, nilai[2] = nama peminjam.
        Hasilnya: buku terpilih di tabel utama, form terisi, nama peminjam terisi.
        """
        # Ambil ID buku dari baris (kolom 0).
        id_buku = nilai[0]
        # Ambil nama peminjam (kolom 2).
        nama = nilai[2]
        # Ambil objek buku.
        buku = self.perpus.ambil_buku(id_buku)
        # Jika buku tidak ada...
        if buku is None:
            # ...berhenti.
            return

        # Bukunya mungkin tidak tampil di tabel utama (sedang dicari/disaring)
        # Jika buku tidak tampil di tabel (karena pencarian)...
        if not self.pilih_id(id_buku):
            # ...tampilkan semua buku...
            self.aksi_tampil_semua()
            # ...lalu pilih bukunya.
            self.pilih_id(id_buku)

        # Pastikan form terisi.
        self.isi_form_dari_buku(buku)       # pastikan form terisi
        # Isi nama peminjam.
        self.entry_peminjam.isi(nama)

    # Tampilkan jendela riwayat.
    def tampil_riwayat(self):
        # List baris riwayat.
        daftar_baris = []
        # enumerate(..., start=1) memberi nomor urut mulai dari 1
        # Telusuri riwayat bernomor; tiap catatan dibongkar ke 4 variabel.
        for no, (aksi, id_buku, nama, waktu) in enumerate(self.perpus.riwayat, start=1):
            # Tambahkan baris (no, waktu, aksi, id, nama).
            daftar_baris.append((no, waktu, aksi, id_buku, nama))
        # Tampilkan dialog tabel riwayat.
        self.tampilkan_tabel_dialog(
            "Riwayat Peminjaman",
            ("No", "Waktu", "Aksi", "ID Buku", "Nama"),
            daftar_baris, (60, 160, 90, 90, 190))

    # Tampilkan jendela 'Sedang Dipinjam'.
    def tampil_peminjaman_aktif(self):
        """Siapa meminjam apa, jatuh tempo, dan denda yang sedang berjalan."""
        # List baris tabel.
        daftar_baris = []
        # Telusuri detail pinjaman aktif.
        for (id_buku, judul, nama, tgl, tempo, hari, denda) in \
                self.perpus.daftar_pinjaman_detail():
            # Jika terlambat...
            if hari > 0:
                # ...status 'Terlambat'.
                status = "Terlambat"
            # Jika tidak...
            else:
                # ...status 'Aman'.
                status = "Aman"
            # Tambahkan baris dengan status di kolom terakhir.
            daftar_baris.append((id_buku, judul, nama, tgl, tempo,
                                 hari, denda, status))
        # Tampilkan dialog; baris yang diklik mengisi form utama.
        self.tampilkan_tabel_dialog(
            "Sedang Dipinjam",
            ("ID Buku", "Judul", "Peminjam", "Tgl Pinjam", "Jatuh Tempo",
             "Terlambat (hari)", "Denda (Rp)", "Status"),
            daftar_baris, (80, 200, 110, 150, 120, 150, 120, 100),
            kolom_status=7, saat_klik=self.isi_dari_pinjaman)

    # Tampilkan statistik per kategori.
    def tampil_statistik(self):
        """Ringkasan per kategori: jumlah judul, total stok, dan grafik batang teks."""
        # Ambil statistik dari logika.
        statistik = self.perpus.statistik_kategori()   # {kategori: (judul, stok)}
        # List baris tabel.
        daftar_baris = []
        # Penghitung total judul.
        total_judul = 0
        # Penghitung total stok.
        total_stok = 0
        # Telusuri tiap kategori.
        for kategori, (jumlah_judul, stok) in statistik.items():
            # Tambah ke total judul.
            total_judul += jumlah_judul
            # Tambah ke total stok.
            total_stok += stok
            # Tambahkan baris; blok penuh sebanyak stok jadi grafik batang teks.
            daftar_baris.append((kategori, jumlah_judul, stok, "\u2588" * stok))
        # Tambahkan baris TOTAL.
        daftar_baris.append(("TOTAL", total_judul, total_stok, ""))
        # Tampilkan dialog statistik.
        self.tampilkan_tabel_dialog(
            "Statistik Kategori",
            ("Kategori", "Jumlah Judul", "Total Stok", "Grafik Stok"),
            daftar_baris, (120, 150, 120, 280))

    # ---------- Ekspor CSV ----------
    # Dialog 'Simpan sebagai' untuk CSV.
    def minta_nama_file_csv(self, judul, nama_awal):
        """Dialog 'Simpan sebagai'. Kembalikan nama file, atau '' jika dibatalkan."""
        # Tampilkan dialog dan kembalikan nama file.
        return filedialog.asksaveasfilename(
            parent=self.root, title=judul, initialfile=nama_awal,
            defaultextension=".csv", filetypes=[("File CSV", "*.csv")])

    # Aksi menu ekspor daftar buku.
    def aksi_ekspor_buku(self):
        # Minta nama file.
        nama_file = self.minta_nama_file_csv("Ekspor daftar buku", "daftar_buku.csv")
        # Jika dibatalkan...
        if nama_file == "":
            # ...berhenti.
            return
        # Ekspor lewat logika.
        ok, pesan = self.perpus.ekspor_buku_csv(nama_file)
        # Tampilkan pesan hasil.
        self.tampilkan_hasil(ok, pesan)

    # Aksi menu ekspor riwayat.
    def aksi_ekspor_riwayat(self):
        # Minta nama file.
        nama_file = self.minta_nama_file_csv("Ekspor riwayat", "riwayat.csv")
        # Jika dibatalkan...
        if nama_file == "":
            # ...berhenti.
            return
        # Ekspor riwayat lewat logika.
        ok, pesan = self.perpus.ekspor_riwayat_csv(nama_file)
        # Tampilkan pesan hasil.
        self.tampilkan_hasil(ok, pesan)


# ======================================================================
# Program utama
# ======================================================================
# Fungsi utama: pintu masuk program.
def main():
    # Jika sistem operasi Windows...
    if sys.platform == "win32":
        # ...coba atur layar agar tajam (DPI aware).
        try:
            # Supaya tulisan tajam di layar beresolusi tinggi (Windows)
            # Impor ctypes.
            import ctypes
            # Aktifkan DPI awareness.
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        # Jika gagal...
        except (ImportError, AttributeError, OSError):
            # ...abaikan.
            pass

    # Muat akun (buat admin awal jika kosong).
    akun = ManajemenAkun()
    # Ulangi terus: login -> aplikasi -> logout -> login lagi.
    while True:
        # Tampilkan jendela login.
        pengguna = tampilkan_login(akun)
        # Jika login ditutup tanpa masuk...
        if pengguna is None:          # jendela login ditutup -> keluar program
            # ...keluar dari loop.
            break

        # Buat jendela utama.
        root = tk.Tk()
        # Buat aplikasi dengan data pengguna.
        aplikasi = AplikasiGUI(root, pengguna, akun)
        # Jalankan loop event sampai jendela ditutup.
        root.mainloop()
        # Jika ditutup biasa (bukan Logout)...
        if not aplikasi.minta_logout:  # jendela ditutup biasa -> keluar program
            # ...keluar dari loop dan program berakhir.
            break
        # Logout -> ulangi: tampilkan login lagi


# Jalankan main() hanya jika file ini dijalankan langsung.
if __name__ == "__main__":
    # Panggil fungsi utama.
    main()
