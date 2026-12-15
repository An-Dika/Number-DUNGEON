import os
import sys
import pygame

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)

for p in (CURRENT_DIR, PARENT_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

WIDTH, HEIGHT = 1024, 640
MAX_LEVEL = 5

CANDIDATE_ASSETS = [
    os.path.join(CURRENT_DIR, "assets"),
    os.path.join(PARENT_DIR, "assets"),
]
ASSETS_DIR = next((p for p in CANDIDATE_ASSETS if os.path.exists(p)), os.path.join(CURRENT_DIR, "assets"))


import os
import pygame


# ==============================================================================
# [BACKSOUND] PEMANGGIL & PEMUTAR MUSIK LATAR (PYGAME.MIXER.MUSIC)
# ==============================================================================
def cari_file_backsound(assets_dir, base_dir=None, parent_dir=None):
    """
    Mencari file backsound berdasarkan lokasi & nama file yang sudah ada:
    - assets/UI/backsound.mp3
    - assets/converted_V1.mp3 (dan converted_V1.mp3 di folder proyek)
    """
    kandidat_rel = [
        os.path.join("UI", "backsound.mp3"),
        "converted_V1.mp3",
        os.path.join("assets", "converted_V1.mp3"),
        os.path.join("assets", "UI", "backsound.mp3"),
        "backsound.mp3",
    ]

    daftar_root = []
    for folder in (assets_dir, base_dir, parent_dir):
        if folder and os.path.isdir(folder) and folder not in daftar_root:
            daftar_root.append(folder)

    for root in daftar_root:
        for rel in kandidat_rel:
            full_path = os.path.join(root, rel)
            if os.path.isfile(full_path):
                return full_path

    return None


def mulai_backsound(assets_dir, base_dir=None, parent_dir=None, volume=0.35, loop=-1):
    """Menginisialisasi mixer dan memutar backsound secara loop."""
    if not pygame.mixer.get_init():
        try:
            pygame.mixer.init()
        except pygame.error as err:
            print(f"[BACKSOUND] Gagal inisialisasi mixer: {err}")
            return None

    path_audio = cari_file_backsound(assets_dir, base_dir=base_dir, parent_dir=parent_dir)
    if not path_audio:
        print("[BACKSOUND] File MP3 tidak ditemukan di folder lokal.")
        return None

    try:
        pygame.mixer.music.load(path_audio)
        pygame.mixer.music.set_volume(volume)
        pygame.mixer.music.play(loop)
        print(f"[BACKSOUND] Memutar: {path_audio}")
        return path_audio
    except pygame.error as err:
        print(f"[BACKSOUND] Gagal memutar file '{path_audio}': {err}")
        return None


def toggle_mute_backsound(muted, volume=0.35):
    """Mengaktifkan/menonaktifkan volume backsound (misalnya saat tekan tombol M)."""
    if not pygame.mixer.get_init():
        return muted
    muted_baru = not muted
    pygame.mixer.music.set_volume(0.0 if muted_baru else volume)
    return muted_baru


def hentikan_backsound():
    """Menghentikan backsound saat keluar dari game."""
    if pygame.mixer.get_init():
        try:
            pygame.mixer.music.stop()
        except pygame.error:
            pass


# ==============================================================================
# [2] PEMUAT MODUL OTOMATIS (AGAR PERUBAHAN DI TIAP FILE LANGSUNG TERBACA)
# ==============================================================================
def _import_gameplay():
    """Mendukung nama file gameplaydansoal.py."""
    for nama_modul in ("gameplaydansoal",):
        try:
            return __import__(nama_modul)
        except ImportError:
            continue
    raise ImportError("Tidak ditemukan modul 'gameplaydansoal.py'.")


def _keluar_aplikasi():
    if pygame.mixer.get_init():
        pygame.mixer.music.stop()
    pygame.quit()
    sys.exit()


# ==============================================================================
# [3] ALUR UTAMA GAME (INTRO -> MAIN MENU -> LEVEL SELECT -> GAMEPLAY)
# ==============================================================================
def main():
    pygame.init()
    try:
        pygame.mixer.init()
    except pygame.error:
        pass

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Dungeon of Numbers")
    clock = pygame.time.Clock()

    # Panggil backsound utama
    mulai_backsound(
        assets_dir=ASSETS_DIR,
        base_dir=CURRENT_DIR,
        parent_dir=PARENT_DIR,
        volume=0.35,
        loop=-1,
    )
    pygame.display.set_caption("Dungeon of Numbers")
    clock = pygame.time.Clock()

    import intro
    import main_menu
    import level_select
    gameplay_mod = _import_gameplay()

    halaman = "intro"
    akun_aktif = None
    level_terpilih = 1
    bgm_aktif = None

    while True:
        # Sinkronkan musik dengan halaman aktif
        target_bgm = "battle" if halaman == "gameplay" else ("level_select" if halaman == "level_select" else "intro_menu")
        if target_bgm != bgm_aktif:
            putar_bgm(target_bgm)
            bgm_aktif = target_bgm

        # 1. LAYAR INTRO (LOGIN / REGISTER)
        if halaman == "intro":
            akun_aktif = intro.jalankan_intro(
                screen, clock, WIDTH, HEIGHT, assets_dir=ASSETS_DIR, edit_layout=False
            )
            if akun_aktif:
                halaman = "main_menu"

        # 2. LAYAR MAIN MENU -> Tombol EXIT keluar dari permainan
        elif halaman == "main_menu":
            hasil_menu = main_menu.jalankan_main_menu(
                screen, clock, WIDTH, HEIGHT, assets_dir=ASSETS_DIR, akun=akun_aktif, edit_layout=False
            )
            aksi = (hasil_menu or {}).get("action")
            if aksi == "start":
                akun_aktif = (hasil_menu or {}).get("akun") or akun_aktif
                prog = (akun_aktif or {}).get("progress") or {}
                level_terpilih = max(1, min(MAX_LEVEL, int(prog.get("level") or 1)))
                halaman = "level_select"
            else:
                # Tombol EXIT di Main Menu keluar dari permainan
                _keluar_aplikasi()

        # 3. LAYAR LEVEL SELECT -> Tombol EXIT kembali ke Main Menu
        elif halaman == "level_select":
            hasil_lv = level_select.jalankan_level_select(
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
                # Tombol EXIT di Level Select kembali ke Main Menu
                akun_aktif = (hasil_lv or {}).get("akun") or akun_aktif
                halaman = "main_menu"

        # 4. LAYAR GAMEPLAY + SOAL -> Tombol EXIT kembali ke Level Select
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
            # Tombol EXIT (dan overlay selesai) di Gameplay kembali ke Level Select
            halaman = "level_select"


if __name__ == "__main__":
    main()
