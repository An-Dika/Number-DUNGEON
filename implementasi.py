# ================================================================================
# IMPLEMENTASI PROGRAM - DUNGEON OF NUMBERS
# ================================================================================

# a. PENJELASAN PROGRAM
# --------------------------------------------------------------------------------
# 1. Deskripsi Umum
#    "Dungeon of Numbers" adalah game edukasi bergenre Turn-Based Math RPG 2D yang
#    dibangun menggunakan bahasa Python dan library Pygame. Pemain berperan
#    sebagai seorang pahlawan (Hero) yang harus menaklukkan 5 area dungeon dengan
#    cara menjawab soal matematika sebagai mekanik serangan utama.

# 2. Arsitektur dan Struktur Modul (Folder `Main.py/` & `assets/`)
#    Proyek disusun secara modular agar setiap halaman, data, dan logika game
#    mudah dipelihara:
#    - `implementasi.py` / `Main.py/apakah_iniFinal.py`
#      Bertindak sebagai entry point (launcher utama) yang menginisialisasi
#      Pygame, mengatur backsound (`pygame.mixer.music`), memuat seluruh modul
#      halaman, dan menjalankan state-machine alur permainan:
#      Intro (Login/Register) -> Main Menu -> Level Select -> Gameplay.
#    - `Main.py/database.py` (`accounts.csv`, `activities.csv`)
#      Mengelola penyimpanan akun dan progres pemain berbasis file CSV:
#      * `register_user()` & `login_user()`: validasi username (3-20 karakter)
#        dan password (minimal 6 karakter), lalu melakukan hashing menggunakan
#        PBKDF2-HMAC-SHA256 dengan random salt 16-byte.
#      * `get_progress()` & `save_progress()`: membaca dan menyimpan level,
#        skor, serta HP pemain ke `accounts.csv`.
#      * `add_score()` & `get_leaderboard()`: mencatat riwayat skor ke
#        `activities.csv` dan mengurutkan skor tertinggi.
#    - `Main.py/intro.py` + `Main.py/layout_intro.json`
#      Halaman 1 (Login / Buat Akun). Menyediakan form input username & password,
#      toggle mode Login/Register, validasi input, serta mode edit tata letak
#      elemen UI (tombol F1) yang tersimpan ke `layout_intro.json`.
#    - `Main.py/main_menu.py` + `Main.py/layout_main_menu.json`
#      Halaman 2 (Main Menu). Pemain dapat mengganti avatar profil (cowok/cewek),
#      memilih 1 dari 4 karakter hero (`KNIGHT`, `RANGER`, `MAGE`, `PALADIN`),
#      mengubah nama tampilan, melihat ringkasan LV/SCORE, lalu menekan START
#      untuk lanjut ke Level Select atau EXIT untuk keluar.
#    - `Main.py/level_select.py` + `Main.py/layout_level_select.json`
#      Halaman 3 (Pilih Level). Menampilkan peta jalur Level 1 s.d. Level 5 dengan
#      penanda posisi hero aktif. Pemain dapat memilih level lewat klik tombol
#      level atau shortcut keyboard angka 1-5 / Enter / Esc.
#    - `Main.py/gameplaydansoal.py`
#      Halaman 4 (Gameplay / Battle). Mengimplementasikan pertarungan turn-based:
#      * Data 5 area (`Greenwood Forest`, `Whispering Woods`, `Ruined Citadel`,
#        `Volcanic Pass`, dan `Boss Arena`) serta 19 monster berurutan dari
#        `monster1.png` hingga `monster19.png` (`Infernal Dragon Boss`).
#      * Bank soal matematika bertingkat per level:
#        - Level 1: penjumlahan dasar
#        - Level 2: pengurangan & operasi campuran sederhana
#        - Level 3: perkalian & operasi campuran
#        - Level 4: pembagian & kombinasi perkalian/penjumlahan
#        - Level 5: operasi campuran tingkat lanjut (pangkat, pembagian, kurung)
#      * `SoalModal`: menampilkan soal beserta 4 opsi pilihan ganda (A-D / 1-4)
#        dengan pengecoh otomatis. Jika jawaban benar, serangan mengenai musuh
#        sebesar nilai kunci jawaban (minimal 10 DMG) disertai animasi lunge,
#        shake, efek tebasan, dan popup angka damage. Jika salah, serangan meleset
#        dan musuh membalas (Boss menyerang 1.5x lebih keras saat salah).
#      * Fitur aksi & toko: `ATTACK`, `POTION` (+50 HP), `ARMOR` (+3 DEF seharga
#        35 Gold), dan `BUY POTION` (+1 Potion seharga 30 Gold).
#      * Kondisi hasil: `GameOverOverlay` (ulangi level / keluar),
#        `LevelClearOverlay` (lanjut level berikutnya saat target kill tercapai),
#        dan `VictoryOverlay` (saat Boss Level 5 dikalahkan).
#    - `Main.py/data_soal.py` & `Main.py/kodegame.py`
#      Modul terpisah berisi definisi data monster/soal dan fungsi logika kombat
#      murni tanpa komponen tampilan Pygame.
#    - `assets/`
#      Menyimpan gambar latar (`Background/`), sprite karakter & avatar
#      (`Character/`), sprite 19 monster (`Enemies/`), ikon & panel antarmuka
#      (`UI/`), serta audio latar (`backsound.mp3`).

