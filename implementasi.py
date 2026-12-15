# ==============================================================================
# IMPLEMENTASI PROGRAM - DUNGEON OF NUMBERS
# ==============================================================================
#
# a. PENJELASAN PROGRAM
# ------------------------------------------------------------------------------
# 1. Deskripsi Umum
#    "Dungeon of Numbers" adalah game edukasi bergenre Turn-Based Math RPG 2D
#    berbasis Python dan Pygame. Pemain login/mendaftar akun, memilih avatar
#    dan hero, memilih level area (1-5), lalu bertarung melawan monster dengan
#    cara menjawab soal matematika pilihan ganda.
#
# 2. Alur Eksekusi & Keterhubungan File
#    - Entry point utama adalah `Main.py/Dungeon_of_Numbers_Final.py` (atau
#      `implementasi.py`), yang memanggil langsung:
#      `intro.py` -> `main_menu.py` -> `level_select.py` -> `gameplaydansoal.py`
#    - `intro.py` dan `gameplaydansoal.py` memanggil `database.py` untuk
#      autentikasi akun dan penyimpanan progres ke `accounts.csv`/`activities.csv`.
#    - `kodegame.py` memanggil `data_soal.py` sebagai modul terpisah untuk data
#      soal/musuh dan logika kombat murni (sementara `gameplaydansoal.py` sudah
#      memuat definisi data & kombat versi terbarunya secara mandiri).
#
# ------------------------------------------------------------------------------
# 3. Penjelasan Per File dan Per Function
# ------------------------------------------------------------------------------
#
# [1] Main.py/Dungeon_of_Numbers_Final.py (Launcher Utama)
#     - _pastikan_mixer()
#       Menginisialisasi `pygame.mixer` (44100 Hz, 16-bit, stereo, buffer 512)
#       bila belum aktif.
#     - _cari_mp3(kandidat_rel)
#       Mencari file `.mp3` pertama yang tersedia di folder kandidat
#       (`ASSETS_DIR`, `CURRENT_DIR`, `PARENT_DIR`, `assets/UI`).
#     - cari_file_backsound()
#       Mencari file musik latar (`UI/backsound.mp3`, `backsound.mp3`,
#       `converted_V1.mp3`, dll.) menggunakan `_cari_mp3`.
#     - cari_sfx_klik_mp3()
#       Mencari file efek suara klik (`preview_6_V1.mp3`).
#     - cari_sfx_pilih_mp3()
#       Mencari file efek suara pilih (`ui_select.mp3` atau `select.mp3`).
#     - muat_sfx_mp3()
#       Memastikan mixer aktif lalu memuat `_SFX_KLIK` (volume 0.8) dan
#       `_SFX_PILIH` (volume 0.85) sebagai objek `pygame.mixer.Sound`.
#     - putar_sfx_klik()
#       Memuat SFX jika belum ada, menghentikan bunyi sebelumnya, lalu memutar
#       `_SFX_KLIK`.
#     - putar_sfx_pilih()
#       Memutar `_SFX_PILIH` jika tersedia; jika tidak ada, fallback memanggil
#       `putar_sfx_klik()`.
#     - mulai_backsound(volume=0.35, loop=-1)
#       Memuat dan memutar musik latar secara berulang (`loop=-1`) melalui
#       `pygame.mixer.music`.
#     - putar_bgm(nama_track=None, volume=0.35, loop=-1)
#       Memutar backsound hanya jika `pygame.mixer.music` sedang tidak aktif.
#     - hentikan_backsound()
#       Menghentikan musik latar apabila mixer sedang aktif.
#     - _muat_modul_dari_file(file_path, nama_modul)
#       Memuat modul Python langsung dari path file menggunakan
#       `importlib.util.spec_from_file_location` dan mendaftarkannya ke
#       `sys.modules`.
#     - _cari_dan_muat_modul(nama_dasar, nama_file_prioritas=())
#       Mencari file modul di `CURRENT_DIR` / `PARENT_DIR` lalu memuatnya secara
#       dinamis (fallback ke `importlib.import_module`).
#     - _import_gameplay()
#       Mencari modul gameplay sesuai prioritas (`gameplaydansoal.py`,
#       `gameplay+soal.py`, `battle.py`, `pertarungan.py`, lalu `gameplay.py`)
#       yang memiliki fungsi `jalankan_battle`.
#     - _keluar_aplikasi()
#       Menghentikan backsound, menutup Pygame (`pygame.quit()`), dan keluar
#       dari program (`sys.exit()`).
#     - main()
#       Menginisialisasi layar 1024x640, menyalakan backsound & SFX, memuat
#       `intro`, `main_menu`, `level_select`, dan `gameplaydansoal`, lalu
#       menjalankan loop perpindahan halaman:
#       `intro` -> `main_menu` -> `level_select` -> `gameplay`.
#
# [2] Main.py/data_soal.py (Bank Data Monster & Soal Terpisah)
#     Berisi konstanta `MAX_LEVEL`, `NAMA_AREA_LEVEL`, `MUSUH_PER_LEVEL`
#     (19 monster hingga `Infernal Dragon Boss`), dan `SOAL_PER_LEVEL` (12 soal
#     per level untuk level 1 s.d. 5).
#     - buat_antrean_soal(level)
#       Menyalin daftar soal untuk `level` tertentu, mengacak urutannya dengan
#       `random.shuffle`, lalu mengembalikan list antrean soal.
#     - ambil_soal(level, antrean)
#       Mengambil dan menghapus soal paling depan (`antrean.pop(0)`);
#       mengembalikan `None` jika antrean habis.
#
# [3] Main.py/database.py (Manajemen Akun & Progres Berbasis CSV)
#     Mengelola `accounts.csv` dan `activities.csv` dengan header
#     `ACCOUNTS_HEADERS` dan `ACTIVITIES_HEADERS`.
#     - init_db()
#       Membuat `accounts.csv` dan `activities.csv` beserta baris header jika
#       file belum ada.
#     - _read_accounts()
#       Memastikan CSV tersedia lalu membaca seluruh baris `accounts.csv`
#       menjadi `list[dict]`.
#     - _write_accounts(rows)
#       Menulis ulang seluruh daftar akun ke `accounts.csv`.
#     - _read_activities()
#       Memastikan CSV tersedia lalu membaca seluruh baris `activities.csv`
#       menjadi `list[dict]`.
#     - _hash_password(password, salt)
#       Menghasilkan hash hex PBKDF2-HMAC-SHA256 sebanyak 100.000 iterasi
#       menggunakan `salt` hex.
#     - register_user(username, password)
#       Memvalidasi panjang username (3-20 karakter), password (min. 6
#       karakter), mengecek duplikasi username, membuat `user_id` baru dan
#       `salt` acak 16-byte, lalu menyimpan akun awal (`level=1, score=0,
#       hp=100`).
#     - login_user(username, password)
#       Mencari `username` di `accounts.csv` dan memverifikasi hash password;
#       mengembalikan `(True/False, pesan, user_id)`.
#     - get_progress(user_id)
#       Mengambil dict `{"level", "score", "hp"}` milik `user_id` tertentu.
#     - save_progress(user_id, level, score, hp)
#       Memperbarui `level`, `score`, `hp`, dan `updated_at` milik `user_id` di
#       `accounts.csv`.
#     - add_score(user_id, score, level)
#       Menambahkan baris riwayat skor baru ke `activities.csv`.
#     - get_leaderboard(limit=10)
#       Mengagregasi skor & level tertinggi tiap username dari `activities.csv`
#       lalu mengurutkan dari skor tertinggi hingga `limit` teratas.
#     - reset_progress(user_id)
#       Mengembalikan progres akun ke kondisi awal (`level=1, score=0, hp=100`).
#     - selesaikan_permainan(user_id, score, level)
#       Mencatat skor akhir ke `activities.csv` via `add_score` lalu mereset
#       progres akun via `reset_progress`.
#
# [4] Main.py/gameplaydansoal.py (Layar Pertarungan & Soal)
#     a. Fungsi Logika, Aset, & UI:
#     - _normalisasi_hero_id(nilai)
#       Menyeragamkan berbagai input nama/kode hero menjadi `'hero1'`-`'hero4'`.
#     - buat_antrean_soal(level)
#       Membuat salinan daftar soal per level dalam urutan acak.
#     - ambil_soal(level, antrean=None)
#       Mengambil soal berikutnya dari `antrean`; jika kosong otomatis mengisi
#       ulang soal level tersebut.
#     - buat_antrean_musuh(level=1)
#       Membuat antrean monster berurutan dari `MONSTER_1_19` mulai indeks awal
#       sesuai level (1->0, 2->4, 3->8, 4->12, 5->18).
#     - ambil_musuh(level=1, antrean=None)
#       Mengambil monster berikutnya dari `antrean` (mengisi ulang jika kosong).
#     - proses_serang(player, musuh, jawaban_user, kunci_jawaban)
#       Menghitung hasil giliran:
#       * Jawaban benar: menyerang musuh `max(10, abs(int(kunci_jawaban)))`.
#       * Jika musuh HP <= 0: tambah `gold`, `kill`, `kill_level`; bila target
#         kill tercapai, naik level (+25 Max HP, +30 HP) atau mengembalikan
#         `"tamat"` jika Boss Level 5 dikalahkan.
#       * Jika musuh hidup: musuh membalas (`attack +/- 2`, dikali 1.5 jika
#         Boss & jawaban salah, dikurangi `defense`, minimal 1 DMG);
#         mengembalikan `"kalah"` jika HP player <= 0, atau `"lanjut"`.
#     - pakai_potion(player)
#       Menggunakan 1 potion untuk memulihkan +50 HP (dicek agar tidak saat HP
#       penuh, stok 0, gugur, atau tamat).
#     - beli_potion(player)
#       Membeli 1 potion seharga 30 Gold.
#     - upgrade_armor(player)
#       Menambah +3 defense seharga 35 Gold.
#     - _cari_file(assets_dir, rel_paths)
#       Mencari file aset dari beberapa folder kandidat dan variasi ekstensi.
#     - _bersihkan_latar_putih(raw)
#       Menghapus latar putih/terang di sudut gambar menjadi transparan.
#     - load_img(rel_paths, size=None, fallback_color=..., assets_dir=None)
#       Memuat gambar, membersihkan latar putih, memotong margin kosong, dan
#       menskalakan ukuran (atau membuat surface fallback).
#     - load_bg_for_level(level, size=(WIDTH, 430), assets_dir=None)
#       Memuat gambar background arena sesuai level 1-5.
#     - _simpan_progress_aman(akun, player)
#       Menyimpan `level`, skor (`kill * 100 + gold`), dan `hp` ke `database.py`.
#     - _buat_opsi_pilihan(kunci)
#       Membuat 4 opsi pilihan ganda unik (1 kunci benar + 3 pengecoh acak).
#     - spawn_damage_popups(popups, total_dmg, center_pos, font_dmg, color)
#       Membuat popup angka damage melayang (damage >= 15 dipecah 3 angka).
#     - draw_hp_bar(surface, x, y, w, h, current, maximum, font_sm, label="")
#       Menggambar bar HP berwarna dinamis (hijau/kuning/merah) beserta teks HP.
#     - draw_panel(surface, rect, plakat_raw=None)
#       Menggambar panel bingkai kayu/emas atau gambar plakat.
#     - draw_action_button(surface, rect, label, icon, mouse_pos, font_sm, enabled=True)
#       Menggambar tombol aksi dengan ikon, teks auto-fit, dan status hover.
#     - jalankan_battle(screen, clock, akun=None, start_level=1, assets_dir=None)
#       Loop utama pertarungan: memuat sprite & HUD, memproses tombol aksi
#       (`ATTACK`, `POTION`, `ARMOR`, `BUY POTION`, `EXIT`), modal soal, animasi
#       lunge/shake/slash/popup, dan overlay hasil.
#     - _muat_fungsi_level_select() & main()
#       Helper dan entry point jika `gameplaydansoal.py` dijalankan langsung.
#
#     b. Class di `gameplaydansoal.py`:
#     - SoalModal (__init__, _ambil_item_soal, buka, tangani_event, gambar)
#       Menampilkan kotak soal matematika & 4 tombol opsi A-D (klik atau 1-4/A-D).
#     - GameOverOverlay (__init__, buka, tangani_event, gambar)
#       Overlay saat HP habis dengan pilihan `ULANGI LEVEL` atau `EXIT`.
#     - LevelClearOverlay (__init__, buka, tangani_event, gambar)
#       Overlay saat misi level selesai dengan pilihan `LANJUT LEVEL` atau `EXIT`.
#     - VictoryOverlay (__init__, buka, tangani_event, gambar)
#       Overlay kemenangan setelah Boss Level 5 dikalahkan.
#     - FighterSprite (__init__, trigger_lunge, trigger_shake, update, draw)
#       Mengatur animasi bobbing, lunge, shake, dan lingkaran sihir karakter.
#     - FloatingNumber (__init__, update, draw)
#       Mengatur animasi angka damage yang melayang naik dan memudar.
#
# [5] Main.py/intro.py (Layar Login & Buat Akun)
#     - sfx_klik()
#       Memanggil `putar_sfx_klik()` dari modul `__main__`.
#     - Class IntroLoginScreen:
#       * __init__: menyiapkan database, font, background, rect UI, `layout_intro.json`.
#       * _daftar_rects: mengembalikan dict semua `Rect` elemen & teks.
#       * _resize_handle_rect: membuat handle kuning di pojok kanan bawah rect.
#       * _muat_layout_tersimpan & _simpan_layout: baca/simpan `layout_intro.json`.
#       * _muat_gambar_ui, _load_img, _bersihkan_latar_putih: muat aset UI & alpha.
#       * _set_pesan: mengatur teks pesan status & warnanya.
#       * _submit: memproses login (`login_user`) atau register (`register_user`).
#       * _ubah_ukuran_rect: mengubah ukuran rect dengan batas minimum.
#       * handle_event: menangani mode edit (`F1`), klik input/tombol, `Tab`,
#         ketik teks, dan `Enter`.
#       * _fit_text_to_rect & _draw_text_in_rect: menggambar teks agar muat di rect.
#       * _draw_edit_overlay & draw: menggambar layar login/register & overlay edit.
#     - jalankan_intro(screen, clock, width=1024, height=640, assets_dir=None, edit_layout=False)
#       Menjalankan loop layar Intro hingga login/register berhasil.
#
# [6] Main.py/kodegame.py (Logika Game Murni)
#     Mengimpor `MUSUH_PER_LEVEL`, `NAMA_AREA_LEVEL`, `MAX_LEVEL` dari `data_soal.py`.
#     - buat_antrean_musuh(level): menyalin & mengacak daftar monster level.
#     - ambil_musuh(level, antrean=None): mengambil monster dari antrean/acak.
#     - proses_serang(player, musuh, jawaban_user, kunci_jawaban): memproses
#       serangan, hadiah gold, kenaikan level, serangan balik Boss/musuh, dan
#       status `"lanjut"`, `"menang"`, `"tamat"`, atau `"kalah"`.
#     - pakai_potion(player): menggunakan 1 potion (+50 HP).
#     - beli_potion(player): membeli 1 potion (30 Gold).
#     - upgrade_armor(player): menambah +3 defense (35 Gold).
#
# [7] Main.py/level_select.py (Layar Pilih Level 1-5)
#     - sfx_klik() & sfx_pilih(): memanggil fungsi SFX dari modul `__main__`.
#     - normalisasi_hero_id, _cari_file, _bersihkan_latar_putih, _muat_crop,
#       _muat_bg: helper normalisasi ID hero dan pemuatan aset gambar.
#     - Class LevelSelectScreen:
#       * __init__: memuat background, sprite hero aktif, kartu level 1-5,
#         tombol exit, koordinat jalur level, dan `layout_level_select.json`.
#       * _daftar_rects & _resize_handle_rect: daftar rect & handle resize.
#       * _muat_layout_tersimpan & _simpan_layout: baca/simpan `layout_level_select.json`.
#       * _refresh_scaled_assets: menskalakan tombol exit & marker hero.
#       * _load_selected_hero_raw: memuat sprite hero yang sedang aktif.
#       * _zoom_rect: memperbesar/memperkecil rect dengan menjaga titik pusat.
#       * _kembali_ke_main_menu: mengembalikan sinyal kembali ke Main Menu.
#       * _mulai_level(lv): mengecek level terbuka & mengembalikan data `play_level`.
#       * handle_event: mode edit (`F1`), klik kartu level/EXIT, tombol 1-5/Enter/Esc.
#       * _draw_text_in_rect, _draw_dashed_path, _draw_edit_overlay, draw:
#         menggambar jalur titik-titik, header pemain, kartu level, marker hero,
#         tombol EXIT, dan pesan status.
#     - jalankan_level_select(...): loop layar Level Select hingga pilih level/keluar.
#
# [8] Main.py/main_menu.py (Layar Main Menu)
#     - sfx_klik() & sfx_pilih(): memanggil fungsi SFX dari modul `__main__`.
#     - normalisasi_hero_id, _cari_file, _bersihkan_latar_putih, _muat_crop,
#       _muat_bg: helper normalisasi ID hero dan pemuatan aset gambar.
#     - Class MainMenuScreen:
#       * __init__: memuat background, plakat, frame profil, input nama, tombol
#         START/EXIT, lingkaran sihir, 2 avatar, 4 hero, & `layout_main_menu.json`.
#       * _sinkronkan_tag_ke_hero_terpilih: menaruh tag `SELECTED` di atas hero.
#       * _daftar_rects & _resize_handle_rect: daftar rect & handle resize.
#       * _muat_layout_tersimpan & _simpan_layout: baca/simpan `layout_main_menu.json`.
#       * _refresh_scaled_assets: menskalakan aset UI & 4 sprite hero.
#       * _load_avatars & _load_heroes_normalized: memuat avatar & hero.
#       * _set_pesan & _zoom_rect: mengatur pesan status & zoom rect.
#       * _kembali_ke_login: mengembalikan sinyal logout/kembali ke Intro.
#       * _mulai_game: validasi nama & mengembalikan data akun ke Level Select.
#       * handle_event: mode edit (`F1`), ganti avatar, pilih hero, input nama,
#         klik START/EXIT, dan tombol Enter.
#       * _draw_text_in_rect, _draw_edit_overlay, draw: menggambar seluruh elemen
#         Main Menu (plakat, avatar, tag & hero, input nama, tombol START/EXIT).
#     - jalankan_main_menu(...): loop layar Main Menu hingga START atau EXIT.
# ==============================================================================

