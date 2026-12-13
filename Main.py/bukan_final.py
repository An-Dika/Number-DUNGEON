import os
import sys
import pygame

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)
for p in (CURRENT_DIR, PARENT_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

from intro import jalankan_intro
from main_menu import HERO_LABELS, jalankan_main_menu, normalisasi_hero_id
from level_select import jalankan_level_select
from DON_mentah import jalankan_battle

WIDTH, HEIGHT = 1024, 640


def _cari_assets():
    for cand in (
        os.path.join(PARENT_DIR, "assets"),
        os.path.join(CURRENT_DIR, "assets"),
    ):
        if os.path.exists(cand):
            return cand
    return None


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Dungeon of Numbers")
    clock = pygame.time.Clock()
    assets_dir = _cari_assets()

    # 1. Login / Buat Akun
    akun = jalankan_intro(screen, clock, WIDTH, HEIGHT, assets_dir)

    while True:
        # 2. Pilih Avatar, Hero, dan Nama Player
        menu_res = jalankan_main_menu(screen, clock, WIDTH, HEIGHT, assets_dir, akun)
        if menu_res.get("action") == "exit":
            break

        akun.update(menu_res.get("akun") or {})
        hero_id = normalisasi_hero_id(menu_res.get("hero_id") or akun.get("hero_id"))
        akun["hero_id"] = hero_id
        akun["hero_label"] = menu_res.get("hero_label") or HERO_LABELS[hero_id]
        akun["username"] = menu_res.get("username") or akun.get("username")

        # 3. Pilih Level 1 - 5
        max_lv = max(1, min(5, int((akun.get("progress") or {}).get("level") or 1)))
        # Jika mau semua level 1-5 langsung bisa diklik saat testing, pakai max_unlocked_level=5
        lv_res = jalankan_level_select(
            screen,
            clock,
            WIDTH,
            HEIGHT,
            assets_dir,
            akun,
            max_unlocked_level=5,
        )
        if lv_res.get("action") == "exit":
            break
        if lv_res.get("action") == "back_to_menu":
            continue

        if lv_res.get("action") == "play_level":
            akun.update(lv_res.get("akun") or {})
            level_pilihan = lv_res.get("level", 1)

            # 4. Masuk Battle dengan hero & level yang sudah dipilih
            battle_res = jalankan_battle(
                screen,
                clock,
                akun=akun,
                start_level=level_pilihan,
                assets_dir=assets_dir,
            )
            if battle_res.get("action") == "exit":
                break

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()