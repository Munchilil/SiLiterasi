"""
Perpustakaan Mini - Tampilan tkinter (versi modern, palet cokelat perpustakaan)

Cara pakai:
    1. Tidak perlu instal apa pun (tkinter sudah bawaan Python)
    2. Taruh file ini SATU FOLDER dengan perpustakaan.py
    3. Jalankan:  python perpustakaan_tkinter_modern.py

Pembagian tugas:
    perpustakaan.py                  -> logika (class Buku & Perpustakaan). TIDAK diubah.
    perpustakaan_tkinter_modern.py   -> tampilan saja (file ini).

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
      disimpan sebagai teks biasa, melainkan hash PBKDF2 + garam acak.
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
"""

import hashlib
import hmac
import json
import os
import re
import secrets
import sys
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

# Logika diambil dari file perpustakaan.py (satu folder)
from perpustakaan import Perpustakaan, KATEGORI, FILE_DATA, FOLDER_PROGRAM


# ======================================================================
# WARNA DAN GAYA: semua ada di sini
# ======================================================================
WARNA = {
    # Palet "perpustakaan kayu" : cokelat hangat + sentuhan dusty rose
    "latar": "#F5ECE2",        # latar jendela (krem perkamen)
    "putih": "#FFFBF7",        # kartu dan panel (gading hangat)
    "garis": "#E7D6C4",        # garis tipis / border
    "border_input": "#D8C2AC",
    "teks": "#3E2723",         # cokelat espresso
    "teks_redup": "#8D6E63",
    "placeholder": "#B79F8E",
    "header": "#5D4037",       # cokelat walnut
    "header_sub": "#F2C4CE",   # pink lembut di atas header
    "fokus": "#C9778A",        # border kolom input saat diklik (dusty rose)
    "pilih": "#F7DDE2",        # baris terpilih (pink pucat)
    "heading_tabel": "#EFDFCF",
    "input_terkunci": "#F1E5D8",
}

# DICT: nama varian -> (warna tombol, warna saat disorot mouse, warna tulisan)
VARIAN = {
    "primary": ("#8B5A3C", "#6F452B", "white"),   # cokelat pelana
    "success": ("#6B8E5A", "#567348", "white"),   # hijau sage
    "warning": ("#C98A3B", "#A87029", "white"),   # karamel
    "danger":  ("#B3443F", "#923632", "white"),   # merah bata
    "teal":    ("#BE6B80", "#A55569", "white"),   # dusty rose (pengganti teal)
    "header":  ("#5D4037", "#7B5547", "white"),
    "biasa":   ("#FFFBF7", "#F5E6DA", "#5D4037"),
}

# DICT: status -> nama tag warna baris di tabel.
# (Treeview mewarnai satu BARIS penuh, bukan satu sel.)
# Status "aman" (Tersedia/Aman) tidak diwarnai supaya tabel tetap tenang.
STATUS_TAG = {
    "Terbatas": "oranye",
    "Habis": "merah",
    "Terlambat": "merah",
}
TAG_WARNA = {
    "oranye": "#A8641A",
    "merah": "#B3443F",
}

FONT = ("Segoe UI", 10)
FONT_TEBAL = ("Segoe UI", 10, "bold")
FONT_KECIL = ("Segoe UI", 8, "bold")
FONT_JUDUL_BAGIAN = ("Segoe UI", 12, "bold")
FONT_ANGKA = ("Segoe UI", 22, "bold")
FONT_JUDUL_APP = ("Segoe UI", 18, "bold")


# ======================================================================
# KOMPONEN: kolom input dengan placeholder (teks petunjuk abu-abu)
# ======================================================================
class EntryModern(tk.Entry):
    """
    tk.Entry yang tampil modern (border tipis, berubah warna saat diklik) dan
    punya placeholder. get() mengembalikan "" kalau yang tampil hanya placeholder,
    jadi kode lain bisa memakainya seperti Entry biasa.
    """
    def __init__(self, induk, placeholder=""):
        super().__init__(
            induk, font=FONT, relief="flat", bd=0,
            bg=WARNA["putih"], fg=WARNA["teks"],
            insertbackground=WARNA["teks"],
            readonlybackground=WARNA["input_terkunci"],
            highlightthickness=1,
            highlightbackground=WARNA["border_input"],
            highlightcolor=WARNA["fokus"])
        self.placeholder = placeholder
        self.placeholder_aktif = False
        self.sedang_fokus = False
        self.bind("<FocusIn>", self.saat_fokus_masuk)
        self.bind("<FocusOut>", self.saat_fokus_keluar)
        self.pasang_placeholder()

    # ---------- placeholder ----------
    def pasang_placeholder(self):
        if self.placeholder != "" and not self.placeholder_aktif and \
                tk.Entry.get(self) == "":
            tk.Entry.insert(self, 0, self.placeholder)
            self.config(fg=WARNA["placeholder"])
            self.placeholder_aktif = True

    def buang_placeholder(self):
        if self.placeholder_aktif:
            tk.Entry.delete(self, 0, "end")
            self.config(fg=WARNA["teks"])
            self.placeholder_aktif = False

    def saat_fokus_masuk(self, event):
        self.sedang_fokus = True
        if str(self.cget("state")) == "normal":
            self.buang_placeholder()

    def saat_fokus_keluar(self, event):
        self.sedang_fokus = False
        if str(self.cget("state")) == "normal":
            self.pasang_placeholder()

    # ---------- pemakaian dari luar ----------
    def get(self):
        if self.placeholder_aktif:
            return ""
        return tk.Entry.get(self)

    def isi(self, teks):
        """Ganti seluruh isi kolom (juga bisa dipakai saat kolom terkunci)."""
        keadaan = str(self.cget("state"))
        self.config(state="normal")
        self.buang_placeholder()
        tk.Entry.delete(self, 0, "end")
        tk.Entry.insert(self, 0, str(teks))
        if str(teks) == "" and not self.sedang_fokus:
            self.pasang_placeholder()
        self.config(state=keadaan)

    def kosongkan(self):
        self.isi("")

    def kunci(self, terkunci):
        """True = hanya bisa dibaca (dipakai untuk kolom ID saat mengedit)."""
        if terkunci:
            self.config(state="readonly")
        else:
            self.config(state="normal")
            if tk.Entry.get(self) == "" and not self.sedang_fokus:
                self.pasang_placeholder()


# ======================================================================
# KOMPONEN: autocomplete untuk kolom nama peminjam
# ======================================================================
class PelengkapNama:
    """
    Autocomplete sederhana: saat mengetik, daftar saran (Listbox) muncul tepat
    di bawah kolom. Klik saran, atau tekan panah bawah lalu Enter, untuk memilih.
    fungsi_daftar = fungsi yang mengembalikan list semua nama yang mungkin.
    """
    def __init__(self, entry, induk, fungsi_daftar, maks_baris=6):
        self.entry = entry
        self.fungsi_daftar = fungsi_daftar
        self.maks_baris = maks_baris

        self.kotak = tk.Listbox(
            induk, height=1, font=FONT, bd=0, activestyle="none",
            exportselection=False, bg=WARNA["putih"], fg=WARNA["teks"],
            selectbackground=WARNA["pilih"], selectforeground=WARNA["teks"],
            highlightthickness=1, highlightbackground=WARNA["border_input"])

        entry.bind("<KeyRelease>", self.saat_ketik)
        entry.bind("<Down>", self.saat_panah_bawah)
        entry.bind("<Up>", self.saat_panah_atas)
        entry.bind("<Return>", self.saat_enter)
        entry.bind("<Escape>", self.sembunyikan)
        # add="+" : TAMBAHKAN pengikatan. Tanpa ini, bind() menimpa pengikatan
        # <FocusOut> milik EntryModern (pengelola placeholder) yang sudah ada.
        entry.bind("<FocusOut>", self.saat_fokus_keluar, add="+")
        self.kotak.bind("<ButtonRelease-1>", self.saat_diklik)

    def terlihat(self):
        return self.kotak.winfo_ismapped()

    def sembunyikan(self, event=None):
        self.kotak.place_forget()

    def saat_fokus_keluar(self, event):
        # Ditunda sebentar supaya klik pada saran sempat diproses dulu
        self.entry.after(150, self.sembunyikan)

    def saat_ketik(self, event):
        # Abaikan tombol navigasi (ditangani fungsi lain)
        if event.keysym in ("Up", "Down", "Return", "Escape", "Tab"):
            return

        ketikan = self.entry.get().strip().lower()
        if ketikan == "":
            self.sembunyikan()
            return

        cocok = []
        for nama in self.fungsi_daftar():
            if ketikan in nama.lower():      # cocok di bagian mana saja
                cocok.append(nama)

        # Sembunyikan kalau tak ada yang cocok, atau satu-satunya saran sudah
        # sama persis dengan yang diketik
        if len(cocok) == 0 or (len(cocok) == 1 and cocok[0].lower() == ketikan):
            self.sembunyikan()
            return

        self.kotak.delete(0, "end")
        for nama in cocok:
            self.kotak.insert("end", nama)
        self.kotak.config(height=min(len(cocok), self.maks_baris))
        # place(in_=entry): posisi relatif terhadap kolom nama, tepat di bawahnya
        self.kotak.place(in_=self.entry, x=0, y=0, relx=0, rely=1.0, relwidth=1.0)
        self.kotak.lift()

    def geser_pilihan(self, arah):
        jumlah = self.kotak.size()
        sekarang = self.kotak.curselection()
        if len(sekarang) == 0:
            indeks = 0 if arah > 0 else jumlah - 1
        else:
            indeks = max(0, min(jumlah - 1, sekarang[0] + arah))
        self.kotak.selection_clear(0, "end")
        self.kotak.selection_set(indeks)
        self.kotak.activate(indeks)
        self.kotak.see(indeks)

    def saat_panah_bawah(self, event):
        if self.terlihat():
            self.geser_pilihan(1)
            return "break"

    def saat_panah_atas(self, event):
        if self.terlihat():
            self.geser_pilihan(-1)
            return "break"

    def saat_enter(self, event):
        if self.terlihat() and len(self.kotak.curselection()) > 0:
            self.pilih()
            return "break"

    def saat_diklik(self, event):
        self.pilih()

    def pilih(self):
        pilihan = self.kotak.curselection()
        if len(pilihan) == 0:
            return
        nama = self.kotak.get(pilihan[0])
        self.entry.isi(nama)
        self.sembunyikan()
        self.entry.focus_set()
        self.entry.icursor("end")


