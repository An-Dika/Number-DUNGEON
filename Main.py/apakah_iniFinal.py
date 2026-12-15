import importlib
import importlib.util
import os
import sys
import pygame

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)

for p in (CURRENT_DIR, PARENT_DIR):
    if p and os.path.isdir(p) and p not in sys.path:
        sys.path.insert(0, p)

WIDTH, HEIGHT = 1024, 640
MAX_LEVEL = 5

CANDIDATE_ASSETS = [
    os.path.join(CURRENT_DIR, "assets"),
    os.path.join(PARENT_DIR, "assets"),
]
ASSETS_DIR = next(
    (p for p in CANDIDATE_ASSETS if os.path.isdir(p)),
    os.path.join(PARENT_DIR, "assets"),
)


# ==============================================================================
# [1] PENGATURAN BACKSOUND (PYGAME.MIXER.MUSIC)
# ==============================================================================
def cari_file_backsound(assets_dir=ASSETS_DIR, base_dir=CURRENT_DIR, parent_dir=PARENT_DIR):
    kandidat_rel = [
        os.path.join("UI", "backsound.mp3"),
        "converted_V1.mp3",
        os.path.join("assets", "converted_V1.mp3"),
        os.path.join("assets", "UI", "backsound.mp3"),
        "backsound.mp3",
    ]
    roots = []
    for folder in (assets_dir, base_dir, parent_dir):
        if folder and os.path.isdir(folder) and folder not in roots:
            roots.append(folder)

    for root in roots:
        for rel in kandidat_rel:
            full_path = os.path.join(root, rel)
            if os.path.isfile(full_path):
                return full_path
    return None


def mulai_backsound(volume=0.35, loop=-1):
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


def putar_bgm(nama_track=None, volume=0.35, loop=-1):
    """Kompatibel jika ada pemanggilan putar_bgm(...) dari alur game."""
    if not pygame.mixer.music.get_busy():
        return mulai_backsound(volume=volume, loop=loop)
    return None


def hentikan_backsound():
    if pygame.mixer.get_init():
        try:
            pygame.mixer.music.stop()
        except pygame.error:
            pass


# ==============================================================================
# [2] PEMUAT MODUL OTOMATIS (PERUBAHAN DI TIAP FILE LANGSUNG TERBACA)
# ==============================================================================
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
    roots = [CURRENT_DIR, PARENT_DIR]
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
    roots = [CURRENT_DIR, PARENT_DIR]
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

    # Cek gameplay.py hanya jika benar-benar punya fungsi jalankan_battle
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


# ==============================================================================
# [3] ALUR UTAMA GAME (INTRO -> MAIN MENU -> LEVEL SELECT -> GAMEPLAY)
# ==============================================================================
def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Dungeon of Numbers")
    clock = pygame.time.Clock()

    mulai_backsound(volume=0.35, loop=-1)

    intro_mod = _cari_dan_muat_modul("intro")
    main_menu_mod = _cari_dan_muat_modul("main_menu")
    level_select_mod = _cari_dan_muat_modul("level_select")
    gameplay_mod = _import_gameplay()

    halaman = "intro"
    akun_aktif = None
    level_terpilih = 1

    while True:
        # 1. INTRO (LOGIN / REGISTER)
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

        # 2. MAIN MENU -> EXIT keluar dari permainan
        elif halaman == "main_menu":
            if main_menu_mod is None or not callable(getattr(main_menu_mod, "jalankan_main_menu", None)):
                _keluar_aplikasi()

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
            else:
                _keluar_aplikasi()

        # 3. LEVEL SELECT -> EXIT kembali ke Main Menu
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
                level_terpilih = max(
                    1, min(MAX_LEVEL, int((hasil_lv or {}).get("level") or 1))
                )
                halaman = "gameplay"
            else:
                akun_aktif = (hasil_lv or {}).get("akun") or akun_aktif
                halaman = "main_menu"

        # 4. GAMEPLAY -> EXIT kembali ke Level Select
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
