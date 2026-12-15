import math
import os
import random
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
    os.path.join(PARENT_DIR, "assets"),
    os.path.join(CURRENT_DIR, "assets"),
    os.path.join(CURRENT_DIR, "Main.py", "assets"),
]
DEFAULT_ASSETS_DIR = next(
    (p for p in CANDIDATE_ASSETS if os.path.exists(p)),
    os.path.join(PARENT_DIR, "assets"),
)

# ==============================================================================
# [1] DATA AREA, MONSTER 1-19 BERURUTAN, & SOAL PER LEVEL
# ==============================================================================
NAMA_AREA_LEVEL = {
    1: "Area 1: Greenwood Forest",
    2: "Area 2: Whispering Woods",
    3: "Area 3: Ruined Citadel",
    4: "Area 4: Volcanic Pass",
    5: "Area 5: Boss Arena",
}

TARGET_KILL_LEVEL = {
    1: 3,
    2: 4,
    3: 5,
    4: 6,
    5: 1,
}

# Daftar monster berurutan dari monster1.png s.d. monster19.png (tanpa diacak)
MONSTER_1_19 = [
    {"no": 1,  "nama": "Horned Goblin",        "hp": 80,  "hp_max": 80,  "attack": 12, "gold": 20, "sprite": "monster1.png"},
    {"no": 2,  "nama": "Forest Slime",         "hp": 70,  "hp_max": 70,  "attack": 10, "gold": 18, "sprite": "monster2.png"},
    {"no": 3,  "nama": "Wild Boar",            "hp": 95,  "hp_max": 95,  "attack": 14, "gold": 25, "sprite": "monster3.png"},
    {"no": 4,  "nama": "Moss Golem",           "hp": 110, "hp_max": 110, "attack": 15, "gold": 28, "sprite": "monster4.png"},
    {"no": 5,  "nama": "Venom Wolf",           "hp": 120, "hp_max": 120, "attack": 16, "gold": 30, "sprite": "monster5.png"},
    {"no": 6,  "nama": "Skeletal Knight",      "hp": 140, "hp_max": 140, "attack": 18, "gold": 35, "sprite": "monster6.png"},
    {"no": 7,  "nama": "Shadow Stalker",       "hp": 130, "hp_max": 130, "attack": 17, "gold": 32, "sprite": "monster7.png"},
    {"no": 8,  "nama": "Magma Wyvern",         "hp": 150, "hp_max": 150, "attack": 20, "gold": 40, "sprite": "monster8.png"},
    {"no": 9,  "nama": "Dark Knight",          "hp": 200, "hp_max": 200, "attack": 22, "gold": 45, "sprite": "monster9.png"},
    {"no": 10, "nama": "Venom Arachnid",       "hp": 180, "hp_max": 180, "attack": 20, "gold": 42, "sprite": "monster10.png"},
    {"no": 11, "nama": "Stone Gargoyle",       "hp": 220, "hp_max": 220, "attack": 24, "gold": 50, "sprite": "monster11.png"},
    {"no": 12, "nama": "Flame Imp",            "hp": 190, "hp_max": 190, "attack": 21, "gold": 48, "sprite": "monster12.png"},
    {"no": 13, "nama": "Crypt Ghoul",          "hp": 210, "hp_max": 210, "attack": 23, "gold": 52, "sprite": "monster13.png"},
    {"no": 14, "nama": "Horned Minotaur",      "hp": 280, "hp_max": 280, "attack": 26, "gold": 65, "sprite": "monster14.png"},
    {"no": 15, "nama": "Frost Elemental",      "hp": 290, "hp_max": 290, "attack": 27, "gold": 68, "sprite": "monster15.png"},
    {"no": 16, "nama": "Three-Headed Chimera", "hp": 310, "hp_max": 310, "attack": 29, "gold": 75, "sprite": "monster16.png"},
    {"no": 17, "nama": "Cyclops Brute",        "hp": 300, "hp_max": 300, "attack": 28, "gold": 72, "sprite": "monster17.png"},
    {"no": 18, "nama": "Manticore Beast",      "hp": 320, "hp_max": 320, "attack": 30, "gold": 80, "sprite": "monster18.png"},
    {"no": 19, "nama": "Infernal Dragon Boss", "hp": 750, "hp_max": 750, "attack": 40, "gold": 300, "sprite": "monster19.png", "is_boss": True},
]

MUSUH_PER_LEVEL = {
    1: MONSTER_1_19[0:4],
    2: MONSTER_1_19[4:8],
    3: MONSTER_1_19[8:12],
    4: MONSTER_1_19[12:18],
    5: [MONSTER_1_19[18]],
}

SOAL_PER_LEVEL = {
    1: [
        {"soal": "27 + 18 = ?", "jawaban": 45},
        {"soal": "34 + 29 = ?", "jawaban": 63},
        {"soal": "48 + 25 = ?", "jawaban": 73},
        {"soal": "56 + 37 = ?", "jawaban": 93},
        {"soal": "42 + 39 = ?", "jawaban": 81},
        {"soal": "67 + 28 = ?", "jawaban": 95},
        {"soal": "19 + 36 = ?", "jawaban": 55},
        {"soal": "53 + 24 = ?", "jawaban": 77},
        {"soal": "38 + 46 = ?", "jawaban": 84},
        {"soal": "75 + 17 = ?", "jawaban": 92},
        {"soal": "26 + 43 = ?", "jawaban": 69},
        {"soal": "61 + 27 = ?", "jawaban": 88},
    ],
    2: [
        {"soal": "125 - 48 = ?", "jawaban": 77},
        {"soal": "94 - 37 = ?", "jawaban": 57},
        {"soal": "140 - 65 = ?", "jawaban": 75},
        {"soal": "112 - 46 = ?", "jawaban": 66},
        {"soal": "160 - 72 = ?", "jawaban": 88},
        {"soal": "135 - 59 = ?", "jawaban": 76},
        {"soal": "184 - 97 = ?", "jawaban": 87},
        {"soal": "205 - 112 = ?", "jawaban": 93},
        {"soal": "85 + 37 - 24 = ?", "jawaban": 98},
        {"soal": "150 - 63 + 18 = ?", "jawaban": 105},
        {"soal": "96 + 28 - 45 = ?", "jawaban": 79},
        {"soal": "130 - 44 + 26 = ?", "jawaban": 112},
    ],
    3: [
        {"soal": "14 x 6 = ?", "jawaban": 84},
        {"soal": "18 x 7 = ?", "jawaban": 126},
        {"soal": "24 x 5 = ?", "jawaban": 120},
        {"soal": "19 x 8 = ?", "jawaban": 152},
        {"soal": "27 x 4 = ?", "jawaban": 108},
        {"soal": "32 x 6 = ?", "jawaban": 192},
        {"soal": "15 x 9 = ?", "jawaban": 135},
        {"soal": "28 x 7 = ?", "jawaban": 196},
        {"soal": "(16 x 5) + 34 = ?", "jawaban": 114},
        {"soal": "(25 x 7) - 35 = ?", "jawaban": 140},
        {"soal": "(12 x 9) + 42 = ?", "jawaban": 150},
        {"soal": "(22 x 8) - 18 = ?", "jawaban": 158},
    ],
    4: [
        {"soal": "360 : 4 = ?", "jawaban": 90},
        {"soal": "420 : 6 = ?", "jawaban": 70},
        {"soal": "640 : 8 = ?", "jawaban": 80},
        {"soal": "675 : 5 = ?", "jawaban": 135},
        {"soal": "840 : 7 = ?", "jawaban": 120},
        {"soal": "765 : 5 = ?", "jawaban": 153},
        {"soal": "588 : 6 = ?", "jawaban": 98},
        {"soal": "(144 : 12) x 7 = ?", "jawaban": 84},
        {"soal": "(225 : 15) x 7 = ?", "jawaban": 105},
        {"soal": "(180 : 4) + 68 = ?", "jawaban": 113},
        {"soal": "(360 : 5) + 56 = ?", "jawaban": 128},
        {"soal": "(480 : 6) x 2 - 16 = ?", "jawaban": 144},
    ],
    5: [
        {"soal": "(144 : 12) + (4 ^ 3) - 8 = ?", "jawaban": 68},
        {"soal": "(5 ^ 2 x 4) - (18 : 3) + 12 = ?", "jawaban": 106},
        {"soal": "(8 ^ 2) + (15 x 2) - 14 = ?", "jawaban": 80},
        {"soal": "(6 ^ 2 x 3) - (84 : 7) = ?", "jawaban": 96},
        {"soal": "(5 ^ 3) - (16 x 3) + 18 = ?", "jawaban": 95},
        {"soal": "(2 ^ 6) + (96 : 8) x 3 = ?", "jawaban": 100},
        {"soal": "(18 x 7) - (7 ^ 2) + 25 = ?", "jawaban": 102},
        {"soal": "(3 ^ 4) + (135 : 9) x 2 = ?", "jawaban": 111},
        {"soal": "(12 ^ 2 : 6) + (9 x 8) - 11 = ?", "jawaban": 85},
        {"soal": "(7 ^ 2 x 2) - (108 : 9) + 28 = ?", "jawaban": 114},
        {"soal": "(4 ^ 3) + (11 x 4) - 18 = ?", "jawaban": 90},
        {"soal": "(9 ^ 2) + (160 : 8) x 2 - 9 = ?", "jawaban": 112},
    ],
}