# ======================================================================
# KOMPONEN: panel yang bisa digulir (dipakai untuk panel form di kiri)
# ======================================================================
class PanelGulir(tk.Frame):
    """
    Panel dengan lebar tetap. Kalau isinya lebih tinggi dari jendela, muncul
    scrollbar dan roda mouse bisa dipakai, jadi isi tidak pernah terpotong.
    Letakkan widget di dalam atribut .isi
    """
    def __init__(self, induk, lebar):
        super().__init__(induk, bg=WARNA["latar"], width=lebar)
        self.pack_propagate(False)       # lebar dikunci sesuai parameter

        self.kanvas = tk.Canvas(self, bg=WARNA["latar"], highlightthickness=0,
                                bd=0)
        self.bar = ttk.Scrollbar(self, orient="vertical",
                                 command=self.kanvas.yview,
                                 style="Modern.Vertical.TScrollbar")
        self.kanvas.configure(yscrollcommand=self.bar.set)
        self.bar_terlihat = False

        self.isi = tk.Frame(self.kanvas, bg=WARNA["latar"])
        self.jendela_isi = self.kanvas.create_window(
            (0, 0), window=self.isi, anchor="nw")
        self.kanvas.pack(side="left", fill="both", expand=True)

        self.isi.bind("<Configure>", self.perbarui)
        self.kanvas.bind("<Configure>", self.saat_kanvas_berubah)

        # Roda mouse (Windows/macOS: MouseWheel, Linux: Button-4/5)
        self.bind_all("<MouseWheel>", self.saat_roda)
        self.bind_all("<Button-4>", self.saat_roda_linux)
        self.bind_all("<Button-5>", self.saat_roda_linux)

    def saat_kanvas_berubah(self, event):
        # Isi selalu selebar kanvas
        self.kanvas.itemconfigure(self.jendela_isi, width=event.width)
        self.perbarui()

    def perbarui(self, event=None):
        self.kanvas.configure(scrollregion=self.kanvas.bbox("all"))
        perlu_gulir = self.isi.winfo_reqheight() > self.kanvas.winfo_height()
        if perlu_gulir and not self.bar_terlihat:
            self.bar.pack(side="right", fill="y")
            self.bar_terlihat = True
        elif not perlu_gulir and self.bar_terlihat:
            self.bar.pack_forget()
            self.bar_terlihat = False
            self.kanvas.yview_moveto(0)

    def pointer_di_dalam(self):
        """True jika kursor mouse sedang berada di atas panel ini."""
        x, y = self.winfo_pointerxy()
        widget = self.winfo_containing(x, y)
        while widget is not None:
            if widget is self:
                return True
            widget = widget.master
        return False

    def saat_roda(self, event):
        if self.bar_terlihat and self.pointer_di_dalam():
            self.kanvas.yview_scroll(-1 if event.delta > 0 else 1, "units")

    def saat_roda_linux(self, event):
        if self.bar_terlihat and self.pointer_di_dalam():
            self.kanvas.yview_scroll(-1 if event.num == 4 else 1, "units")