# ==============================================================================
# b. KODE PROGRAM / LISTING CODE
# ==============================================================================
import importlib
import importlib.util
import os
import sys
import pygame

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
MAIN_DIR = os.path.join(ROOT_DIR, "Main.py")

for path_kandidat in (MAIN_DIR, ROOT_DIR):
    if path_kandidat and os.path.isdir(path_kandidat) and path_kandidat not in sys.path:
        sys.path.insert(0, path_kandidat)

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

_SFX_KLIK = None
_SFX_PILIH = None


def _pastikan_mixer():
    if not pygame.mixer.get_init():
        try:
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        except pygame.error:
            pass


def _cari_mp3(kandidat_rel):
    roots = [ASSETS_DIR, MAIN_DIR, ROOT_DIR, os.path.join(ASSETS_DIR, "UI")]
    for root in roots:
        if not root or not os.path.isdir(root):
            continue
        for rel in kandidat_rel:
            p = os.path.join(root, rel)
            if os.path.isfile(p):
                return p
    return None


def cari_file_backsound():
    return _cari_mp3([
        os.path.join("UI", "backsound.mp3"),
        "backsound.mp3",
        "converted_V1.mp3",
        os.path.join("assets", "UI", "backsound.mp3"),
        os.path.join("assets", "converted_V1.mp3"),
    ])