BG_CANDIDATES_PER_LEVEL = {
    1: ("Background/area_1.jpeg", "Background/area_1.jpg", "Background/area_1.png", "Background/background1.jpeg", "Background/background1.png"),
    2: ("Background/area_2.png", "Background/area_2.jpeg", "Background/area_2.jpg", "Background/background2.jpeg", "Background/background2.png"),
    3: ("Background/area_3.png", "Background/area_3.jpeg", "Background/area_3.jpg", "Background/background3.jpeg", "Background/background3.png"),
    4: ("Background/area_4.png", "Background/area_4.jpeg", "Background/area_4.jpg", "Background/background1.jpeg"),
    5: ("Background/area_5.png", "Background/area_5.jpeg", "Background/area_5.jpg", "Background/background2.jpeg"),
}

FALLBACK_BG_COLORS = {
    1: (45, 85, 55),
    2: (68, 56, 38),
    3: (38, 66, 88),
    4: (66, 42, 78),
    5: (88, 32, 36),
}

HERO_LABELS = {
    "hero1": "KNIGHT",
    "hero2": "RANGER",
    "hero3": "ASSASSIN",
    "hero4": "MAGE",
}


# ==============================================================================
# [2] FUNGSI LOGIKA SOAL, ANTREAN MONSTER 1-19, & KOMBAT
# ==============================================================================
def _normalisasi_hero_id(nilai):
    if not nilai:
        return "hero1"
    k = str(nilai).strip().lower()
    mapping = {
        "hero1": "hero1", "1": "hero1", "knight": "hero1", "ksatria": "hero1",
        "hero2": "hero2", "2": "hero2", "ranger": "hero2", "pemanah": "hero2", "archer": "hero2",
        "hero3": "hero3", "3": "hero3", "assassin": "hero3", "assasin": "hero3", "pembunuh": "hero3", "rogue": "hero3",
        "hero4": "hero4", "4": "hero4", "mage": "hero4", "penyihir": "hero4", "wizard": "hero4",
    }
    return mapping.get(k, "hero1")


def buat_antrean_soal(level):
    """Menyiapkan antrean soal per level."""
    daftar = SOAL_PER_LEVEL.get(level) or SOAL_PER_LEVEL[1]
    antrean = [item.copy() for item in daftar]
    random.shuffle(antrean)
    return antrean


def ambil_soal(level, antrean=None):
    """Mengambil soal berikutnya dari antrean soal."""
    if antrean is not None:
        if len(antrean) == 0:
            antrean.extend(buat_antrean_soal(level))
        return antrean.pop(0)
    daftar = SOAL_PER_LEVEL.get(level) or SOAL_PER_LEVEL[1]
    return daftar[0].copy()


def buat_antrean_musuh(level=1):
    """Membuat antrean monster 1 s.d. 19 secara berurutan (tanpa diacak)."""
    mulai_idx_map = {1: 0, 2: 4, 3: 8, 4: 12, 5: 18}
    start_idx = mulai_idx_map.get(int(level or 1), 0)
    return [m.copy() for m in MONSTER_1_19[start_idx:]]


def ambil_musuh(level=1, antrean=None):
    """Mengambil monster berikutnya secara berurutan."""
    if antrean is not None:
        if len(antrean) == 0:
            antrean.extend(m.copy() for m in (MUSUH_PER_LEVEL.get(level) or MONSTER_1_19))
        return antrean.pop(0)
    daftar = MUSUH_PER_LEVEL.get(level) or MONSTER_1_19
    return daftar[0].copy()


def proses_serang(player, musuh, jawaban_user, kunci_jawaban):
    player.setdefault("kill_level", 0)
    player.setdefault("menang", False)
    logs = []
    is_boss = bool(musuh.get("is_boss"))

    if jawaban_user == kunci_jawaban:
        dmg_player = max(10, abs(int(kunci_jawaban)))
        musuh["hp"] -= dmg_player
        logs.append(f"Benar! Jawaban = {kunci_jawaban}")
        logs.append(f">> Serang {musuh['nama']} sebesar {dmg_player} DMG!")
    else:
        logs.append(f"Salah! Jawaban = {kunci_jawaban}. Meleset!")
        if is_boss:
            logs.append(f"!! {musuh['nama']} murka dan menyerang balik lebih keras!")

    if musuh["hp"] <= 0:
        musuh["hp"] = 0
        player["gold"] += musuh.get("gold", 10)
        player["kill"] += 1
        player["kill_level"] += 1
        logs.append(f"{musuh['nama']} kalah! +{musuh.get('gold', 10)} Gold.")

        target_level = TARGET_KILL_LEVEL.get(player["level"], 1)
        if player["kill_level"] >= target_level:
            if player["level"] < MAX_LEVEL:
                player["level"] += 1
                player["kill_level"] = 0
                player["hp_max"] += 25
                player["hp"] = min(player["hp_max"], player["hp"] + 30)
                logs.append(f"Naik ke {NAMA_AREA_LEVEL.get(player['level'], 'Level Baru')}!")
            else:
                player["menang"] = True
                logs.append("Boss Terakhir kalah! VICTORY!")
                return "tamat", logs

        return "menang", logs

    serangan_mentah = musuh.get("attack", 10) + random.randint(-2, 2)
    if is_boss and jawaban_user != kunci_jawaban:
        serangan_mentah = int(round(serangan_mentah * 1.5))
    dmg_musuh = max(1, serangan_mentah - player.get("defense", 0))
    player["hp"] -= dmg_musuh
    logs.append(f"<< {musuh['nama']} balas {dmg_musuh} DMG!")

    if player["hp"] <= 0:
        player["hp"] = 0
        logs.append("HP habis... GAME OVER!")
        return "kalah", logs

    return "lanjut", logs


