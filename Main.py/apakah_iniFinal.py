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


# ==============================================================================
# [1] PENGATURAN MUSIK LATAR (BGM)
# ==============================================================================
def _cari_file_audio(rel_paths):
    for root in (ASSETS_DIR, CURRENT_DIR, PARENT_DIR):
        if not root or not os.path.isdir(root):
            continue
        for rel in rel_paths:
            full = os.path.join(root, rel)
            if os.path.isfile(full):
                return full
    return None


def putar_bgm(nama_track, volume=0.35):
    """Memutar musik latar sesuai halaman tanpa menghentikan game jika file belum ada."""
    if not pygame.mixer.get_init():
        return

    track_map = {
        "intro_menu": (
            "Audio/menu_theme.ogg",
            "Audio/menu_theme.mp3",
            "Audio/bgm_menu.ogg",
            "Audio/bgm_menu.mp3",
            "music/menu.ogg",
            "music/menu.mp3",
        ),
        "level_select": (
            "Audio/map_theme.ogg",
            "Audio/map_theme.mp3",
            "Audio/menu_theme.ogg",
            "Audio/menu_theme.mp3",
            "music/map.ogg",
            "music/menu.mp3",
        ),
        "battle": (
            "Audio/battle_theme.ogg",
            "Audio/battle_theme.mp3",
            "Audio/bgm_battle.ogg",
            "Audio/bgm_battle.mp3",
            "music/battle.ogg",
            "music/battle.mp3",
        ),
    }

    path = _cari_file_audio(track_map.get(nama_track, ()))
    if not path:
        return

    try:
        pygame.mixer.music.load(path)
        pygame.mixer.music.set_volume(volume)
        pygame.mixer.music.play(-1)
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

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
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