def cari_sfx_klik_mp3():
    return _cari_mp3([
        os.path.join("UI", "preview_6_V1.mp3"),
        "preview_6_V1.mp3",
        os.path.join("assets", "UI", "preview_6_V1.mp3"),
    ])


def cari_sfx_pilih_mp3():
    return _cari_mp3([
        os.path.join("UI", "ui_select.mp3"),
        os.path.join("UI", "select.mp3"),
        "ui_select.mp3",
        "select.mp3",
        os.path.join("assets", "UI", "ui_select.mp3"),
    ])


def muat_sfx_mp3():
    global _SFX_KLIK, _SFX_PILIH
    _pastikan_mixer()
    if not pygame.mixer.get_init():
        return

    path_klik = cari_sfx_klik_mp3()
    if path_klik:
        try:
            _SFX_KLIK = pygame.mixer.Sound(path_klik)
            _SFX_KLIK.set_volume(0.8)
        except pygame.error:
            _SFX_KLIK = None

    path_pilih = cari_sfx_pilih_mp3()
    if path_pilih:
        try:
            _SFX_PILIH = pygame.mixer.Sound(path_pilih)
            _SFX_PILIH.set_volume(0.85)
        except pygame.error:
            _SFX_PILIH = None


def putar_sfx_klik():
    if _SFX_KLIK is None:
        muat_sfx_mp3()
    if _SFX_KLIK is not None:
        _SFX_KLIK.stop()
        _SFX_KLIK.play()