def pakai_potion(player):
    if player.get("menang"):
        return False, "Permainan sudah tamat!"
    if player["hp"] <= 0:
        return False, "Kamu sudah gugur!"
    if player["hp"] >= player["hp_max"]:
        return False, "HP kamu sudah penuh!"
    if player["potion"] <= 0:
        return False, "Stok Potion habis!"

    player["potion"] -= 1
    player["hp"] = min(player["hp_max"], player["hp"] + 50)
    return True, f"Pakai Potion (+50 HP). HP: {player['hp']}/{player['hp_max']}"


def beli_potion(player):
    if player["gold"] >= 30:
        player["gold"] -= 30
        player["potion"] += 1
        return True, "Beli 1 Potion (-30 Gold)."
    return False, "Gold kurang! Butuh 30 Gold."


def upgrade_armor(player):
    if player["gold"] >= 35:
        player["gold"] -= 35
        player["defense"] += 3
        return True, f"Upgrade Armor! DEF jadi {player['defense']}."
    return False, "Gold kurang! Butuh 35 Gold."


# ==============================================================================
# [3] PEMUATAN ASET (BACKGROUND AREA, UI, HERO, MONSTER, & EFEK)
# ==============================================================================
def _cari_file(assets_dir, rel_paths):
    if isinstance(rel_paths, str):
        rel_paths = (rel_paths,)

    roots = []
    if assets_dir:
        roots.append(assets_dir)
    roots.extend(CANDIDATE_ASSETS)

    for root in roots:
        if not root or not os.path.exists(root):
            continue
        for rel in rel_paths:
            stem, ext = os.path.splitext(rel)
            exts = (ext, ".png", ".jpg", ".jpeg") if ext else (".png", ".jpg", ".jpeg")
            for e in exts:
                for cand in (stem + e, (stem + e).replace(" ", "_")):
                    full = os.path.join(root, cand)
                    if os.path.isfile(full):
                        return full

    target_stems = {
        os.path.splitext(os.path.basename(p).replace(" ", "_"))[0].lower()
        for p in rel_paths
    }
    for root in roots:
        if not root or not os.path.exists(root):
            continue
        for dirpath, _, filenames in os.walk(root):
            for fn in filenames:
                stem, _ = os.path.splitext(fn)
                if stem.replace(" ", "_").lower() in target_stems:
                    return os.path.join(dirpath, fn)
    return None


def _bersihkan_latar_putih(raw):
    if raw.get_width() < 4 or raw.get_height() < 4:
        return raw
    corner = raw.get_at((1, 1))
    if corner.a > 240 and (corner.r + corner.g + corner.b) > 700:
        cleaned = raw.copy()
        bg_r, bg_g, bg_b = corner.r, corner.g, corner.b
        px = pygame.PixelArray(cleaned)
        for y in range(cleaned.get_height()):
            for x in range(cleaned.get_width()):
                c = cleaned.unmap_rgb(px[x, y])
                if abs(c.r - bg_r) < 20 and abs(c.g - bg_g) < 20 and abs(c.b - bg_b) < 20:
                    px[x, y] = (0, 0, 0, 0)
        del px
        return cleaned
    return raw


def load_img(rel_paths, size=None, fallback_color=(180, 70, 70), assets_dir=None):
    full_path = _cari_file(assets_dir, rel_paths)
    if full_path:
        img = pygame.image.load(full_path).convert_alpha()
        img = _bersihkan_latar_putih(img)
        bbox = img.get_bounding_rect(min_alpha=15)
        if bbox.width > 0 and bbox.height > 0:
            img = img.subsurface(bbox).copy()
        if size:
            img = pygame.transform.smoothscale(img, size)
        return img
    surf = pygame.Surface(size or (96, 96), pygame.SRCALPHA)
    pygame.draw.rect(surf, fallback_color, surf.get_rect(), border_radius=8)
    return surf


def load_bg_for_level(level, size=(WIDTH, 430), assets_dir=None):
    candidates = BG_CANDIDATES_PER_LEVEL.get(level, BG_CANDIDATES_PER_LEVEL[1])
    full_path = _cari_file(assets_dir, candidates)
    if full_path:
        raw = pygame.image.load(full_path).convert()
        return pygame.transform.smoothscale(raw, size)

    surf = pygame.Surface(size)
    surf.fill(FALLBACK_BG_COLORS.get(level, (45, 85, 55)))
    return surf


def _simpan_progress_aman(akun, player):
    if not akun or not akun.get("user_id"):
        return
    try:
        import database as db
    except Exception:
        return

    score_val = player.get("kill", 0) * 100 + player.get("gold", 0)
    for fn_name in ("save_progress", "update_progress", "set_progress"):
        fn = getattr(db, fn_name, None)
        if callable(fn):
            try:
                fn(akun["user_id"], player["level"], score_val, player["hp"])
                return
            except Exception:
                pass


def _buat_opsi_pilihan(kunci):
    opsi_set = {kunci}
    variasi = [-15, -10, -7, -5, -3, -2, 2, 3, 5, 7, 10, 15]
    random.shuffle(variasi)

    for selisih in variasi:
        if len(opsi_set) >= 4:
            break
        pengecoh = kunci + selisih
        if pengecoh >= 0:
            opsi_set.add(pengecoh)

    tambah = 1
    while len(opsi_set) < 4:
        opsi_set.add(kunci + tambah)
        tambah += 1

    opsi = list(opsi_set)
    random.shuffle(opsi)
    return opsi