# 3. Alur Eksekusi Program
#    a. Program dijalankan dari root proyek: `python implementasi.py`
#       (atau tambahkan `--info` untuk mencetak penjelasan program di terminal).
#    b. Pygame dan mixer audio diinisialisasi pada resolusi 1024x640 piksel.
#    c. Pemain login/daftar akun pada layar Intro -> data akun & progres dimuat.
#    d. Pemain memilih avatar dan hero pada Main Menu -> klik START.
#    e. Pemain memilih Level 1-5 pada Level Select -> masuk ke layar Battle.
#    f. Selama pertarungan, progres (level, skor, HP) otomatis disimpan ke CSV
#       melalui `database.py` dan kembali ke Level Select ketika keluar battle.
# ================================================================================

# ==============================================================================
# b. KODE PROGRAM / LISTING CODE
# ==============================================================================
'''import importlib
import importlib.util
import os
import sys
import pygame

# Menentukan direktori root proyek, folder modul `Main.py/`, dan folder `assets/`
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
MAIN_DIR = os.path.join(ROOT_DIR, "Main.py")

for path_kandidat in (MAIN_DIR, ROOT_DIR):
    if path_kandidat and os.path.isdir(path_kandidat) and path_kandidat not in sys.path:
        sys.path.insert(0, path_kandidat)

# Menjaga working directory tetap di root agar path relatif CSV di database.py konsisten
if os.path.isfile(os.path.join(ROOT_DIR, "accounts.csv")) and not os.path.isfile("accounts.csv"):
    os.chdir(ROOT_DIR)

WIDTH, HEIGHT = 1024, 640
MAX_LEVEL = 5

CANDIDATE_ASSETS = [
    os.path.join(ROOT_DIR, "assets"),
    os.path.join(MAIN_DIR, "assets"),
]
ASSETS_DIR = next(
    (p for p in CANDIDATE_ASSETS if os.path.isdir(p)),
    os.path.join(ROOT_DIR, "assets"),
)


# ------------------------------------------------------------------------------
# [1] PENGELOLAAN AUDIO LATAR (BACKSOUND)
# ------------------------------------------------------------------------------
def cari_file_backsound(assets_dir=ASSETS_DIR, main_dir=MAIN_DIR, root_dir=ROOT_DIR):
    """Mencari file audio backsound pada beberapa lokasi kandidat."""
    kandidat_rel = [
        os.path.join("UI", "backsound.mp3"),
        "backsound.mp3",
        "converted_V1.mp3",
        os.path.join("assets", "backsound.mp3"),
        os.path.join("assets", "UI", "backsound.mp3"),
    ]
    roots = []
    for folder in (assets_dir, main_dir, root_dir):
        if folder and os.path.isdir(folder) and folder not in roots:
            roots.append(folder)

    for root in roots:
        for rel in kandidat_rel:
            full_path = os.path.join(root, rel)
            if os.path.isfile(full_path):
                return full_path
    return None


def mulai_backsound(volume=0.35, loop=-1):
    """Menginisialisasi mixer Pygame dan memutar musik latar secara berulang."""
    if not pygame.mixer.get_init():
        try:
            pygame.mixer.init()
        except pygame.error:
            return None

    path_audio = cari_file_backsound()
    if not path_audio:
        return None

    try:
        pygame.mixer.music.load(path_audio)
        pygame.mixer.music.set_volume(volume)
        pygame.mixer.music.play(loop)
        return path_audio
    except pygame.error:
        return None


def hentikan_backsound():
    """Menghentikan pemutaran musik latar jika mixer sedang aktif."""
    if pygame.mixer.get_init():
        try:
            pygame.mixer.music.stop()
        except pygame.error:
            pass


# ------------------------------------------------------------------------------
# [2] PEMUAT MODUL DINAMIS DARI FOLDER `Main.py/`
# ------------------------------------------------------------------------------
def muat_modul_dari_file(file_path, nama_modul):
    """Memuat file Python tertentu sebagai modul secara dinamis."""
    if not os.path.isfile(file_path):
        return None
    spec = importlib.util.spec_from_file_location(nama_modul, file_path)
    if spec is None or spec.loader is None:
        return None
    modul = importlib.util.module_from_spec(spec)
    sys.modules[nama_modul] = modul
    spec.loader.exec_module(modul)
    return modul


def cari_dan_muat_modul(nama_dasar):
    """Mencari dan memuat modul game dari `Main.py/` atau root proyek."""
    for folder in (MAIN_DIR, ROOT_DIR):
        if not folder or not os.path.isdir(folder):
            continue
        full_path = os.path.join(folder, f"{nama_dasar}.py")
        if os.path.isfile(full_path):
            modul = muat_modul_dari_file(full_path, f"impl_{nama_dasar}")
            if modul is not None:
                return modul

    try:
        return importlib.import_module(nama_dasar)
    except ImportError:
        return None


def muat_modul_gameplay():
    """Memuat modul battle yang memiliki fungsi `jalankan_battle`."""
    prioritas_file = ("gameplaydansoal.py", "gameplay+soal.py", "battle.py", "gameplay.py")
    for folder in (MAIN_DIR, ROOT_DIR):
        if not folder or not os.path.isdir(folder):
            continue
        for nama_file in prioritas_file:
            full_path = os.path.join(folder, nama_file)
            if os.path.isfile(full_path):
                nama_mod = f"impl_gameplay_{os.path.splitext(nama_file)[0]}"
                modul = muat_modul_dari_file(full_path, nama_mod)
                if modul is not None and callable(getattr(modul, "jalankan_battle", None)):
                    return modul

    raise FileNotFoundError(
        "Modul gameplay dengan fungsi 'jalankan_battle' tidak ditemukan di folder Main.py/."
    )


def keluar_aplikasi():
    """Menutup audio, jendela Pygame, dan keluar dari program."""
    hentikan_backsound()
    pygame.quit()
    sys.exit()


def tampilkan_penjelasan():
    """Mencetak penjelasan program dari docstring ke terminal."""
    print(__doc__)


# ------------------------------------------------------------------------------
# [3] ALUR UTAMA PERMAINAN (INTRO -> MAIN MENU -> LEVEL SELECT -> GAMEPLAY)
# ------------------------------------------------------------------------------
def jalankan_game():
    """Menjalankan siklus lengkap permainan Dungeon of Numbers."""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Dungeon of Numbers")
    clock = pygame.time.Clock()

    mulai_backsound(volume=0.35, loop=-1)

    intro_mod = cari_dan_muat_modul("intro")
    main_menu_mod = cari_dan_muat_modul("main_menu")
    level_select_mod = cari_dan_muat_modul("level_select")
    gameplay_mod = muat_modul_gameplay()

    halaman = "intro"
    akun_aktif = None
    level_terpilih = 1

    while True:
        # Tahap 1: Layar Intro (Login / Register Akun)
        if halaman == "intro":
            if intro_mod is None or not callable(getattr(intro_mod, "jalankan_intro", None)):
                halaman = "main_menu"
                continue

            akun_aktif = intro_mod.jalankan_intro(
                screen,
                clock,
                WIDTH,
                HEIGHT,
                assets_dir=ASSETS_DIR,
                edit_layout=False,
            )
            if akun_aktif:
                halaman = "main_menu"

        # Tahap 2: Main Menu (Pilih Avatar, Hero, & Ganti Nama)
        elif halaman == "main_menu":
            if main_menu_mod is None or not callable(getattr(main_menu_mod, "jalankan_main_menu", None)):
                keluar_aplikasi()

            hasil_menu = main_menu_mod.jalankan_main_menu(
                screen,
                clock,
                WIDTH,
                HEIGHT,
                assets_dir=ASSETS_DIR,
                akun=akun_aktif,
                edit_layout=False,
            )
            aksi = (hasil_menu or {}).get("action")
            if aksi == "start":
                akun_aktif = (hasil_menu or {}).get("akun") or akun_aktif
                prog = (akun_aktif or {}).get("progress") or {}
                level_terpilih = max(1, min(MAX_LEVEL, int(prog.get("level") or 1)))
                halaman = "level_select"
            elif aksi in ("login", "logout"):
                akun_aktif = None
                halaman = "intro"
            else:
                keluar_aplikasi()

        # Tahap 3: Level Select (Pemilihan Area Level 1 - 5)
        elif halaman == "level_select":
            if level_select_mod is None or not callable(getattr(level_select_mod, "jalankan_level_select", None)):
                halaman = "main_menu"
                continue

            hasil_lv = level_select_mod.jalankan_level_select(
                screen,
                clock,
                WIDTH,
                HEIGHT,
                assets_dir=ASSETS_DIR,
                akun=akun_aktif,
                max_unlocked_level=MAX_LEVEL,
                edit_layout=False,
            )
            aksi_lv = (hasil_lv or {}).get("action")
            if aksi_lv == "play_level":
                akun_aktif = (hasil_lv or {}).get("akun") or akun_aktif
                level_terpilih = max(1, min(MAX_LEVEL, int((hasil_lv or {}).get("level") or 1)))
                halaman = "gameplay"
            else:
                akun_aktif = (hasil_lv or {}).get("akun") or akun_aktif
                halaman = "main_menu"

        # Tahap 4: Gameplay / Pertarungan Berbasis Soal Matematika
        elif halaman == "gameplay":
            hasil_battle = gameplay_mod.jalankan_battle(
                screen,
                clock,
                akun=akun_aktif,
                start_level=level_terpilih,
                assets_dir=ASSETS_DIR,
            )
            if hasil_battle and hasil_battle.get("akun"):
                akun_aktif = hasil_battle["akun"]
            if hasil_battle and hasil_battle.get("level"):
                level_terpilih = max(1, min(MAX_LEVEL, int(hasil_battle["level"])))
            halaman = "level_select"


if __name__ == "__main__":
    if "--info" in sys.argv:
        tampilkan_penjelasan()
    else:
        jalankan_game()
'''