def putar_sfx_pilih():
    if _SFX_PILIH is None:
        muat_sfx_mp3()
    if _SFX_PILIH is not None:
        _SFX_PILIH.stop()
        _SFX_PILIH.play()
    else:
        putar_sfx_klik()


def mulai_backsound(volume=0.35, loop=-1):
    _pastikan_mixer()
    if not pygame.mixer.get_init():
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


def putar_bgm(nama_track=None, volume=0.35, loop=-1):
    if pygame.mixer.get_init() and not pygame.mixer.music.get_busy():
        return mulai_backsound(volume=volume, loop=loop)
    return None


def hentikan_backsound():
    if pygame.mixer.get_init():
        try:
            pygame.mixer.music.stop()
        except pygame.error:
            pass


def _muat_modul_dari_file(file_path, nama_modul):
    if not os.path.isfile(file_path):
        return None
    spec = importlib.util.spec_from_file_location(nama_modul, file_path)
    if spec is None or spec.loader is None:
        return None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nama_modul] = mod
    spec.loader.exec_module(mod)
    return mod


def _cari_dan_muat_modul(nama_dasar, nama_file_prioritas=()):
    roots = [MAIN_DIR, ROOT_DIR]
    kandidat_file = list(nama_file_prioritas) + [f"{nama_dasar}.py"]
    for root in roots:
        if not root or not os.path.isdir(root):
            continue
        for fn in kandidat_file:
            full_path = os.path.join(root, fn)
            if os.path.isfile(full_path):
                mod = _muat_modul_dari_file(full_path, f"dinamis_{nama_dasar}_{os.path.splitext(fn)[0]}")
                if mod is not None:
                    return mod
    try:
        return importlib.import_module(nama_dasar)
    except ImportError:
        return None