# ==============================================================================
# [4] KOMPONEN MODAL SOAL, OVERLAY GAME OVER / MENANG / TAMAT, & SPRITE
# ==============================================================================
class SoalModal:
    def __init__(self, width, height, font_lg, font_md, font_sm):
        self.width = width
        self.height = height
        self.font_lg = font_lg
        self.font_md = font_md
        self.font_sm = font_sm

        self.aktif = False
        self.teks_soal = ""
        self.opsi = []
        self.kunci = None
        self.antrean_per_level = {}

        self.box_rect = pygame.Rect(width // 2 - 310, height // 2 - 140, 620, 260)
        self.tombol_opsi = []

        w_btn, h_btn = 270, 52
        kiri_x = self.box_rect.x + 30
        kanan_x = self.box_rect.x + 320
        atas_y = self.box_rect.y + 108
        bawah_y = self.box_rect.y + 172

        for x, y in ((kiri_x, atas_y), (kanan_x, atas_y), (kiri_x, bawah_y), (kanan_x, bawah_y)):
            self.tombol_opsi.append(pygame.Rect(x, y, w_btn, h_btn))

    def _ambil_item_soal(self, level):
        if level not in self.antrean_per_level or not self.antrean_per_level[level]:
            self.antrean_per_level[level] = buat_antrean_soal(level)
        return ambil_soal(level, self.antrean_per_level[level])

    def buka(self, level):
        item = self._ambil_item_soal(level)
        if not item:
            return
        self.teks_soal = item["soal"]
        self.kunci = int(item["jawaban"])
        self.opsi = _buat_opsi_pilihan(self.kunci)
        self.aktif = True

    def tangani_event(self, event):
        if not self.aktif:
            return None

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for idx, rect in enumerate(self.tombol_opsi):
                if rect.collidepoint(event.pos):
                    jawaban = self.opsi[idx]
                    self.aktif = False
                    return jawaban

        if event.type == pygame.KEYDOWN:
            key_map = {
                pygame.K_1: 0, pygame.K_a: 0,
                pygame.K_2: 1, pygame.K_b: 1,
                pygame.K_3: 2, pygame.K_c: 2,
                pygame.K_4: 3, pygame.K_d: 3,
            }
            if event.key in key_map:
                idx = key_map[event.key]
                jawaban = self.opsi[idx]
                self.aktif = False
                return jawaban

        return None

    def gambar(self, surface):
        if not self.aktif:
            return

        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 145))
        surface.blit(overlay, (0, 0))

        pygame.draw.rect(surface, (22, 27, 38), self.box_rect, border_radius=10)
        pygame.draw.rect(surface, (218, 182, 102), self.box_rect, width=3, border_radius=10)

        judul = self.font_sm.render("MATH ATTACK! (Klik atau tekan 1-4 / A-D)", True, (245, 205, 95))
        surface.blit(judul, (self.box_rect.centerx - judul.get_width() // 2, self.box_rect.y + 16))

        soal_surf = self.font_md.render(self.teks_soal, True, (255, 255, 255))
        surface.blit(soal_surf, (self.box_rect.centerx - soal_surf.get_width() // 2, self.box_rect.y + 54))

        huruf = ["A", "B", "C", "D"]
        for idx, rect in enumerate(self.tombol_opsi):
            pygame.draw.rect(surface, (44, 56, 78), rect, border_radius=6)
            pygame.draw.rect(surface, (195, 168, 105), rect, width=2, border_radius=6)
            label = self.font_md.render(f"[{huruf[idx]}] {self.opsi[idx]}", True, (245, 248, 255))
            surface.blit(label, (rect.centerx - label.get_width() // 2, rect.centery - label.get_height() // 2))


class GameOverOverlay:
    def __init__(self, width, height, font_xl, font_md, font_sm):
        self.width = width
        self.height = height
        self.font_xl = font_xl
        self.font_md = font_md
        self.font_sm = font_sm
        self.aktif = False
        self.level_gagal = 1

        self.box = pygame.Rect(width // 2 - 330, height // 2 - 145, 660, 290)
        self.btn_ulangi = pygame.Rect(self.box.centerx - 235, self.box.bottom - 76, 220, 48)
        self.btn_exit = pygame.Rect(self.box.centerx + 15, self.box.bottom - 76, 220, 48)

    def buka(self, level_gagal):
        self.level_gagal = level_gagal
        self.aktif = True

    def tangani_event(self, event):
        if not self.aktif:
            return None

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_ulangi.collidepoint(event.pos):
                self.aktif = False
                return "ulangi_level"
            if self.btn_exit.collidepoint(event.pos):
                self.aktif = False
                return "exit"

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_r):
                self.aktif = False
                return "ulangi_level"
            if event.key == pygame.K_ESCAPE:
                self.aktif = False
                return "exit"

        return None

    def gambar(self, surface, mouse_pos):
        if not self.aktif:
            return

        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 185))
        surface.blit(overlay, (0, 0))

        pygame.draw.rect(surface, (34, 20, 22), self.box, border_radius=12)
        pygame.draw.rect(surface, (225, 92, 82), self.box, width=3, border_radius=12)

        t_go = self.font_xl.render("GAME OVER!", True, (255, 105, 95))
        t_pesan = self.font_md.render(
            f"HP kamu habis di Level {self.level_gagal}!",
            True,
            (255, 232, 225),
        )
        t_sub = self.font_sm.render(
            "Pilih ULANGI LEVEL untuk mencoba lagi atau EXIT ke Select Level.",
            True,
            (225, 215, 215),
        )

        surface.blit(t_go, (self.box.centerx - t_go.get_width() // 2, self.box.y + 24))
        surface.blit(t_pesan, (self.box.centerx - t_pesan.get_width() // 2, self.box.y + 82))
        surface.blit(t_sub, (self.box.centerx - t_sub.get_width() // 2, self.box.y + 120))

        for rect, teks, base_col, hover_col in (
            (self.btn_ulangi, "ULANGI LEVEL", (46, 118, 156), (66, 148, 192)),
            (self.btn_exit, "EXIT", (145, 42, 38), (186, 56, 50)),
        ):
            hov = rect.collidepoint(mouse_pos)
            pygame.draw.rect(surface, hover_col if hov else base_col, rect, border_radius=8)
            pygame.draw.rect(surface, (245, 210, 150), rect, width=2, border_radius=8)
            lbl = self.font_sm.render(teks, True, (255, 250, 240))
            surface.blit(lbl, (rect.centerx - lbl.get_width() // 2, rect.centery - lbl.get_height() // 2))


class LevelClearOverlay:
    def __init__(self, width, height, font_lg, font_md, font_sm):
        self.width = width
        self.height = height
        self.font_lg = font_lg
        self.font_md = font_md
        self.font_sm = font_sm
        self.aktif = False
        self.level_selesai = 1
        self.level_berikutnya = 2

        self.box = pygame.Rect(width // 2 - 330, height // 2 - 145, 660, 290)
        self.btn_lanjut = pygame.Rect(self.box.centerx - 235, self.box.bottom - 76, 220, 48)
        self.btn_exit = pygame.Rect(self.box.centerx + 15, self.box.bottom - 76, 220, 48)

    def buka(self, level_selesai, level_berikutnya):
        self.level_selesai = level_selesai
        self.level_berikutnya = level_berikutnya
        self.aktif = True

    def tangani_event(self, event):
        if not self.aktif:
            return None

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_lanjut.collidepoint(event.pos):
                self.aktif = False
                return "lanjut"
            if self.btn_exit.collidepoint(event.pos):
                self.aktif = False
                return "exit"

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.aktif = False
                return "lanjut"
            if event.key == pygame.K_ESCAPE:
                self.aktif = False
                return "exit"

        return None

    def gambar(self, surface, mouse_pos):
        if not self.aktif:
            return

        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 175))
        surface.blit(overlay, (0, 0))

        pygame.draw.rect(surface, (24, 28, 36), self.box, border_radius=12)
        pygame.draw.rect(surface, (224, 184, 92), self.box, width=3, border_radius=12)

        t_selamat = self.font_lg.render("MISI BERHASIL!", True, (125, 235, 155))
        t_pesan = self.font_md.render(
            f"Selamat! Kamu telah menyelesaikan misi Level {self.level_selesai}.",
            True,
            (250, 240, 210),
        )
        t_next = self.font_sm.render(
            f"Siap melangkah ke Level {self.level_berikutnya}?",
            True,
            (215, 222, 235),
        )

        surface.blit(t_selamat, (self.box.centerx - t_selamat.get_width() // 2, self.box.y + 26))
        surface.blit(t_pesan, (self.box.centerx - t_pesan.get_width() // 2, self.box.y + 78))
        surface.blit(t_next, (self.box.centerx - t_next.get_width() // 2, self.box.y + 116))

        for rect, teks, base_col, hover_col in (
            (self.btn_lanjut, f"LANJUT LEVEL {self.level_berikutnya}", (46, 126, 72), (66, 158, 94)),
            (self.btn_exit, "EXIT", (135, 44, 42), (172, 58, 54)),
        ):
            hov = rect.collidepoint(mouse_pos)
            pygame.draw.rect(surface, hover_col if hov else base_col, rect, border_radius=8)
            pygame.draw.rect(surface, (245, 218, 145), rect, width=2, border_radius=8)
            lbl = self.font_sm.render(teks, True, (255, 250, 235))
            surface.blit(lbl, (rect.centerx - lbl.get_width() // 2, rect.centery - lbl.get_height() // 2))


class VictoryOverlay:
    def __init__(self, width, height, font_xl, font_md, font_sm):
        self.width = width
        self.height = height
        self.font_xl = font_xl
        self.font_md = font_md
        self.font_sm = font_sm
        self.aktif = False
        self.btn_exit = pygame.Rect(width // 2 - 120, height // 2 + 105, 240, 48)

    def buka(self):
        self.aktif = True

    def tangani_event(self, event):
        if not self.aktif:
            return None

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_exit.collidepoint(event.pos):
                return "exit"

        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_ESCAPE):
            return "exit"

        return None

    def gambar(self, surface, mouse_pos, player, player_name):
        if not self.aktif:
            return

        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 190))
        surface.blit(overlay, (0, 0))

        box = pygame.Rect(self.width // 2 - 360, self.height // 2 - 170, 720, 340)
        pygame.draw.rect(surface, (26, 22, 18), box, border_radius=12)
        pygame.draw.rect(surface, (250, 212, 95), box, width=3, border_radius=12)

        t_vic = self.font_xl.render("VICTORY!", True, (255, 222, 96))
        t_sub = self.font_md.render(
            f"Selamat {player_name}! Kamu Menamatkan Dungeon of Numbers!",
            True,
            (255, 246, 214),
        )
        kata_1 = self.font_sm.render(
            "Setiap angka dan tantangan telah kamu taklukkan dengan ketelitian",
            True,
            (225, 230, 240),
        )
        kata_2 = self.font_sm.render(
            "dan keberanian sejati. Sang penjaga dungeon kini tunduk padamu!",
            True,
            (225, 230, 240),
        )
        ringkasan = self.font_sm.render(
            f"Total Kill: {player['kill']}   |   Gold: {player['gold']}G   |   DEF: {player['defense']}",
            True,
            (245, 205, 95),
        )

        surface.blit(t_vic, (box.centerx - t_vic.get_width() // 2, box.y + 22))
        surface.blit(t_sub, (box.centerx - t_sub.get_width() // 2, box.y + 74))
        surface.blit(kata_1, (box.centerx - kata_1.get_width() // 2, box.y + 118))
        surface.blit(kata_2, (box.centerx - kata_2.get_width() // 2, box.y + 142))
        surface.blit(ringkasan, (box.centerx - ringkasan.get_width() // 2, box.y + 182))

        hov = self.btn_exit.collidepoint(mouse_pos)
        pygame.draw.rect(surface, (182, 62, 54) if hov else (138, 44, 38), self.btn_exit, border_radius=8)
        pygame.draw.rect(surface, (250, 218, 130), self.btn_exit, width=2, border_radius=8)
        lbl = self.font_md.render("EXIT", True, (255, 250, 235))
        surface.blit(lbl, (self.btn_exit.centerx - lbl.get_width() // 2, self.btn_exit.centery - lbl.get_height() // 2))


class FighterSprite:
    def __init__(self, image, base_pos, facing=1, ring_img=None):
        self.image = image
        self.base_x, self.base_y = base_pos
        self.facing = facing
        self.ring_img = ring_img
        self.shake_timer = 0.0
        self.lunge_timer = 0.0
        self.x = float(self.base_x)
        self.y = float(self.base_y)

    def trigger_lunge(self):
        self.lunge_timer = 0.25

    def trigger_shake(self):
        self.shake_timer = 0.25

    def update(self, dt, elapsed):
        bob_y = math.sin(elapsed * 4.0) * 4.0

        if self.lunge_timer > 0:
            self.lunge_timer = max(0.0, self.lunge_timer - dt)
            progress = 1.0 - (self.lunge_timer / 0.25)
            lunge_mag = math.sin(progress * math.pi) * 35.0 * self.facing
        else:
            lunge_mag = 0.0

        if self.shake_timer > 0:
            self.shake_timer = max(0.0, self.shake_timer - dt)
            shake_x = math.sin(self.shake_timer * 65.0) * 8.0
        else:
            shake_x = 0.0

        self.x = self.base_x + lunge_mag + shake_x
        self.y = self.base_y + bob_y

    def draw(self, surface):
        rect = self.image.get_rect(center=(int(self.x), int(self.y)))
        if self.ring_img is not None:
            ring_rect = self.ring_img.get_rect(center=(int(self.x), rect.bottom - 6))
            surface.blit(self.ring_img, ring_rect)
        surface.blit(self.image, rect)


class FloatingNumber:
    def __init__(self, text, pos, font_dmg, color=(255, 240, 140), delay=0.0):
        self.text = str(text)
        self.x, self.y = float(pos[0]), float(pos[1])
        self.font_dmg = font_dmg
        self.color = color
        self.delay = delay
        self.life = 0.85
        self.max_life = 0.85

    def update(self, dt):
        if self.delay > 0:
            self.delay = max(0.0, self.delay - dt)
            return
        self.life = max(0.0, self.life - dt)
        self.y -= 36.0 * dt

    def draw(self, surface):
        if self.delay > 0 or self.life <= 0:
            return
        alpha = int(255 * (self.life / self.max_life))
        shadow = self.font_dmg.render(self.text, True, (15, 15, 20))
        txt = self.font_dmg.render(self.text, True, self.color)

        shadow_s = shadow.copy()
        shadow_s.set_alpha(alpha)
        txt_s = txt.copy()
        txt_s.set_alpha(alpha)

        surface.blit(shadow_s, (int(self.x) + 2, int(self.y) + 2))
        surface.blit(txt_s, (int(self.x), int(self.y)))


def spawn_damage_popups(popups, total_dmg, center_pos, font_dmg, color=(255, 242, 130)):
    if total_dmg <= 0:
        popups.append(FloatingNumber("0", center_pos, font_dmg, (210, 215, 225), delay=0.0))
        return

    if total_dmg >= 15:
        p1 = max(1, total_dmg // 3)
        p2 = max(1, total_dmg // 4)
        p3 = max(1, total_dmg - p1 - p2)
        parts = [p1, p2, p3]
    else:
        parts = [total_dmg]

    offsets = [(-22, -45), (28, -65), (6, -30)]
    for idx, val in enumerate(parts):
        ox, oy = offsets[idx % len(offsets)]
        popups.append(FloatingNumber(val, (center_pos[0] + ox, center_pos[1] + oy), font_dmg, color, delay=idx * 0.12))


def draw_hp_bar(surface, x, y, w, h, current, maximum, font_sm, label=""):
    pygame.draw.rect(surface, (25, 25, 30), (x, y, w, h), border_radius=4)
    ratio = 0 if maximum <= 0 else max(0.0, min(1.0, current / maximum))
    fill_w = int((w - 4) * ratio)
    color = (72, 199, 116) if ratio > 0.5 else ((245, 180, 40) if ratio > 0.25 else (225, 70, 70))
    if fill_w > 0:
        pygame.draw.rect(surface, color, (x + 2, y + 2, fill_w, h - 4), border_radius=3)
    pygame.draw.rect(surface, (210, 185, 120), (x, y, w, h), width=2, border_radius=4)
    if label:
        txt = font_sm.render(f"{label}: {current}/{maximum}", True, (255, 255, 255))
        surface.blit(txt, (x + 8, y + (h - txt.get_height()) // 2))


def draw_panel(surface, rect, plakat_raw=None):
    if plakat_raw is not None:
        scaled = pygame.transform.smoothscale(plakat_raw, rect.size)
        surface.blit(scaled, rect)
        return
    pygame.draw.rect(surface, (25, 23, 22), rect, border_radius=8)
    pygame.draw.rect(surface, (92, 67, 42), rect, width=5, border_radius=8)
    inner = rect.inflate(-10, -10)
    pygame.draw.rect(surface, (54, 46, 37), inner, border_radius=5)
    pygame.draw.rect(surface, (176, 139, 76), inner, width=2, border_radius=5)


def draw_action_button(surface, rect, label, icon, mouse_pos, font_sm, enabled=True):
    hovered = enabled and rect.collidepoint(mouse_pos)

    if not enabled:
        fill = (55, 53, 49)
        border = (105, 98, 82)
        text_color = (155, 148, 132)
    elif hovered:
        fill = (105, 76, 39)
        border = (255, 218, 132)
        text_color = (255, 239, 190)
    else:
        fill = (44, 43, 39)
        border = (184, 145, 79)
        text_color = (245, 231, 199)

    pygame.draw.rect(surface, (13, 12, 11), rect.move(0, 3), border_radius=7)
    pygame.draw.rect(surface, fill, rect, border_radius=7)
    pygame.draw.rect(surface, border, rect, width=2, border_radius=7)

    inner = rect.inflate(-8, -8)
    pygame.draw.rect(surface, (105, 83, 54), inner, width=1, border_radius=5)

    x_cursor = rect.x + 10
    if icon is not None:
        surface.blit(icon, (x_cursor, rect.centery - icon.get_height() // 2))
        x_cursor += icon.get_width() + 7
        available_width = rect.right - x_cursor - 10
    else:
        available_width = rect.width - 20

    label_surface = font_sm.render(label, True, text_color)
    if available_width > 0 and label_surface.get_width() > available_width:
        label_surface = pygame.transform.smoothscale(
            label_surface, (available_width, label_surface.get_height())
        )

    if icon is not None:
        text_x = x_cursor
    else:
        text_x = rect.centerx - label_surface.get_width() // 2

    surface.blit(label_surface, (text_x, rect.centery - label_surface.get_height() // 2))


# ==============================================================================
# [5] LOOP UTAMA PERTARUNGAN (jalankan_battle & main)
# ==============================================================================
def jalankan_battle(screen, clock, akun=None, start_level=1, assets_dir=None):
    if not pygame.font.get_init():
        pygame.font.init()

    font_sm = pygame.font.SysFont("consolas", 15, bold=True)
    font_md = pygame.font.SysFont("consolas", 20, bold=True)
    font_lg = pygame.font.SysFont("consolas", 26, bold=True)
    font_xl = pygame.font.SysFont("georgia", 38, bold=True)
    font_dmg = pygame.font.SysFont("consolas", 24, bold=True)

    akun_data = dict(akun or {})
    player_name = str(akun_data.get("player_name") or akun_data.get("username") or "HERO").strip()[:16]
    hero_id = _normalisasi_hero_id(akun_data.get("hero_id", "hero1"))
    hero_label = akun_data.get("hero_label") or HERO_LABELS.get(hero_id, "KNIGHT")
    prog = akun_data.get("progress") or {}

    level_awal = max(1, min(MAX_LEVEL, int(start_level or prog.get("level") or 1)))
    hp_awal = max(1, min(100, int(prog.get("hp") or 100)))

    hero_img = load_img(
        (f"Character/{hero_id}.png", f"{hero_id}.png", "Character/hero1.png"),
        (155, 155),
        (70, 130, 210),
        assets_dir=assets_dir,
    )
    ring_img = load_img(
        ("UI/lingkaran_sihir.png", "lingkaran_sihir.png"),
        (135, 36),
        (235, 195, 85),
        assets_dir=assets_dir,
    )
    plakat_raw = load_img(
        ("UI/plakat_nama.png", "plakat_nama.png"),
        None,
        (54, 46, 37),
        assets_dir=assets_dir,
    )

    slash_img = load_img(
        ("Objects/battleeffect1.png", "UI/battleeffect1.png", "battleeffect1.png"),
        (125, 125),
        (255, 230, 120),
        assets_dir=assets_dir,
    )
    potion_icon = load_img(
        ("Objects/potion.png", "UI/potion.png", "potion.png"),
        (28, 28),
        (220, 60, 60),
        assets_dir=assets_dir,
    )
    armor_icon = load_img(
        ("Objects/armor.png", "UI/armor.png", "armor.png"),
        (28, 28),
        (140, 155, 175),
        assets_dir=assets_dir,
    )
    sword_icon = load_img(
        ("Objects/pedang.png", "UI/pedang.png", "pedang.png"),
        (28, 28),
        (200, 210, 225),
        assets_dir=assets_dir,
    )
    buy_potion_icon = load_img(
        ("Objects/buy_potion.png", "UI/buy_potion.png", "buy_potion.png"),
        (28, 28),
        (235, 155, 55),
        assets_dir=assets_dir,
    )
    exit_icon = load_img(
        ("UI/exit.png", "Objects/exit.png", "exit.png"),
        (24, 24),
        (175, 52, 46),
        assets_dir=assets_dir,
    )

    player = {
        "hp": hp_awal,
        "hp_max": 100,
        "defense": 0,
        "potion": 1,
        "gold": 50,
        "kill": 0,
        "kill_level": 0,
        "level": level_awal,
        "menang": False,
        "hero_id": hero_id,
        "hero_label": hero_label,
        "player_name": player_name,
    }

    def _keluar_ke_level_select():
        _simpan_progress_aman(akun_data, player)
        akun_terbaru = dict(akun_data)
        prog_terbaru = dict(akun_terbaru.get("progress") or {})
        prog_terbaru["level"] = player["level"]
        prog_terbaru["hp"] = player["hp"]
        akun_terbaru["progress"] = prog_terbaru
        return {
            "action": "exit",
            "goto": "level_select",
            "level": player["level"],
            "player": player,
            "akun": akun_terbaru,
        }

    def _muat_sprite_musuh(m):
        spr_file = m.get("sprite", "monster1.png")
        ukuran = (170, 170) if m.get("is_boss") else (155, 155)
        return load_img(
            (f"Enemies/{spr_file}", spr_file, "Enemies/monster1.png"),
            ukuran,
            (95, 175, 75),
            assets_dir=assets_dir,
        )

    def _muat_ulang_level(lv_target):
        nonlocal bg_img, antrean, musuh
        player["level"] = lv_target
        player["kill_level"] = 0
        player["menang"] = False
        player["hp"] = player["hp_max"]
        bg_img = load_bg_for_level(lv_target, (WIDTH, 430), assets_dir=assets_dir)
        antrean = buat_antrean_musuh(lv_target)
        musuh = ambil_musuh(lv_target, antrean)
        monster_sprite.image = _muat_sprite_musuh(musuh)

    bg_img = load_bg_for_level(player["level"], (WIDTH, 430), assets_dir=assets_dir)
    antrean = buat_antrean_musuh(player["level"])
    musuh = ambil_musuh(player["level"], antrean)
    monster_img = _muat_sprite_musuh(musuh)

    hero_sprite = FighterSprite(hero_img, (395, 315), facing=1, ring_img=ring_img)
    monster_sprite = FighterSprite(monster_img, (625, 315), facing=-1, ring_img=ring_img)
    modal = SoalModal(WIDTH, HEIGHT, font_lg, font_md, font_sm)
    gameover_overlay = GameOverOverlay(WIDTH, HEIGHT, font_xl, font_md, font_sm)
    clear_overlay = LevelClearOverlay(WIDTH, HEIGHT, font_lg, font_md, font_sm)
    victory_overlay = VictoryOverlay(WIDTH, HEIGHT, font_xl, font_md, font_sm)
    popups = []

    pending_next_level = None

    logs = [
        f">> {player_name} ({hero_label}) masuk Lv.{player['level']}!",
        f">> {musuh['nama']} muncul! Klik ATTACK.",
    ]
    slash_timer = 0.0
    elapsed = 0.0

    btn_attack = pygame.Rect(28, 462, 156, 58)
    btn_potion = pygame.Rect(194, 462, 156, 58)
    btn_armor = pygame.Rect(28, 536, 156, 58)
    btn_shop_potion = pygame.Rect(194, 536, 156, 58)
    btn_exit = pygame.Rect(884, 452, 112, 34)

    while True:
        dt = clock.tick(60) / 1000.0
        elapsed += dt
        if slash_timer > 0:
            slash_timer = max(0.0, slash_timer - dt)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return _keluar_ke_level_select()

            if gameover_overlay.aktif:
                aksi_go = gameover_overlay.tangani_event(event)
                if aksi_go == "exit":
                    return _keluar_ke_level_select()
                if aksi_go == "ulangi_level":
                    lv_ulang = gameover_overlay.level_gagal
                    modal.antrean_per_level.pop(lv_ulang, None)
                    _muat_ulang_level(lv_ulang)
                    _simpan_progress_aman(akun_data, player)
                    logs.append(f">> Mengulang Level {lv_ulang}! {musuh['nama']} muncul.")
                continue

            if victory_overlay.aktif:
                aksi_vic = victory_overlay.tangani_event(event)
                if aksi_vic == "exit":
                    return _keluar_ke_level_select()
                continue

            if clear_overlay.aktif:
                aksi_clr = clear_overlay.tangani_event(event)
                if aksi_clr == "exit":
                    return _keluar_ke_level_select()
                if aksi_clr == "lanjut" and pending_next_level is not None:
                    level_baru = pending_next_level
                    pending_next_level = None

                    bg_img = load_bg_for_level(level_baru, (WIDTH, 430), assets_dir=assets_dir)
                    if level_baru == MAX_LEVEL:
                        antrean = buat_antrean_musuh(level_baru)
                    musuh = ambil_musuh(level_baru, antrean)
                    monster_sprite.image = _muat_sprite_musuh(musuh)
                    logs.append(f">> Memasuki Level {level_baru}: {musuh['nama']} muncul!")
                continue

            jawaban_user = modal.tangani_event(event)
            if jawaban_user is not None:
                kunci_jawaban = modal.kunci
                modal.kunci = None
                hp_musuh_sebelum = musuh["hp"]
                hp_player_sebelum = player["hp"]
                level_sebelum = player["level"]

                status, new_logs = proses_serang(player, musuh, jawaban_user, kunci_jawaban)
                logs.extend(new_logs)

                if musuh["hp"] < hp_musuh_sebelum:
                    dmg_ke_musuh = hp_musuh_sebelum - musuh["hp"]
                    hero_sprite.trigger_lunge()
                    monster_sprite.trigger_shake()
                    slash_timer = 0.25
                    spawn_damage_popups(
                        popups,
                        dmg_ke_musuh,
                        (monster_sprite.base_x, monster_sprite.base_y),
                        font_dmg,
                        (255, 240, 120),
                    )

                if player["hp"] < hp_player_sebelum:
                    dmg_ke_player = hp_player_sebelum - player["hp"]
                    monster_sprite.trigger_lunge()
                    hero_sprite.trigger_shake()
                    spawn_damage_popups(
                        popups,
                        dmg_ke_player,
                        (hero_sprite.base_x, hero_sprite.base_y),
                        font_dmg,
                        (255, 115, 115),
                    )

                _simpan_progress_aman(akun_data, player)

                if status == "kalah":
                    gameover_overlay.buka(player["level"])
                elif status == "tamat":
                    victory_overlay.buka()
                elif status == "menang":
                    if player["level"] != level_sebelum:
                        pending_next_level = player["level"]
                        clear_overlay.buka(level_sebelum, pending_next_level)
                    else:
                        musuh = ambil_musuh(player["level"], antrean)
                        monster_sprite.image = _muat_sprite_musuh(musuh)
                        logs.append(f">> Musuh baru: {musuh['nama']}!")

            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and not modal.aktif
                and not gameover_overlay.aktif
                and not clear_overlay.aktif
                and not victory_overlay.aktif
            ):
                pos = event.pos
                if btn_exit.collidepoint(pos):
                    return _keluar_ke_level_select()
                if btn_attack.collidepoint(pos) and not player["menang"] and player["hp"] > 0:
                    modal.buka(player["level"])
                elif btn_potion.collidepoint(pos):
                    _, msg = pakai_potion(player)
                    logs.append(msg)
                elif btn_armor.collidepoint(pos):
                    _, msg = upgrade_armor(player)
                    logs.append(msg)
                elif btn_shop_potion.collidepoint(pos):
                    _, msg = beli_potion(player)
                    logs.append(msg)

        hero_sprite.update(dt, elapsed)
        monster_sprite.update(dt, elapsed)

        for p in popups:
            p.update(dt)
        popups = [p for p in popups if p.life > 0]

        screen.blit(bg_img, (0, 0))

        draw_hp_bar(
            screen,
            16,
            14,
            220,
            20,
            player["hp"],
            player["hp_max"],
            font_sm,
            f"{player_name} ({hero_label})",
        )
        draw_hp_bar(
            screen,
            WIDTH - 226,
            14,
            210,
            20,
            max(0, musuh["hp"]),
            musuh.get("hp_max", musuh["hp"]),
            font_sm,
            musuh["nama"],
        )

        area_name = NAMA_AREA_LEVEL.get(player["level"], f"AREA {player['level']}")
        target_kill = TARGET_KILL_LEVEL.get(player["level"], 1)
        top_box = pygame.Rect(312, 14, 400, 56)
        draw_panel(screen, top_box)
        t1 = font_md.render(area_name.upper(), True, (250, 225, 140))
        t2 = font_sm.render(
            f"TARGET KILL: {player['kill_level']}/{target_kill} MONSTERS", True, (220, 230, 240)
        )
        screen.blit(t1, (top_box.centerx - t1.get_width() // 2, top_box.y + 8))
        screen.blit(t2, (top_box.centerx - t2.get_width() // 2, top_box.y + 32))

        hero_sprite.draw(screen)
        monster_sprite.draw(screen)

        if slash_timer > 0:
            s_rect = slash_img.get_rect(center=(int(monster_sprite.x), int(monster_sprite.y)))
            screen.blit(slash_img, s_rect)

        for p in popups:
            p.draw(screen)

        draw_hp_bar(screen, 310, 205, 170, 22, player["hp"], player["hp_max"], font_sm, hero_label)
        draw_hp_bar(
            screen,
            540,
            205,
            170,
            22,
            max(0, musuh["hp"]),
            musuh.get("hp_max", musuh["hp"]),
            font_sm,
            musuh["nama"],
        )

        bar_rect = pygame.Rect(0, 430, WIDTH, HEIGHT - 430)
        pygame.draw.rect(screen, (26, 22, 18), bar_rect)
        pygame.draw.line(screen, (175, 140, 78), (0, 430), (WIDTH, 430), 3)

        left_panel = pygame.Rect(14, 440, 352, 188)
        mid_panel = pygame.Rect(376, 440, 272, 188)
        right_panel = pygame.Rect(658, 440, 352, 188)

        draw_panel(screen, left_panel)
        draw_panel(screen, mid_panel)
        draw_panel(screen, right_panel)

        mouse_pos = pygame.mouse.get_pos()
        tombol_items = [
            (btn_attack, "ATTACK", sword_icon),
            (btn_potion, f"POTION x{player['potion']}", potion_icon),
            (btn_armor, "ARMOR 35G", armor_icon),
            (btn_shop_potion, "BUY POTION  30G", buy_potion_icon),
        ]

        controls_enabled = not (modal.aktif or gameover_overlay.aktif or clear_overlay.aktif or victory_overlay.aktif)
        for rect, label, icon in tombol_items:
            draw_action_button(
                screen, rect, label, icon, mouse_pos, font_sm,
                enabled=controls_enabled
            )

        draw_action_button(
            screen,
            btn_exit,
            "EXIT",
            exit_icon,
            mouse_pos,
            font_sm,
            enabled=controls_enabled,
        )

        draw_hp_bar(
            screen,
            mid_panel.x + 20,
            mid_panel.y + 22,
            mid_panel.width - 40,
            24,
            player["hp"],
            player["hp_max"],
            font_sm,
            "HP",
        )
        stats_lines = [
            f"PLAYER : {player_name}",
            f"HERO   : {hero_label} | LV.{player['level']}",
            f"GOLD   : {player['gold']}G | DEF:{player['defense']}",
            f"KILL   : {player['kill']} ({player['kill_level']}/{target_kill})",
        ]
        for idx, line in enumerate(stats_lines):
            st = font_sm.render(line[:30], True, (244, 225, 188))
            screen.blit(st, (mid_panel.x + 20, mid_panel.y + 60 + idx * 25))

        for idx, log_line in enumerate(logs[-3:]):
            lt = font_sm.render(log_line[:39], True, (238, 231, 213))
            screen.blit(lt, (right_panel.x + 18, right_panel.y + 52 + idx * 36))

        modal.gambar(screen)
        gameover_overlay.gambar(screen, mouse_pos)
        clear_overlay.gambar(screen, mouse_pos)
        victory_overlay.gambar(screen, mouse_pos, player, player_name)
        pygame.display.flip()


def _muat_fungsi_level_select():
    for mod_name in ("level_select", "select_level", "level"):
        try:
            mod = __import__(mod_name)
            for fn_name in ("jalankan_level_select", "main_level_select", "level_select_screen"):
                fn = getattr(mod, fn_name, None)
                if callable(fn):
                    return fn
        except Exception:
            pass
    return None


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Dungeon of Numbers - RPG Battle")
    clock = pygame.time.Clock()

    level_sekarang = 1
    akun_aktif = None
    fn_level_select = _muat_fungsi_level_select()

    while True:
        hasil = jalankan_battle(
            screen,
            clock,
            akun=akun_aktif,
            start_level=level_sekarang,
            assets_dir=DEFAULT_ASSETS_DIR,
        )
        if hasil and hasil.get("akun"):
            akun_aktif = hasil["akun"]

        if hasil and hasil.get("goto") == "level_select" and callable(fn_level_select):
            try:
                lv_hasil = fn_level_select(
                    screen,
                    clock,
                    akun=akun_aktif,
                    assets_dir=DEFAULT_ASSETS_DIR,
                )
                if isinstance(lv_hasil, int) and 1 <= lv_hasil <= MAX_LEVEL:
                    level_sekarang = lv_hasil
                    continue
                if isinstance(lv_hasil, dict):
                    if lv_hasil.get("action") == "quit":
                        break
                    if lv_hasil.get("akun"):
                        akun_aktif = lv_hasil["akun"]
                    if lv_hasil.get("level"):
                        level_sekarang = max(1, min(MAX_LEVEL, int(lv_hasil["level"])))
                    continue
            except TypeError:
                pass

        break

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main() 
