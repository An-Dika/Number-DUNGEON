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

_SFX_KLIK = None
_SFX_PILIH = None


def _pastikan_mixer():
    if not pygame.mixer.get_init():
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)


def _cari_mp3(kandidat_rel):
    roots = [ASSETS_DIR, CURRENT_DIR, PARENT_DIR, os.path.join(ASSETS_DIR, "UI")]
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

    path_klik = cari_sfx_klik_mp3()
    if path_klik:
        _SFX_KLIK = pygame.mixer.Sound(path_klik)
        _SFX_KLIK.set_volume(0.8)

    path_pilih = cari_sfx_pilih_mp3()
    if path_pilih:
        _SFX_PILIH = pygame.mixer.Sound(path_pilih)
        _SFX_PILIH.set_volume(0.85)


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
    path_audio = cari_file_backsound()
    if not path_audio:
        return None
    pygame.mixer.music.load(path_audio)
    pygame.mixer.music.set_volume(volume)
    pygame.mixer.music.play(loop)
    return path_audio


def putar_bgm(nama_track=None, volume=0.35, loop=-1):
    if not pygame.mixer.music.get_busy():
        return mulai_backsound(volume=volume, loop=loop)
    return None


def hentikan_backsound():
    if pygame.mixer.get_init():
        pygame.mixer.music.stop()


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