def _import_gameplay():
    roots = [MAIN_DIR, ROOT_DIR]
    prioritas_file = ("gameplaydansoal.py", "gameplay+soal.py", "battle.py", "pertarungan.py")
    for root in roots:
        if not root or not os.path.isdir(root):
            continue
        for fn in prioritas_file:
            full_path = os.path.join(root, fn)
            if os.path.isfile(full_path):
                mod = _muat_modul_dari_file(full_path, f"dinamis_gameplay_{os.path.splitext(fn)[0]}")
                if mod is not None and callable(getattr(mod, "jalankan_battle", None)):
                    return mod
    for root in roots:
        full_path = os.path.join(root, "gameplay.py")
        if os.path.isfile(full_path):
            mod = _muat_modul_dari_file(full_path, "dinamis_gameplay_py")
            if mod is not None and callable(getattr(mod, "jalankan_battle", None)):
                return mod
    raise FileNotFoundError(
        "Tidak ditemukan file gameplay (seperti gameplaydansoal.py) yang memiliki fungsi 'jalankan_battle'."
    )


def _keluar_aplikasi():
    hentikan_backsound()
    pygame.quit()
    sys.exit()


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Dungeon of Numbers")
    clock = pygame.time.Clock()

    mulai_backsound(volume=0.35, loop=-1)
    muat_sfx_mp3()

    intro_mod = _cari_dan_muat_modul("intro")
    main_menu_mod = _cari_dan_muat_modul("main_menu")
    level_select_mod = _cari_dan_muat_modul("level_select")
    gameplay_mod = _import_gameplay()

    halaman = "intro"
    akun_aktif = None
    level_terpilih = 1

    while True:
        if halaman == "intro":
            if intro_mod is None or not callable(getattr(intro_mod, "jalankan_intro", None)):
                halaman = "main_menu"
                continue
            akun_aktif = intro_mod.jalankan_intro(
                screen, clock, WIDTH, HEIGHT, assets_dir=ASSETS_DIR, edit_layout=False
            )
            if akun_aktif:
                halaman = "main_menu"

        elif halaman == "main_menu":
            if main_menu_mod is None or not callable(getattr(main_menu_mod, "jalankan_main_menu", None)):
                _keluar_aplikasi()
            hasil_menu = main_menu_mod.jalankan_main_menu(
                screen, clock, WIDTH, HEIGHT, assets_dir=ASSETS_DIR, akun=akun_aktif, edit_layout=False
            )
            aksi = (hasil_menu or {}).get("action")
            if aksi == "start":
                akun_aktif = (hasil_menu or {}).get("akun") or akun_aktif
                prog = (akun_aktif or {}).get("progress") or {}
                level_terpilih = max(1, min(MAX_LEVEL, int(prog.get("level") or 1)))
                halaman = "level_select"
            else:
                _keluar_aplikasi()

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
    main()
