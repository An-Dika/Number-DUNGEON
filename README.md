# Dungeon of Numbers

**Dungeon of Numbers** adalah game edukasi 2D bergenre **Turn-Based Math RPG** yang dibangun menggunakan **Python** dan **Pygame**. Pemain memilih karakter pahlawan (*hero*) lalu menaklukkan 5 area dungeon dengan cara menjawab soal matematika untuk melancarkan serangan terhadap monster.

---

## Fitur Utama

- **Sistem Akun & Penyimpanan Progres (`CSV`)**
  - Registrasi (Sign Up) dan masuk (Login) dengan validasi username (3–20 karakter) dan password (minimal 6 karakter).
  - Password diamankan dengan hash **PBKDF2-HMAC-SHA256** + *salt* acak 16-byte di `accounts.csv`.
  - Progres permainan (`level`, `score`, `hp`) tersimpan otomatis ke `accounts.csv`.
- **Main Menu & Kustomisasi Hero**
  - Pilihan avatar profil (*Cowok* / *Cewek*).
  - 4 pilihan hero: **KNIGHT** (`hero1`), **RANGER** (`hero2`), **MAGE** (`hero3`), dan **PALADIN** (`hero4`).
  - Pengubahan nama tampilan pemain.
- **5 Area Level & 19 Monster**
  - **Level 1** — *Area 1: Greenwood Forest* (Penjumlahan)
  - **Level 2** — *Area 2: Whispering Woods* (Pengurangan & operasi campuran sederhana)
  - **Level 3** — *Area 3: Ruined Citadel* (Perkalian & operasi campuran)
  - **Level 4** — *Area 4: Volcanic Pass* (Pembagian & operasi campuran)
  - **Level 5** — *Area 5: Boss Arena* (Pangkat, kurung, & operasi campuran tingkat lanjut melawan **Infernal Dragon Boss**)
- **Sistem Kombat & Toko Dalam Pertarungan**
  - **ATTACK**: Membuka modal soal matematika pilihan ganda (`A–D`). Jawaban benar menghasilkan *damage* sesuai nilai kunci jawaban (minimal 10 DMG); jawaban salah membuat serangan meleset dan monster membalas (Boss menyerang 1,5x lebih keras saat jawaban salah).
  - **POTION**: Memulihkan `+50 HP` (maksimal hingga `hp_max`).
  - **ARMOR (`35G`)**: Menambah `+3 DEF` untuk mengurangi serangan musuh.
  - **BUY POTION (`30G`)**: Membeli 1 Potion tambahan menggunakan Gold.
- **Audio & Efek Visual**
  - Dukungan musik latar (*backsound*) melalui `pygame.mixer.music`.
  - Animasi sprite (*bobbing*, *lunge*, *shake*), efek tebasan (*slash*), angka *damage* melayang (*floating numbers*), serta layar *Game Over*, *Level Clear*, dan *Victory*.

---

## Struktur Proyek

```text
Dungeon Of Numbers/
├── implementasi.py            # Entry point utama + dokumentasi penjelasan & kode program
├── README.md                  # Dokumentasi proyek
├── accounts.csv               # Data akun dan progres pemain (level, score, hp)
├── activities.csv             # Riwayat skor / aktivitas permainan
├── assets/
│   ├── backsound.mp3          # Audio musik latar
│   ├── Background/            # Gambar latar belakang menu & area level 1-5
│   ├── Character/             # Sprite hero (hero1-4) & avatar profil (heropfp1-2)
│   ├── Enemies/               # Sprite 19 monster (monster1.png - monster19.png)
│   └── UI/                    # Aset antarmuka, tombol, ikon, dan efek serangan
└── Main.py/
    ├── apakah_iniFinal.py     # Launcher utama alur Intro -> Main Menu -> Level Select -> Gameplay
    ├── database.py            # Manajemen akun, autentikasi, progres, & leaderboard berbasis CSV
    ├── intro.py               # Layar Login / Buat Akun
    ├── main_menu.py           # Layar Main Menu (avatar, hero, nama player)
    ├── level_select.py        # Layar pemilihan Level 1 - 5
    ├── gameplaydansoal.py     # Layar pertarungan RPG, bank soal, modal, & overlay hasil
    ├── data_soal.py           # Modul data monster & soal per level
    ├── kodegame.py            # Modul logika kombat & item murni
    ├── layout_intro.json      # Konfigurasi posisi & ukuran UI halaman Intro
    ├── layout_main_menu.json  # Konfigurasi posisi & ukuran UI halaman Main Menu
    ├── layout_level_select.json # Konfigurasi posisi & ukuran UI halaman Level Select
    └── akun_players.json      # Data akun contoh lama (JSON)
```

---

## Prasyarat

- **Python 3.10+** (diuji pada Python 3.14)
- **Pygame** atau **pygame-ce**

Instalasi dependensi:

```powershell
pip install pygame
```

---

## Cara Menjalankan

Pastikan terminal berada di folder root proyek (`Dungeon Of Numbers`) agar pembacaan `accounts.csv`, `activities.csv`, dan `assets/` berjalan benar:

```powershell
cd "C:\Users\ASUS\Downloads\Dungeon Of Numbers"
```

1. **Menjalankan game lewat `implementasi.py`:**

   ```powershell
   python implementasi.py
   ```

   *(Atau jalankan launcher asli di `Main.py/`: `python Main.py\apakah_iniFinal.py`)*

2. **Menampilkan penjelasan program di terminal:**

   ```powershell
   python implementasi.py --info
   ```

---

## Kontrol Permainan

- **Intro (Login / Buat Akun):**
  - Klik kolom `USERNAME` / `PASSWORD` atau tekan `Tab` untuk berpindah kolom.
  - Tekan `Enter` atau klik tombol **LOGIN / BUAT AKUN** untuk masuk.
- **Main Menu:**
  - Klik bingkai profil untuk mengganti avatar, klik salah satu hero untuk memilih karakter, klik kotak nama untuk mengubah nama, lalu klik **START** (atau tekan `Enter`).
- **Level Select:**
  - Klik tombol **LV. 1 – LV. 5** atau tekan tombol angka **`1`–`5`** pada keyboard.
  - Tekan `Esc` atau klik **EXIT** untuk kembali ke Main Menu.
- **Battle (Gameplay):**
  - Klik tombol aksi (**ATTACK**, **POTION**, **ARMOR**, **BUY POTION**, **EXIT**).
  - Saat modal soal muncul, pilih jawaban dengan klik opsi **A/B/C/D** atau tekan tombol keyboard **`1`–`4`** / **`A`–`D`**.
  - Pada layar *Game Over* / *Level Clear* / *Victory*: tekan `Enter` untuk lanjut/ulangi, atau `Esc` / klik **EXIT** untuk kembali.
- **Mode Edit Layout (`F1`):**
  - Pada modul `intro.py`, `main_menu.py`, dan `level_select.py`, mode edit tata letak dapat diaktifkan/nonaktifkan dengan **`F1`** (saat dijalankan dengan `edit_layout=True` atau menekan `F1`) dan disimpan ke `layout_*.json` dengan tombol **`S`**.