# ======================================================================
# KOMPONEN: tabel (Treeview) dengan urut kolom dan pilihan baris
# ======================================================================
class TabelModern(tk.Frame):
    """
    Tabel bergaya modern.
    - Klik judul kolom untuk mengurutkan (tanda panah muncul di judul).
    - Angka diurutkan sebagai angka, teks diurutkan sebagai teks.
    - Data asli (tuple) disimpan sendiri di self.baris, jadi tidak bergantung
      pada teks yang dikembalikan Treeview.
    """
    def __init__(self, induk, nama_kolom, lebar_kolom, kolom_melebar=None,
                 tinggi=10):
        super().__init__(induk, bg=WARNA["putih"])
        self.nama_kolom = list(nama_kolom)
        self.baris = []             # LIST of TUPLE: data asli
        self.peta = {}              # DICT: iid Treeview -> tuple data asli
        self.kolom_status = None    # indeks kolom yang menentukan warna baris
        self.urut_kolom = 0
        self.urut_turun = False
        self.saat_pilih = None      # fungsi yang dipanggil saat pilihan berubah

        self.id_kolom = []
        for i in range(len(self.nama_kolom)):
            self.id_kolom.append(f"k{i}")

        self.tree = ttk.Treeview(self, columns=self.id_kolom, show="headings",
                                 selectmode="browse", height=tinggi,
                                 style="Modern.Treeview")
        for i, nama in enumerate(self.nama_kolom):
            # lambda k=i: nilai i "dibekukan" per tombol, bukan nilai terakhir loop
            self.tree.heading(self.id_kolom[i], text=nama, anchor="w",
                              command=lambda k=i: self.urutkan(k))
            self.tree.column(self.id_kolom[i], width=lebar_kolom[i], minwidth=40,
                             anchor="w", stretch=(i == kolom_melebar))

        bar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview,
                            style="Modern.Vertical.TScrollbar")
        self.tree.configure(yscrollcommand=bar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        bar.pack(side="right", fill="y")

        for nama_tag, warna in TAG_WARNA.items():
            self.tree.tag_configure(nama_tag, foreground=warna)

        self.tree.bind("<<TreeviewSelect>>", self.saat_pilihan_berubah)

    # ---------- mengisi ----------
    def isi(self, daftar_baris, kolom_status=None):
        """Isi tabel dari list of tuple. kolom_status = indeks kolom yang
        isinya (mis. 'Habis') menentukan warna baris."""
        self.baris = list(daftar_baris)
        self.kolom_status = kolom_status

        # Kolom yang seluruh isinya angka dirata-tengahkan
        for i in range(len(self.nama_kolom)):
            semua_angka = len(self.baris) > 0
            for baris in self.baris:
                if not isinstance(baris[i], int):
                    semua_angka = False
            posisi = "center" if semua_angka else "w"
            self.tree.column(self.id_kolom[i], anchor=posisi)
            self.tree.heading(self.id_kolom[i], anchor=posisi)

        self.tampilkan()

    def kunci_urut(self, baris):
        nilai = baris[self.urut_kolom]
        if isinstance(nilai, int):
            return nilai
        return str(nilai).lower()

    def tampilkan(self):
        """Gambar ulang semua baris sesuai urutan yang aktif."""
        for iid in self.tree.get_children():
            self.tree.delete(iid)
        self.peta = {}

        terurut = sorted(self.baris, key=self.kunci_urut, reverse=self.urut_turun)
        for nomor, baris in enumerate(terurut):
            iid = f"r{nomor}"
            tag = ()
            if self.kolom_status is not None:
                nama_tag = STATUS_TAG.get(baris[self.kolom_status])
                if nama_tag is not None:
                    tag = (nama_tag,)
            self.tree.insert("", "end", iid=iid, values=baris, tags=tag)
            self.peta[iid] = baris

        self.perbarui_panah()

    def perbarui_panah(self):
        for i, nama in enumerate(self.nama_kolom):
            teks = nama
            if i == self.urut_kolom:
                teks = nama + ("  \u25BC" if self.urut_turun else "  \u25B2")
            self.tree.heading(self.id_kolom[i], text=teks)

    def urutkan(self, kolom):
        """Dipanggil saat judul kolom diklik. Klik lagi = balik arah."""
        terpilih = self.baris_terpilih()
        if self.urut_kolom == kolom:
            self.urut_turun = not self.urut_turun
        else:
            self.urut_kolom = kolom
            self.urut_turun = False
        self.tampilkan()
        if terpilih is not None:            # pulihkan baris yang tadi terpilih
            for iid, baris in self.peta.items():
                if baris == terpilih:
                    self.tree.selection_set(iid)
                    self.tree.see(iid)
                    break

    # ---------- pilihan ----------
    def saat_pilihan_berubah(self, event):
        if self.saat_pilih is not None:
            self.saat_pilih()

    def baris_terpilih(self):
        """Tuple data asli dari baris terpilih, atau None."""
        pilihan = self.tree.selection()
        if len(pilihan) == 0:
            return None
        return self.peta.get(pilihan[0])

    def pilih_berdasarkan(self, kolom, nilai):
        """Pilih baris yang kolom ke-'kolom'-nya sama dengan nilai.
        Kembalikan True jika ketemu."""
        for iid, baris in self.peta.items():
            if str(baris[kolom]) == nilai:
                self.tree.selection_set(iid)
                self.tree.see(iid)
                return True
        return False

    def lepas_pilihan(self):
        for iid in self.tree.selection():
            self.tree.selection_remove(iid)

    def jumlah_baris(self):
        return len(self.peta)

    def pasang_klik(self, fungsi):
        """Baris yang diklik dikirim ke fungsi sebagai list teks."""
        self.tree.config(cursor="hand2")

        def saat_klik(event):
            if self.tree.identify_region(event.x, event.y) != "cell":
                return
            iid = self.tree.identify_row(event.y)
            if iid in self.peta:
                nilai = []
                for isi in self.peta[iid]:
                    nilai.append(str(isi))
                fungsi(nilai)

        self.tree.bind("<ButtonRelease-1>", saat_klik)


# ======================================================================
# TOMBOL MODERN (fungsi biasa, dipakai jendela login dan jendela utama)
# ======================================================================
def buat_tombol_modern(induk, teks, perintah, varian="biasa"):
    """Buat satu tombol. varian menentukan warna (lihat dict VARIAN)."""
    warna, warna_hover, warna_teks = VARIAN[varian]
    if varian == "biasa":
        garis = WARNA["border_input"]
    elif varian == "header":
        garis = "#E3A8B6"
    else:
        garis = warna

    tombol = tk.Button(
        induk, text=teks, command=perintah, font=FONT_TEBAL,
        bg=warna, fg=warna_teks, activebackground=warna_hover,
        activeforeground=warna_teks, relief="flat", bd=0, cursor="hand2",
        highlightthickness=1, highlightbackground=garis, padx=14, pady=7)
    # Efek sorot: warna berubah saat mouse di atas tombol
    tombol.bind("<Enter>", lambda event: tombol.config(bg=warna_hover))
    tombol.bind("<Leave>", lambda event: tombol.config(bg=warna))
    return tombol


# ======================================================================
# AKUN PENGGUNA: penyimpanan + kata sandi ter-hash
# ======================================================================
FILE_PENGGUNA = os.path.join(FOLDER_PROGRAM, "data_pengguna.json")
PERAN = ("admin", "petugas")
PUTARAN_HASH = 200_000     # makin besar makin lambat ditebak (brute force)
MAKS_PERCOBAAN = 5         # salah sebanyak ini -> login dikunci
DETIK_KUNCI = 30           # lama login dikunci (detik)
MIN_SANDI = 6
SANDI_AWAL = "admin123"


class ManajemenAkun:
    """
    Menyimpan akun di file JSON. Struktur data:
        self.pengguna = {username: {"nama", "peran", "garam", "hash", "wajib_ganti"}}
    Kata sandi tidak pernah disimpan apa adanya: yang disimpan adalah hash
    PBKDF2 dari (kata sandi + garam acak), jadi isi file tidak bisa dibaca balik.
    """
    def __init__(self, nama_file=FILE_PENGGUNA):
        self.nama_file = nama_file
        self.pengguna = {}
        self.catatan = ""          # pesan untuk jendela login (mis. file rusak)
        self.muat()
        if len(self.pengguna) == 0:
            self.catat("admin", "Administrator", SANDI_AWAL, "admin", True)
            self.simpan()

    # ---------- bagian dalam ----------
    def _hash(self, kata_sandi, garam_hex):
        hasil = hashlib.pbkdf2_hmac(
            "sha256", kata_sandi.encode("utf-8"),
            bytes.fromhex(garam_hex), PUTARAN_HASH)
        return hasil.hex()

    def catat(self, username, nama, kata_sandi, peran, wajib_ganti):
        garam = secrets.token_hex(16)
        self.pengguna[username] = {
            "nama": nama, "peran": peran, "garam": garam,
            "hash": self._hash(kata_sandi, garam), "wajib_ganti": wajib_ganti}

    def _salinan(self, username):
        data = self.pengguna[username]
        return {"username": username, "nama": data["nama"],
                "peran": data["peran"], "wajib_ganti": data["wajib_ganti"]}

    # ---------- file ----------
    def muat(self):
        if not os.path.exists(self.nama_file):
            return
        try:
            with open(self.nama_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            hasil = {}
            for username, d in data.items():
                hasil[username] = {
                    "nama": str(d["nama"]), "peran": d["peran"],
                    "garam": d["garam"], "hash": d["hash"],
                    "wajib_ganti": bool(d.get("wajib_ganti", False))}
                bytes.fromhex(d["garam"])      # pastikan garam valid
            self.pengguna = hasil
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            # File rusak: amankan, lalu mulai dengan akun awal
            try:
                os.replace(self.nama_file, self.nama_file + ".rusak")
            except OSError:
                pass
            self.pengguna = {}
            self.catatan = ("File akun rusak dan diamankan sebagai "
                            "data_pengguna.json.rusak. Akun awal dibuat ulang.")

    def simpan(self):
        sementara = self.nama_file + ".tmp"
        try:
            with open(sementara, "w", encoding="utf-8") as f:
                json.dump(self.pengguna, f, indent=2, ensure_ascii=False)
            os.replace(sementara, self.nama_file)       # tulis aman (atomik)
            return True, "Data akun tersimpan."
        except OSError as galat:
            return False, f"Gagal menyimpan data akun: {galat}"

    # ---------- pemakaian dari luar ----------
    def verifikasi(self, username, kata_sandi):
        """Kembalikan dict pengguna kalau cocok, None kalau salah."""
        username = username.strip().lower()
        data = self.pengguna.get(username)
        # Hash tetap dihitung walau username tidak ada, supaya waktu prosesnya
        # sama dan orang luar tidak bisa menebak username mana yang valid.
        garam = data["garam"] if data is not None else "00" * 16
        hash_dicoba = self._hash(kata_sandi, garam)
        if data is None:
            return None
        if not hmac.compare_digest(hash_dicoba, data["hash"]):
            return None
        return self._salinan(username)

    def ambil(self, username):
        if username in self.pengguna:
            return self._salinan(username)
        return None

    def masih_akun_awal(self):
        """True selama akun admin bawaan belum mengganti kata sandinya."""
        data = self.pengguna.get("admin")
        return data is not None and data["wajib_ganti"]

    def buat_akun(self, username, nama, kata_sandi, peran):
        username = username.strip().lower()
        nama = nama.strip()
        if not re.fullmatch(r"[a-z0-9_]{3,20}", username):
            return False, "Username 3-20 karakter: huruf kecil, angka, atau garis bawah."
        if username in self.pengguna:
            return False, "Username sudah dipakai."
        if nama == "" or len(nama) > 40:
            return False, "Nama lengkap wajib diisi (maksimal 40 karakter)."
        if peran not in PERAN:
            return False, "Peran tidak dikenal."
        if len(kata_sandi) < MIN_SANDI:
            return False, f"Kata sandi minimal {MIN_SANDI} karakter."
        # Akun buatan admin wajib ganti kata sandi saat login pertama
        self.catat(username, nama, kata_sandi, peran, True)
        ok, pesan = self.simpan()
        if not ok:
            return False, pesan
        return True, f"Akun {username} dibuat."

    def ganti_sandi(self, username, sandi_lama, sandi_baru):
        if self.verifikasi(username, sandi_lama) is None:
            return False, "Kata sandi saat ini salah."
        if len(sandi_baru) < MIN_SANDI:
            return False, f"Kata sandi baru minimal {MIN_SANDI} karakter."
        if sandi_baru == sandi_lama:
            return False, "Kata sandi baru harus berbeda dari yang lama."
        data = self.pengguna[username]
        self.catat(username, data["nama"], sandi_baru, data["peran"], False)
        return self.simpan()

    def hapus_akun(self, username, oleh):
        """oleh = username yang sedang login (tidak boleh menghapus dirinya)."""
        if username not in self.pengguna:
            return False, "Akun tidak ditemukan."
        if username == oleh:
            return False, "Anda tidak bisa menghapus akun yang sedang dipakai."
        jumlah_admin = 0
        for data in self.pengguna.values():
            if data["peran"] == "admin":
                jumlah_admin += 1
        if self.pengguna[username]["peran"] == "admin" and jumlah_admin <= 1:
            return False, "Harus tersisa minimal satu admin."
        del self.pengguna[username]
        ok, pesan = self.simpan()
        if not ok:
            return False, pesan
        return True, f"Akun {username} dihapus."

    def daftar_baris(self):
        """LIST of TUPLE (username, nama, peran) untuk ditampilkan di tabel."""
        baris = []
        for username, data in self.pengguna.items():
            baris.append((username, data["nama"], data["peran"]))
        return baris


# ======================================================================
# DIALOG GANTI KATA SANDI (dipakai jendela login dan jendela utama)
# ======================================================================
def dialog_ganti_sandi(induk, akun, username, sandi_lama=None, wajib=False):
    """
    Kembalikan True kalau kata sandi berhasil diganti.
    sandi_lama diisi -> kolom 'kata sandi saat ini' disembunyikan (dipakai saat
    login pertama, karena kata sandi sementara baru saja diketik).
    """
    dialog = tk.Toplevel(induk)
    dialog.title("Ganti kata sandi")
    dialog.configure(bg=WARNA["latar"])
    dialog.resizable(False, False)
    dialog.transient(induk)
    hasil = {"berhasil": False}

    isi = tk.Frame(dialog, bg=WARNA["latar"])
    isi.pack(fill="both", expand=True, padx=20, pady=18)

    judul = "Buat kata sandi baru" if wajib else "Ganti kata sandi"
    tk.Label(isi, text=judul, font=FONT_JUDUL_BAGIAN, anchor="w",
             bg=WARNA["latar"], fg=WARNA["teks"]).pack(fill="x")
    if wajib:
        tk.Label(isi, text="Ini login pertama Anda. Ganti kata sandi sementara\n"
                           "sebelum melanjutkan.",
                 font=("Segoe UI", 9), anchor="w", justify="left",
                 bg=WARNA["latar"], fg=WARNA["teks_redup"]).pack(fill="x", pady=(2, 0))

    daftar_kolom = []          # semua kolom sandi (untuk tombol 'Tampilkan')

    def tambah_kolom(teks_label):
        tk.Label(isi, text=teks_label, font=FONT_KECIL, anchor="w",
                 bg=WARNA["latar"], fg=WARNA["teks_redup"]).pack(fill="x", pady=(12, 3))
        entry = EntryModern(isi)
        entry.config(show="\u2022", width=34)
        entry.pack(fill="x", ipady=6)
        daftar_kolom.append(entry)
        return entry

    entry_lama = None
    if sandi_lama is None:
        entry_lama = tambah_kolom("KATA SANDI SAAT INI")
    entry_baru = tambah_kolom(f"KATA SANDI BARU (MIN. {MIN_SANDI} KARAKTER)")
    entry_ulang = tambah_kolom("ULANGI KATA SANDI BARU")

    tampil = tk.BooleanVar(value=False)

    def ubah_tampil():
        for entry in daftar_kolom:
            entry.config(show="" if tampil.get() else "\u2022")

    tk.Checkbutton(
        isi, text="Tampilkan kata sandi", variable=tampil, command=ubah_tampil,
        font=("Segoe UI", 9), bg=WARNA["latar"], fg=WARNA["teks_redup"],
        activebackground=WARNA["latar"], activeforeground=WARNA["teks"],
        selectcolor=WARNA["putih"], bd=0, highlightthickness=0,
        cursor="hand2").pack(anchor="w", pady=(10, 0))

    label_galat = tk.Label(isi, text="", font=("Segoe UI", 9), anchor="w",
                           justify="left", wraplength=320, bg=WARNA["latar"],
                           fg=VARIAN["danger"][0])
    label_galat.pack(fill="x", pady=(8, 0))

    def simpan(event=None):
        lama = sandi_lama if sandi_lama is not None else entry_lama.get()
        baru = entry_baru.get()
        if baru != entry_ulang.get():
            label_galat.config(text="Kata sandi baru dan pengulangannya tidak sama.")
            return
        ok, pesan = akun.ganti_sandi(username, lama, baru)
        if not ok:
            label_galat.config(text=pesan)
            return
        hasil["berhasil"] = True
        dialog.destroy()

    baris = tk.Frame(isi, bg=WARNA["latar"])
    baris.pack(fill="x", pady=(12, 0))
    buat_tombol_modern(baris, "Batal", dialog.destroy, "biasa").pack(side="right")
    buat_tombol_modern(baris, "Simpan", simpan, "primary").pack(side="right", padx=8)

    # Letakkan di tengah jendela induk
    dialog.update_idletasks()
    x = induk.winfo_rootx() + max(0, (induk.winfo_width() - dialog.winfo_reqwidth()) // 2)
    y = induk.winfo_rooty() + max(0, (induk.winfo_height() - dialog.winfo_reqheight()) // 2)
    dialog.geometry(f"+{x}+{y}")

    dialog.bind("<Return>", simpan)
    dialog.bind("<Escape>", lambda event: dialog.destroy())
    try:
        dialog.grab_set()
    except tk.TclError:
        pass
    daftar_kolom[0].focus_set()
    dialog.wait_window()
    return hasil["berhasil"]


# ======================================================================
# JENDELA LOGIN
# ======================================================================
class JendelaLogin(tk.Tk):
    """
    Jendela pertama yang muncul. Setelah berhasil masuk, self.hasil berisi
    dict pengguna (username, nama, peran). Kalau jendela ditutup tanpa masuk,
    self.hasil tetap None.
    """
    def __init__(self, akun):
        super().__init__()
        self.akun = akun
        self.hasil = None
        self.gagal = 0             # jumlah salah kata sandi berturut-turut
        self.sisa_kunci = 0        # detik tersisa saat login dikunci

        self.title("SiLiterasi - Masuk")
        self.configure(bg=WARNA["latar"])
        self.resizable(False, False)
        self.bangun()
        self.bind("<Return>", self.proses_login)

        # Letakkan di tengah layar
        self.update_idletasks()
        x = (self.winfo_screenwidth() - self.winfo_reqwidth()) // 2
        y = (self.winfo_screenheight() - self.winfo_reqheight()) // 3
        self.geometry(f"+{x}+{y}")
        self.entry_user.focus_set()

    def bangun(self):
        header = tk.Frame(self, bg=WARNA["header"])
        header.pack(fill="x")
        tk.Label(header, text="SiLiterasi", font=FONT_JUDUL_APP,
                 bg=WARNA["header"], fg="white").pack(pady=(24, 0))
        tk.Label(header, text="Masuk untuk mengelola perpustakaan", font=FONT,
                 bg=WARNA["header"], fg=WARNA["header_sub"]).pack(pady=(2, 24))

        isi = tk.Frame(self, bg=WARNA["latar"])
        isi.pack(fill="both", expand=True, padx=28, pady=22)

        kartu = tk.Frame(isi, bg=WARNA["putih"], highlightthickness=1,
                         highlightbackground=WARNA["garis"])
        kartu.pack(fill="x")
        dalam = tk.Frame(kartu, bg=WARNA["putih"])
        dalam.pack(fill="x", padx=22, pady=20)

        tk.Label(dalam, text="NAMA PENGGUNA", font=FONT_KECIL, anchor="w",
                 bg=WARNA["putih"], fg=WARNA["teks_redup"]).pack(fill="x")
        self.entry_user = EntryModern(dalam, "mis. admin")
        self.entry_user.config(width=34)
        self.entry_user.pack(fill="x", ipady=6, pady=(4, 14))

        tk.Label(dalam, text="KATA SANDI", font=FONT_KECIL, anchor="w",
                 bg=WARNA["putih"], fg=WARNA["teks_redup"]).pack(fill="x")
        self.entry_sandi = EntryModern(dalam)
        self.entry_sandi.config(show="\u2022")
        self.entry_sandi.pack(fill="x", ipady=6, pady=(4, 6))

        self.tampil = tk.BooleanVar(value=False)
        tk.Checkbutton(
            dalam, text="Tampilkan kata sandi", variable=self.tampil,
            command=self.ubah_tampil, font=("Segoe UI", 9), bg=WARNA["putih"],
            fg=WARNA["teks_redup"], activebackground=WARNA["putih"],
            activeforeground=WARNA["teks"], selectcolor=WARNA["putih"], bd=0,
            highlightthickness=0, cursor="hand2").pack(anchor="w")

        self.label_galat = tk.Label(
            dalam, text=self.akun.catatan, font=("Segoe UI", 9), anchor="w",
            justify="left", wraplength=330, bg=WARNA["putih"],
            fg=VARIAN["danger"][0])
        self.label_galat.pack(fill="x", pady=(8, 8))

        self.tombol_masuk = buat_tombol_modern(dalam, "Masuk", self.proses_login,
                                               "primary")
        self.tombol_masuk.pack(fill="x", ipady=3)

        if self.akun.masih_akun_awal():
            tk.Label(isi, text=f'Akun awal: admin / {SANDI_AWAL}\n'
                               'Kata sandi wajib diganti setelah masuk.',
                     font=("Segoe UI", 9), justify="center",
                     bg=WARNA["latar"], fg=WARNA["teks_redup"]).pack(pady=(14, 0))

    def ubah_tampil(self):
        self.entry_sandi.config(show="" if self.tampil.get() else "\u2022")

    def tampilkan_galat(self, teks):
        self.label_galat.config(text=teks)

    def proses_login(self, event=None):
        if self.sisa_kunci > 0:
            return
        username = self.entry_user.get().strip()
        sandi = self.entry_sandi.get()
        if username == "" or sandi == "":
            self.tampilkan_galat("Isi nama pengguna dan kata sandi.")
            return

        pengguna = self.akun.verifikasi(username, sandi)
        if pengguna is None:
            self.gagal += 1
            self.entry_sandi.kosongkan()
            self.entry_sandi.focus_set()
            if self.gagal >= MAKS_PERCOBAAN:
                self.mulai_kunci()
            else:
                sisa = MAKS_PERCOBAAN - self.gagal
                self.tampilkan_galat(
                    f"Nama pengguna atau kata sandi salah. Sisa percobaan: {sisa}")
            return

        if pengguna["wajib_ganti"]:
            berhasil = dialog_ganti_sandi(
                self, self.akun, pengguna["username"],
                sandi_lama=sandi, wajib=True)
            if not berhasil:
                self.tampilkan_galat("Kata sandi harus diganti untuk melanjutkan.")
                self.entry_sandi.kosongkan()
                return
            pengguna = self.akun.ambil(pengguna["username"])

        self.hasil = pengguna
        self.destroy()

    # ---------- kunci sementara setelah terlalu sering salah ----------
    def mulai_kunci(self):
        self.sisa_kunci = DETIK_KUNCI
        self.tombol_masuk.config(state="disabled")
        self.hitung_mundur()

    def hitung_mundur(self):
        if self.sisa_kunci <= 0:
            self.gagal = 0
            self.tombol_masuk.config(state="normal")
            self.tampilkan_galat("")
            return
        self.tampilkan_galat(
            f"Terlalu banyak percobaan. Coba lagi dalam {self.sisa_kunci} detik.")
        self.sisa_kunci -= 1
        self.after(1000, self.hitung_mundur)


def tampilkan_login(akun):
    """Tampilkan jendela login. Kembalikan dict pengguna, atau None jika ditutup."""
    jendela = JendelaLogin(akun)
    jendela.mainloop()
    return jendela.hasil


# ======================================================================
# CLASS APLIKASI UTAMA
# ======================================================================
class AplikasiGUI:
    def __init__(self, root, pengguna, akun):
        self.root = root
        self.pengguna = pengguna       # DICT: username, nama, peran
        self.akun = akun               # objek ManajemenAkun
        self.minta_logout = False      # True kalau jendela ditutup lewat Logout
        self.root.title(f"SiLiterasi - {pengguna['nama']}")
        self.root.geometry("1200x780")
        self.root.minsize(1000, 600)
        self.root.configure(bg=WARNA["latar"])

        self.perpus = Perpustakaan()   # objek logika
        self.siapkan_gaya()
        self.siapkan_data()

        self.entries = {}              # DICT: nama field -> widget input
        self.kartu = {}                # DICT: nama kartu -> label angka

        self.buat_menu()
        self.buat_tampilan()
        self.muat_tabel()

    # ==================================================================
    # PERSIAPAN
    # ==================================================================
    def siapkan_gaya(self):
        """Atur tampilan Treeview, Combobox, dan Scrollbar lewat ttk.Style."""
        gaya = ttk.Style()
        gaya.theme_use("clam")      # tema dasar yang warnanya bisa diubah

        # Tabel
        gaya.layout("Modern.Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
        gaya.configure("Modern.Treeview", background=WARNA["putih"],
                       fieldbackground=WARNA["putih"], foreground=WARNA["teks"],
                       rowheight=38, borderwidth=0, font=FONT)
        gaya.map("Modern.Treeview",
                 background=[("selected", WARNA["pilih"])],
                 foreground=[("selected", WARNA["teks"])])
        gaya.configure("Modern.Treeview.Heading",
                       background=WARNA["heading_tabel"], foreground="#6D4C41",
                       font=FONT_TEBAL, relief="flat", borderwidth=0,
                       padding=(8, 9))
        gaya.map("Modern.Treeview.Heading",
                 background=[("active", "#E8D5C4")])

        # Scrollbar
        gaya.configure("Modern.Vertical.TScrollbar", background="#D7BFA8",
                       troughcolor=WARNA["putih"], bordercolor=WARNA["putih"],
                       arrowcolor=WARNA["teks_redup"], relief="flat")
        gaya.map("Modern.Vertical.TScrollbar",
                 background=[("active", "#B8977C")])

        # Combobox (kolom pilihan kategori)
        gaya.configure("Modern.TCombobox", fieldbackground=WARNA["putih"],
                       background=WARNA["putih"], foreground=WARNA["teks"],
                       bordercolor=WARNA["border_input"],
                       lightcolor=WARNA["putih"], darkcolor=WARNA["putih"],
                       arrowcolor=WARNA["teks_redup"], padding=(8, 7))
        gaya.map("Modern.TCombobox",
                 fieldbackground=[("readonly", WARNA["putih"])],
                 background=[("readonly", WARNA["putih"])],
                 foreground=[("readonly", WARNA["teks"])],
                 selectbackground=[("readonly", WARNA["putih"])],
                 selectforeground=[("readonly", WARNA["teks"])])
        # Daftar pilihan yang terbuka dari Combobox
        self.root.option_add("*TCombobox*Listbox.font", FONT)
        self.root.option_add("*TCombobox*Listbox.selectBackground", WARNA["pilih"])
        self.root.option_add("*TCombobox*Listbox.selectForeground", WARNA["teks"])

    def siapkan_data(self):
        """Muat data dari file JSON. Kalau belum ada, pakai data contoh."""
        if not os.path.exists(FILE_DATA):
            self.perpus.isi_data_contoh()
            self.perpus.isi_pinjaman_contoh()
            self.simpan_otomatis()
            return

        ok, pesan = self.perpus.muat_dari_file()
        if ok:
            return

        # File ada tapi rusak: amankan dulu agar tidak tertimpa, lalu mulai baru
        try:
            os.replace(FILE_DATA, FILE_DATA + ".rusak")
            catatan = "File lama diamankan sebagai data_perpustakaan.json.rusak."
        except OSError:
            catatan = "File lama tidak bisa diamankan."
        messagebox.showwarning(
            "Data tidak bisa dimuat",
            f"{pesan}\n\n{catatan}\nProgram memulai dengan data contoh.")
        self.perpus.isi_data_contoh()
        self.perpus.isi_pinjaman_contoh()
        self.simpan_otomatis()

    def simpan_otomatis(self):
        """Dipanggil setiap selesai mengubah data."""
        ok, pesan = self.perpus.simpan_ke_file()
        if not ok:
            messagebox.showwarning("Gagal menyimpan", pesan)

    # ==================================================================
    # BAGIAN TAMPILAN
    # ==================================================================
    def buat_menu(self):
        """Menu File: ekspor CSV dan keluar."""
        bar_menu = tk.Menu(self.root)
        menu_file = tk.Menu(bar_menu, tearoff=0)

        # LIST of TUPLE: (teks menu, fungsi yang dipanggil)
        daftar_menu = [
            ("Ekspor Daftar Buku (CSV)...", self.aksi_ekspor_buku),
            ("Ekspor Riwayat (CSV)...", self.aksi_ekspor_riwayat),
        ]
        for teks, perintah in daftar_menu:
            menu_file.add_command(label=teks, command=perintah)
        menu_file.add_separator()
        menu_file.add_command(label="Keluar", command=self.root.destroy)

        bar_menu.add_cascade(label="File", menu=menu_file)

        menu_akun = tk.Menu(bar_menu, tearoff=0)
        menu_akun.add_command(label="Ganti Kata Sandi...",
                              command=self.aksi_ganti_sandi)
        if self.pengguna["peran"] == "admin":
            menu_akun.add_command(label="Kelola Pengguna...",
                                  command=self.aksi_kelola_pengguna)
        menu_akun.add_separator()
        menu_akun.add_command(label="Logout", command=self.aksi_logout)
        bar_menu.add_cascade(label="Akun", menu=menu_akun)
        self.root.config(menu=bar_menu)

    def buat_tampilan(self):
        """Rakit: header -> (kartu ringkasan, panel kiri + panel kanan) -> status."""
        self.buat_header().pack(fill="x")

        # Status bar dipasang SEBELUM isi, supaya selalu terlihat di bawah
        status = tk.Frame(self.root, bg=WARNA["putih"],
                          highlightbackground=WARNA["garis"], highlightthickness=1)
        status.pack(side="bottom", fill="x")
        self.label_status = tk.Label(status, text="", font=FONT, anchor="e",
                                     bg=WARNA["putih"], fg=WARNA["teks_redup"])
        self.label_status.pack(side="right", padx=12, pady=4)

        isi = tk.Frame(self.root, bg=WARNA["latar"])
        isi.pack(fill="both", expand=True, padx=20, pady=16)

        self.buat_kartu_ringkasan(isi).pack(fill="x")

        bawah = tk.Frame(isi, bg=WARNA["latar"])
        bawah.pack(fill="both", expand=True, pady=(14, 0))
        self.buat_panel_kiri(bawah).pack(side="left", fill="y")
        self.buat_panel_kanan(bawah).pack(side="left", fill="both", expand=True,
                                          padx=(14, 0))

    # ---------- Komponen kecil (dipakai berulang) ----------
    def buat_tombol(self, induk, teks, perintah, varian="biasa"):
        """Buat satu tombol. varian menentukan warna (lihat dict VARIAN)."""
        return buat_tombol_modern(induk, teks, perintah, varian)

    def buat_baris_tombol(self, induk, daftar_tombol):
        """Susun beberapa tombol sejajar sama lebar. Tiap item: (teks, fungsi, varian)."""
        baris = tk.Frame(induk, bg=WARNA["putih"])
        for kolom, (teks, perintah, varian) in enumerate(daftar_tombol):
            tombol = self.buat_tombol(baris, teks, perintah, varian)
            tombol.grid(row=0, column=kolom, sticky="ew",
                        padx=(0 if kolom == 0 else 8, 0))
            baris.columnconfigure(kolom, weight=1, uniform="tombol")
        return baris

    def buat_label_kecil(self, induk, teks):
        return tk.Label(induk, text=teks, font=FONT_KECIL, anchor="w",
                        bg=WARNA["putih"], fg=WARNA["teks_redup"])

    # ---------- Header ----------
    def buat_header(self):
        header = tk.Frame(self.root, bg=WARNA["header"])

        teks = tk.Frame(header, bg=WARNA["header"])
        teks.pack(side="left", padx=24, pady=12)
        tk.Label(teks, text="SiLiterasi", font=FONT_JUDUL_APP,
                 bg=WARNA["header"], fg="white", anchor="w").pack(fill="x")
        tk.Label(teks, text="Kelola koleksi buku dan peminjaman", font=FONT,
                 bg=WARNA["header"], fg=WARNA["header_sub"],
                 anchor="w").pack(fill="x")

        # LIST of TUPLE: (teks tombol, fungsi, varian warna)
        # (tombol yang dipasang pertama berada paling kanan)
        daftar_tombol = [
            ("Logout", self.aksi_logout, "header"),
            ("Statistik", self.tampil_statistik, "header"),
            ("Sedang Dipinjam", self.tampil_peminjaman_aktif, "header"),
            ("Riwayat", self.tampil_riwayat, "header"),
        ]
        for teks_tombol, perintah, varian in daftar_tombol:
            self.buat_tombol(header, teks_tombol, perintah, varian).pack(
                side="right", padx=(0, 8) if teks_tombol != "Logout" else (0, 24))

        peran = self.pengguna["peran"].capitalize()
        tk.Label(header, text=f"{self.pengguna['nama']}  \u00b7  {peran}",
                 font=FONT, bg=WARNA["header"], fg=WARNA["header_sub"]).pack(
            side="right", padx=(0, 16))
        return header

    # ---------- Kartu ringkasan ----------
    def buat_kartu_ringkasan(self, induk):
        """Empat kartu angka di atas tabel. Angkanya diisi di muat_tabel()."""
        baris = tk.Frame(induk, bg=WARNA["latar"])

        # LIST of TUPLE: (kunci, keterangan, warna aksen di sisi kiri)
        daftar_kartu = [
            ("judul", "Total judul", "#8B5A3C"),
            ("stok", "Total stok", "#6B8E5A"),
            ("dipinjam", "Sedang dipinjam", "#D98BA0"),
            ("terlambat", "Terlambat", "#B3443F"),
        ]
        for kolom, (kunci, keterangan, aksen) in enumerate(daftar_kartu):
            kartu = tk.Frame(baris, bg=WARNA["putih"],
                             highlightbackground=WARNA["garis"],
                             highlightthickness=1)
            kartu.grid(row=0, column=kolom, sticky="nsew",
                       padx=(0 if kolom == 0 else 14, 0))
            baris.columnconfigure(kolom, weight=1, uniform="kartu")

            tk.Frame(kartu, bg=aksen, width=5).pack(side="left", fill="y")
            dalam = tk.Frame(kartu, bg=WARNA["putih"])
            dalam.pack(side="left", fill="both", expand=True, padx=14, pady=8)

            angka = tk.Label(dalam, text="0", font=FONT_ANGKA, anchor="w",
                             bg=WARNA["putih"], fg=WARNA["teks"])
            angka.pack(fill="x")
            tk.Label(dalam, text=keterangan, font=("Segoe UI", 9), anchor="w",
                     bg=WARNA["putih"], fg=WARNA["teks_redup"]).pack(fill="x")

            self.kartu[kunci] = angka
        return baris

    # ---------- Panel kiri: form ----------
    def buat_panel_kiri(self, induk):
        """Panel form. Dibungkus PanelGulir: kalau jendela terlalu pendek,
        panel bisa digulir sehingga isinya tidak pernah terpotong."""
        gulir = PanelGulir(induk, 380)

        panel = tk.Frame(gulir.isi, bg=WARNA["putih"],
                         highlightbackground=WARNA["garis"], highlightthickness=1)
        panel.pack(fill="x", padx=(0, 2), pady=(0, 2))
        dalam = tk.Frame(panel, bg=WARNA["putih"])
        dalam.pack(fill="x", padx=18, pady=16)

        tk.Label(dalam, text="Data Buku", font=FONT_JUDUL_BAGIAN, anchor="w",
                 bg=WARNA["putih"], fg=WARNA["teks"]).pack(fill="x")
        self.buat_form(dalam).pack(fill="x", pady=(4, 0))

        self.buat_baris_tombol(dalam, [
            ("Tambah", self.aksi_tambah, "success"),
            ("Ubah", self.aksi_ubah, "warning"),
            ("Hapus", self.aksi_hapus, "danger"),
        ]).pack(fill="x", pady=(12, 8))
        self.buat_baris_tombol(dalam, [
            ("Bersihkan Form", self.bersihkan_form, "biasa"),
        ]).pack(fill="x")

        tk.Frame(dalam, bg=WARNA["garis"], height=1).pack(fill="x", pady=14)

        tk.Label(dalam, text="Peminjaman", font=FONT_JUDUL_BAGIAN, anchor="w",
                 bg=WARNA["putih"], fg=WARNA["teks"]).pack(fill="x")
        self.buat_label_kecil(dalam, "NAMA PEMINJAM").pack(fill="x", pady=(8, 2))
        self.entry_peminjam = EntryModern(dalam, "nama orang yang meminjam")
        self.entry_peminjam.pack(fill="x", ipady=6)
        # Autocomplete: Listbox saran memakai panel gulir sebagai induknya
        self.pelengkap = PelengkapNama(self.entry_peminjam, gulir.isi,
                                       self.saran_nama)

        self.buat_baris_tombol(dalam, [
            ("Pinjam", self.aksi_pinjam, "primary"),
            ("Kembalikan", self.aksi_kembalikan, "teal"),
        ]).pack(fill="x", pady=(10, 0))
        return gulir

    def buat_form(self, induk):
        """Form input: label kecil di atas, kolom input di bawahnya."""
        grid = tk.Frame(induk, bg=WARNA["putih"])
        grid.columnconfigure(0, weight=1, uniform="form")
        grid.columnconfigure(1, weight=1, uniform="form")

        # LIST of TUPLE: (teks label, nama field, baris, kolom, lebar kolom, placeholder)
        # Dibuat 4 baris supaya form tidak terlalu tinggi.
        daftar_field = [
            ("ID", "id", 0, 0, 1, "contoh: B001"),
            ("Tahun", "tahun", 0, 1, 1, "contoh: 2020"),
            ("Judul", "judul", 1, 0, 2, "judul buku"),
            ("Penulis", "penulis", 2, 0, 2, "nama penulis"),
            ("Kategori", "kategori", 3, 0, 1, ""),
            ("Stok", "stok", 3, 1, 1, "jumlah"),
        ]

        # LOOP: satu putaran = satu pasang label + input.
        # Tiap pasang memakai 2 baris grid: label di baris*2, input di baris*2+1
        for teks, nama, baris, kolom, lebar, petunjuk in daftar_field:
            if nama == "kategori":
                widget = ttk.Combobox(grid, values=KATEGORI, state="readonly",
                                      style="Modern.TCombobox", font=FONT)
                widget.current(0)
            else:
                widget = EntryModern(grid, petunjuk)

            # Kolom kiri (yang selebar 1) diberi jarak 10 px ke kolom kanan
            jarak = (0, 10) if (kolom == 0 and lebar == 1) else (0, 0)
            self.buat_label_kecil(grid, teks.upper()).grid(
                row=baris * 2, column=kolom, columnspan=lebar, sticky="ew",
                pady=(8, 2), padx=jarak)
            widget.grid(row=baris * 2 + 1, column=kolom, columnspan=lebar,
                        sticky="ew", padx=jarak, ipady=6)
            self.entries[nama] = widget
        return grid

    def saran_nama(self):
        """Semua nama yang pernah tercatat di riwayat (untuk autocomplete)."""
        nama_unik = set()                      # SET: tiap nama hanya sekali
        for aksi, id_buku, nama, waktu in self.perpus.riwayat:
            nama_unik.add(nama)
        return sorted(nama_unik)

    # ---------- Panel kanan: pencarian + tabel ----------
    def buat_panel_kanan(self, induk):
        panel = tk.Frame(induk, bg=WARNA["putih"],
                         highlightbackground=WARNA["garis"], highlightthickness=1)
        dalam = tk.Frame(panel, bg=WARNA["putih"])
        dalam.pack(fill="both", expand=True, padx=14, pady=14)

        # Baris pencarian
        baris = tk.Frame(dalam, bg=WARNA["putih"])
        baris.pack(fill="x", pady=(0, 10))
        self.entry_cari = EntryModern(
            baris, "Cari judul atau penulis, lalu tekan Enter")
        self.entry_cari.pack(side="left", fill="x", expand=True, ipady=6)
        self.entry_cari.bind("<Return>", lambda event: self.aksi_cari())   # tombol Enter
        self.buat_tombol(baris, "Cari", self.aksi_cari, "primary").pack(
            side="left", padx=(8, 0))
        self.buat_tombol(baris, "Tampilkan Semua", self.aksi_tampil_semua,
                         "biasa").pack(side="left", padx=(8, 0))

        # Tabel daftar buku (klik judul kolom untuk mengurutkan)
        self.tabel = TabelModern(
            dalam,
            ("ID", "Judul", "Penulis", "Tahun", "Kategori", "Stok", "Status"),
            (80, 300, 200, 80, 110, 70, 110), kolom_melebar=1)
        self.tabel.pack(fill="both", expand=True)
        self.tabel.saat_pilih = self.pilih_baris    # baris dipilih -> isi form
        return panel

    # ==================================================================
    # FUNGSI BANTU
    # ==================================================================
    def ambil_form(self):
        """Baca semua isi form, kembalikan sebagai dict {nama_field: teks}."""
        data = {}
        for nama, widget in self.entries.items():
            data[nama] = widget.get()
        return data

    def bersihkan_form(self):
        """Kosongkan form dan lepaskan pilihan baris di tabel."""
        self.entries["id"].kunci(False)         # ID bisa diketik lagi
        for nama, widget in self.entries.items():
            if nama == "kategori":
                widget.current(0)
            else:
                widget.kosongkan()
        self.entry_peminjam.kosongkan()
        self.tabel.lepas_pilihan()

    def tampilkan_hasil(self, ok, pesan):
        """Tampilkan pesan dari Perpustakaan lewat kotak dialog.
        Mengembalikan ok supaya bisa dipakai di if."""
        if ok:
            messagebox.showinfo("Berhasil", pesan, parent=self.root)
        else:
            messagebox.showwarning("Gagal", pesan, parent=self.root)
        return ok

    def status_buku(self, buku):
        """Status stok: Habis / Terbatas (sisa 1) / Tersedia."""
        if buku.stok == 0:
            return "Habis"
        elif buku.stok == 1:
            return "Terbatas"
        return "Tersedia"

    def muat_tabel(self, daftar=None):
        """Isi ulang tabel utama dan kartu ringkasan. daftar=None = semua buku."""
        if daftar is None:
            daftar = self.perpus.semua_buku()

        baris_data = []
        for buku in daftar:
            # info() = tuple 6 nilai; tambah status di ujungnya
            baris_data.append(buku.info() + (self.status_buku(buku),))
        self.tabel.isi(baris_data, kolom_status=6)

        # Hitung pinjaman yang sedang berjalan dan yang sudah terlambat
        pinjaman = self.perpus.daftar_pinjaman_detail()
        terlambat = 0
        for baris in pinjaman:
            if baris[5] > 0:        # indeks 5 = hari terlambat
                terlambat += 1

        self.kartu["judul"].config(text=str(len(self.perpus.daftar_buku)))
        self.kartu["stok"].config(text=str(self.perpus.total_stok()))
        self.kartu["dipinjam"].config(text=str(len(pinjaman)))
        self.kartu["terlambat"].config(text=str(terlambat))

        self.label_status.config(
            text=f"Ditampilkan: {len(daftar)} dari "
                 f"{len(self.perpus.daftar_buku)} judul")

    def pilih_id(self, id_buku):
        """Pilih baris yang ID-nya cocok (dipakai setelah pinjam/kembali).
        Kembalikan True jika barisnya ketemu, False jika tidak tampil di tabel."""
        return self.tabel.pilih_berdasarkan(0, id_buku)

    def pilih_baris(self):
        """Saat baris dipilih: isi form dengan data buku tersebut."""
        baris = self.tabel.baris_terpilih()
        if baris is None:
            return

        buku = self.perpus.ambil_buku(str(baris[0]))
        if buku is None:
            return

        self.isi_form_dari_buku(buku)

    def isi_form_dari_buku(self, buku):
        """Isi semua kolom form dengan data satu buku."""
        # ID dikunci (read-only) supaya tidak berubah saat mengedit
        self.entries["id"].isi(buku.id_buku)
        self.entries["id"].kunci(True)

        isian = [("judul", buku.judul), ("penulis", buku.penulis),
                 ("tahun", buku.tahun), ("stok", buku.stok)]
        for nama, nilai in isian:
            self.entries[nama].isi(nilai)

        self.entries["kategori"].set(buku.kategori)

    # ---------- Jendela dialog ----------
    def buat_dialog(self, judul, lebar, tinggi):
        """Buat jendela kecil (Toplevel) di dekat jendela utama."""
        jendela = tk.Toplevel(self.root)
        jendela.title(judul)
        jendela.configure(bg=WARNA["latar"])
        x = self.root.winfo_rootx() + 60
        y = self.root.winfo_rooty() + 80
        jendela.geometry(f"{lebar}x{tinggi}+{x}+{y}")
        jendela.transient(self.root)
        return jendela

    def tunggu_dialog(self, jendela):
        """Tahan program sampai dialog ditutup (seperti dialog.exec() di Qt)."""
        try:
            jendela.grab_set()       # kunci jendela utama selama dialog terbuka
        except tk.TclError:
            pass
        jendela.wait_window()

    def tampilkan_tabel_dialog(self, judul, kolom, daftar_baris, lebar_kolom,
                               kolom_status=None, saat_klik=None):
        """Jendela kecil berisi tabel (dipakai Riwayat, Sedang Dipinjam, Statistik).
        Kalau saat_klik diisi (sebuah fungsi), baris yang diklik dikirim ke fungsi
        itu sebagai list teks, lalu jendela ditutup."""
        if len(daftar_baris) == 0:
            messagebox.showinfo(judul, "Belum ada data.", parent=self.root)
            return

        lebar = sum(lebar_kolom) + 60
        dialog = self.buat_dialog(judul, lebar, 440)

        isi = tk.Frame(dialog, bg=WARNA["latar"])
        isi.pack(fill="both", expand=True, padx=16, pady=16)

        tk.Label(isi, text=judul, font=FONT_JUDUL_BAGIAN, anchor="w",
                 bg=WARNA["latar"], fg=WARNA["teks"]).pack(fill="x")
        if saat_klik is not None:
            tk.Label(isi, text="Klik sebuah baris untuk mengisi form di jendela utama.",
                     font=("Segoe UI", 9), anchor="w", bg=WARNA["latar"],
                     fg=WARNA["teks_redup"]).pack(fill="x")

        # Tombol Tutup dipasang DULU di bawah, supaya tidak terpotong kalau jendela pendek
        self.buat_tombol(isi, "Tutup", dialog.destroy, "primary").pack(
            side="bottom", anchor="e")

        bingkai = tk.Frame(isi, bg=WARNA["putih"],
                           highlightbackground=WARNA["garis"], highlightthickness=1)
        bingkai.pack(fill="both", expand=True, pady=(10, 10))
        tabel = TabelModern(bingkai, kolom, lebar_kolom,
                            kolom_melebar=len(kolom) - 1)
        tabel.pack(fill="both", expand=True)
        tabel.isi(daftar_baris, kolom_status=kolom_status)

        if saat_klik is not None:
            def baris_diklik(nilai):
                saat_klik(nilai)
                dialog.destroy()

            tabel.pasang_klik(baris_diklik)

        self.tunggu_dialog(dialog)

    def pilih_dari_daftar(self, judul, pesan, daftar):
        """Kotak kecil untuk memilih satu nama dari daftar (seperti QInputDialog).
        Kembalikan nama yang dipilih, atau None jika dibatalkan."""
        dialog = self.buat_dialog(judul, 380, 190)
        isi = tk.Frame(dialog, bg=WARNA["latar"])
        isi.pack(fill="both", expand=True, padx=16, pady=16)

        tk.Label(isi, text=pesan, font=FONT, anchor="w", justify="left",
                 bg=WARNA["latar"], fg=WARNA["teks"]).pack(fill="x")
        pilihan = ttk.Combobox(isi, values=daftar, state="readonly",
                               style="Modern.TCombobox", font=FONT)
        pilihan.current(0)
        pilihan.pack(fill="x", pady=12, ipady=2)

        hasil = {"nama": None}

        def oke():
            hasil["nama"] = pilihan.get()
            dialog.destroy()

        baris = tk.Frame(isi, bg=WARNA["latar"])
        baris.pack(fill="x")
        self.buat_tombol(baris, "Batal", dialog.destroy, "biasa").pack(side="right")
        self.buat_tombol(baris, "OK", oke, "primary").pack(side="right", padx=8)

        self.tunggu_dialog(dialog)
        return hasil["nama"]

    # ==================================================================
    # AKUN: logout, ganti kata sandi, kelola pengguna
    # ==================================================================
    def aksi_logout(self):
        if messagebox.askyesno("Logout", "Keluar dari akun ini?",
                               parent=self.root):
            self.minta_logout = True
            self.root.destroy()

    def aksi_ganti_sandi(self):
        berhasil = dialog_ganti_sandi(self.root, self.akun,
                                      self.pengguna["username"])
        if berhasil:
            messagebox.showinfo("Berhasil", "Kata sandi sudah diganti.",
                                parent=self.root)

    def aksi_kelola_pengguna(self):
        """Jendela khusus admin: lihat, tambah, dan hapus akun."""
        dialog = self.buat_dialog("Kelola Pengguna", 640, 650)
        isi = tk.Frame(dialog, bg=WARNA["latar"])
        isi.pack(fill="both", expand=True, padx=16, pady=16)

        tk.Label(isi, text="Kelola Pengguna", font=FONT_JUDUL_BAGIAN, anchor="w",
                 bg=WARNA["latar"], fg=WARNA["teks"]).pack(fill="x")
        petunjuk = "Klik sebuah baris untuk memilih akun yang akan dihapus."
        label_pilih = tk.Label(isi, text=petunjuk, font=("Segoe UI", 9),
                               anchor="w", bg=WARNA["latar"],
                               fg=WARNA["teks_redup"])
        label_pilih.pack(fill="x")

        # Tombol Tutup dipasang DULU di bawah, supaya tidak terpotong
        self.buat_tombol(isi, "Tutup", dialog.destroy, "biasa").pack(
            side="bottom", anchor="e")

        bingkai = tk.Frame(isi, bg=WARNA["putih"],
                           highlightbackground=WARNA["garis"], highlightthickness=1)
        bingkai.pack(fill="x", pady=(10, 12))
        tabel = TabelModern(bingkai, ("Username", "Nama", "Peran"),
                            (160, 260, 100), kolom_melebar=1, tinggi=5)
        tabel.pack(fill="x")
        terpilih = {"username": None}

        def segarkan():
            tabel.isi(self.akun.daftar_baris())
            terpilih["username"] = None
            label_pilih.config(text=petunjuk)

        def saat_baris_diklik(nilai):
            terpilih["username"] = nilai[0]
            label_pilih.config(text=f"Akun terpilih: {nilai[0]}")

        tabel.pasang_klik(saat_baris_diklik)
        segarkan()

        # ---------- form tambah akun ----------
        form = tk.Frame(isi, bg=WARNA["putih"],
                        highlightbackground=WARNA["garis"], highlightthickness=1)
        form.pack(fill="x")
        dalam = tk.Frame(form, bg=WARNA["putih"])
        dalam.pack(fill="x", padx=14, pady=12)
        tk.Label(dalam, text="Tambah akun baru", font=FONT_TEBAL, anchor="w",
                 bg=WARNA["putih"], fg=WARNA["teks"]).pack(fill="x", pady=(0, 4))

        grid = tk.Frame(dalam, bg=WARNA["putih"])
        grid.pack(fill="x")
        grid.columnconfigure(0, weight=1, uniform="f")
        grid.columnconfigure(1, weight=1, uniform="f")

        entry_user = EntryModern(grid, "huruf kecil/angka, 3-20")
        entry_nama = EntryModern(grid, "nama yang ditampilkan")
        entry_sandi = EntryModern(grid)
        entry_sandi.config(show="\u2022")
        pilih_peran = ttk.Combobox(grid, values=PERAN, state="readonly",
                                   style="Modern.TCombobox", font=FONT)
        pilih_peran.current(1)          # bawaan: petugas

        # LIST of TUPLE: (teks label, widget, baris, kolom)
        susunan = [
            ("USERNAME", entry_user, 0, 0),
            ("NAMA LENGKAP", entry_nama, 0, 1),
            (f"KATA SANDI SEMENTARA (MIN. {MIN_SANDI})", entry_sandi, 2, 0),
            ("PERAN", pilih_peran, 2, 1),
        ]
        for teks_label, widget, baris, kolom in susunan:
            padx = (0, 0) if kolom == 0 else (10, 0)
            self.buat_label_kecil(grid, teks_label).grid(
                row=baris, column=kolom, sticky="w", padx=padx, pady=(8, 3))
            widget.grid(row=baris + 1, column=kolom, sticky="ew", padx=padx,
                        ipady=6 if widget is not pilih_peran else 2)

        def tambah():
            ok, pesan = self.akun.buat_akun(
                entry_user.get(), entry_nama.get(), entry_sandi.get(),
                pilih_peran.get())
            if not ok:
                messagebox.showwarning("Gagal", pesan, parent=dialog)
                return
            messagebox.showinfo(
                "Berhasil",
                pesan + "\nPengguna baru diminta mengganti kata sandi "
                        "saat masuk pertama kali.", parent=dialog)
            for entry in (entry_user, entry_nama, entry_sandi):
                entry.kosongkan()
            segarkan()

        def hapus():
            username = terpilih["username"]
            if username is None:
                messagebox.showwarning("Gagal", "Pilih akun di tabel dulu.",
                                       parent=dialog)
                return
            jawaban = messagebox.askyesno(
                "Konfirmasi", f"Yakin hapus akun {username}?",
                icon="warning", default="no", parent=dialog)
            if not jawaban:
                return
            ok, pesan = self.akun.hapus_akun(username, self.pengguna["username"])
            if not ok:
                messagebox.showwarning("Gagal", pesan, parent=dialog)
                return
            segarkan()

        self.buat_baris_tombol(dalam, [
            ("Tambah Akun", tambah, "success"),
            ("Hapus Terpilih", hapus, "danger"),
        ]).pack(fill="x", pady=(16, 0))

        # Ukuran jendela mengikuti isinya, supaya tombol tidak terpotong
        # walau skala tampilan Windows (DPI) besar
        dialog.update_idletasks()
        dialog.geometry(f"{max(640, dialog.winfo_reqwidth())}x{dialog.winfo_reqheight()}")

        self.tunggu_dialog(dialog)

    # ==================================================================
    # AKSI TOMBOL
    # ==================================================================
    def aksi_tambah(self):
        d = self.ambil_form()
        ok, pesan = self.perpus.tambah_buku(
            d["id"], d["judul"], d["penulis"],
            d["tahun"], d["kategori"], d["stok"])
        if self.tampilkan_hasil(ok, pesan):
            self.simpan_otomatis()
            self.muat_tabel()
            self.bersihkan_form()

    def aksi_ubah(self):
        d = self.ambil_form()
        ok, pesan = self.perpus.ubah_buku(
            d["id"], d["judul"], d["penulis"],
            d["tahun"], d["kategori"], d["stok"])
        if self.tampilkan_hasil(ok, pesan):
            self.simpan_otomatis()
            self.muat_tabel()
            self.bersihkan_form()

    def aksi_hapus(self):
        id_buku = self.entries["id"].get().strip()
        if id_buku == "":
            messagebox.showwarning("Gagal", "Pilih buku di tabel dulu.",
                                   parent=self.root)
            return

        jawaban = messagebox.askyesno(
            "Konfirmasi", f"Yakin hapus buku {id_buku}?",
            icon="warning", default="no", parent=self.root)
        if not jawaban:
            return

        ok, pesan = self.perpus.hapus_buku(id_buku)
        if self.tampilkan_hasil(ok, pesan):
            self.simpan_otomatis()
            self.muat_tabel()
            self.bersihkan_form()

    def aksi_cari(self):
        kata_kunci = self.entry_cari.get().strip()
        if kata_kunci == "":
            self.muat_tabel()
            return

        hasil = self.perpus.cari_buku(kata_kunci)
        self.muat_tabel(hasil)
        if len(hasil) == 0:
            messagebox.showinfo("Cari", "Tidak ada buku yang cocok.",
                                parent=self.root)

    def aksi_tampil_semua(self):
        self.entry_cari.kosongkan()
        self.muat_tabel()

    def aksi_pinjam(self):
        id_buku = self.entries["id"].get().strip()
        nama = self.entry_peminjam.get()
        ok, pesan = self.perpus.pinjam_buku(id_buku, nama)
        if self.tampilkan_hasil(ok, pesan):
            self.simpan_otomatis()
            self.muat_tabel()
            self.entry_peminjam.kosongkan()
            self.pilih_id(id_buku)   # tetap terpilih, stok di form ikut diperbarui

    def aksi_kembalikan(self):
        id_buku = self.entries["id"].get().strip()
        nama = self.entry_peminjam.get().strip()
        if nama == "":
            # Nama dikosongkan: cari sendiri siapa yang meminjam buku ini
            nama = self.tentukan_peminjam(id_buku)
            if nama is None:
                return
            self.entry_peminjam.isi(nama)
        ok, pesan = self.perpus.kembalikan_buku(id_buku, nama)
        if self.tampilkan_hasil(ok, pesan):
            self.simpan_otomatis()
            self.muat_tabel()
            self.entry_peminjam.kosongkan()
            self.pilih_id(id_buku)

    def peminjam_buku(self, id_buku):
        """List nama (tanpa duplikat) yang SEDANG meminjam buku ini."""
        daftar_nama = []
        for (id_catat, judul, nama, tgl, tempo, hari, denda) in \
                self.perpus.daftar_pinjaman_detail():
            if id_catat == id_buku and nama not in daftar_nama:
                daftar_nama.append(nama)
        return daftar_nama

    def tentukan_peminjam(self, id_buku):
        """
        Cari tahu siapa yang mengembalikan buku ini saat kolom nama kosong.
        - belum pilih buku        -> peringatan, kembalikan None
        - tidak sedang dipinjam   -> peringatan, kembalikan None
        - dipinjam 1 orang        -> langsung pakai namanya
        - dipinjam beberapa orang -> tanya lewat kotak pilihan (None jika dibatalkan)
        """
        if id_buku == "":
            messagebox.showwarning("Gagal", "Pilih buku di tabel dulu.",
                                   parent=self.root)
            return None

        daftar_nama = self.peminjam_buku(id_buku)
        if len(daftar_nama) == 0:
            messagebox.showwarning(
                "Gagal", "Buku ini tidak sedang dipinjam siapa pun.",
                parent=self.root)
            return None
        if len(daftar_nama) == 1:
            return daftar_nama[0]

        return self.pilih_dari_daftar(
            "Pilih peminjam",
            f"Buku {id_buku} sedang dipinjam beberapa orang.\n"
            "Siapa yang mengembalikan?",
            daftar_nama)

    def isi_dari_pinjaman(self, nilai):
        """
        Dipanggil saat baris di jendela 'Sedang Dipinjam' diklik.
        nilai = isi baris: nilai[0] = ID buku, nilai[2] = nama peminjam.
        Hasilnya: buku terpilih di tabel utama, form terisi, nama peminjam terisi.
        """
        id_buku = nilai[0]
        nama = nilai[2]
        buku = self.perpus.ambil_buku(id_buku)
        if buku is None:
            return

        # Bukunya mungkin tidak tampil di tabel utama (sedang dicari/disaring)
        if not self.pilih_id(id_buku):
            self.aksi_tampil_semua()
            self.pilih_id(id_buku)

        self.isi_form_dari_buku(buku)       # pastikan form terisi
        self.entry_peminjam.isi(nama)

    def tampil_riwayat(self):
        daftar_baris = []
        # enumerate(..., start=1) memberi nomor urut mulai dari 1
        for no, (aksi, id_buku, nama, waktu) in enumerate(self.perpus.riwayat, start=1):
            daftar_baris.append((no, waktu, aksi, id_buku, nama))
        self.tampilkan_tabel_dialog(
            "Riwayat Peminjaman",
            ("No", "Waktu", "Aksi", "ID Buku", "Nama"),
            daftar_baris, (60, 160, 90, 90, 190))

    def tampil_peminjaman_aktif(self):
        """Siapa meminjam apa, jatuh tempo, dan denda yang sedang berjalan."""
        daftar_baris = []
        for (id_buku, judul, nama, tgl, tempo, hari, denda) in \
                self.perpus.daftar_pinjaman_detail():
            if hari > 0:
                status = "Terlambat"
            else:
                status = "Aman"
            daftar_baris.append((id_buku, judul, nama, tgl, tempo,
                                 hari, denda, status))
        self.tampilkan_tabel_dialog(
            "Sedang Dipinjam",
            ("ID Buku", "Judul", "Peminjam", "Tgl Pinjam", "Jatuh Tempo",
             "Terlambat (hari)", "Denda (Rp)", "Status"),
            daftar_baris, (80, 200, 110, 150, 120, 150, 120, 100),
            kolom_status=7, saat_klik=self.isi_dari_pinjaman)

    def tampil_statistik(self):
        """Ringkasan per kategori: jumlah judul, total stok, dan grafik batang teks."""
        statistik = self.perpus.statistik_kategori()   # {kategori: (judul, stok)}
        daftar_baris = []
        total_judul = 0
        total_stok = 0
        for kategori, (jumlah_judul, stok) in statistik.items():
            total_judul += jumlah_judul
            total_stok += stok
            daftar_baris.append((kategori, jumlah_judul, stok, "\u2588" * stok))
        daftar_baris.append(("TOTAL", total_judul, total_stok, ""))
        self.tampilkan_tabel_dialog(
            "Statistik Kategori",
            ("Kategori", "Jumlah Judul", "Total Stok", "Grafik Stok"),
            daftar_baris, (120, 150, 120, 280))

    # ---------- Ekspor CSV ----------
    def minta_nama_file_csv(self, judul, nama_awal):
        """Dialog 'Simpan sebagai'. Kembalikan nama file, atau '' jika dibatalkan."""
        return filedialog.asksaveasfilename(
            parent=self.root, title=judul, initialfile=nama_awal,
            defaultextension=".csv", filetypes=[("File CSV", "*.csv")])

    def aksi_ekspor_buku(self):
        nama_file = self.minta_nama_file_csv("Ekspor daftar buku", "daftar_buku.csv")
        if nama_file == "":
            return
        ok, pesan = self.perpus.ekspor_buku_csv(nama_file)
        self.tampilkan_hasil(ok, pesan)

    def aksi_ekspor_riwayat(self):
        nama_file = self.minta_nama_file_csv("Ekspor riwayat", "riwayat.csv")
        if nama_file == "":
            return
        ok, pesan = self.perpus.ekspor_riwayat_csv(nama_file)
        self.tampilkan_hasil(ok, pesan)


# ======================================================================
# Program utama
# ======================================================================
def main():
    if sys.platform == "win32":
        try:
            # Supaya tulisan tajam di layar beresolusi tinggi (Windows)
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (ImportError, AttributeError, OSError):
            pass

    akun = ManajemenAkun()
    while True:
        pengguna = tampilkan_login(akun)
        if pengguna is None:          # jendela login ditutup -> keluar program
            break

        root = tk.Tk()
        aplikasi = AplikasiGUI(root, pengguna, akun)
        root.mainloop()
        if not aplikasi.minta_logout:  # jendela ditutup biasa -> keluar program
            break
        # Logout -> ulangi: tampilkan login lagi


if __name__ == "__main__":
    main()
