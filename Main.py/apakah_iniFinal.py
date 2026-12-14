# ==============================================================================
# [1] IMPORT MODUL & PENYIAPAN PATH FOLDER
# ==============================================================================
import json
import math
import os
import random
import sys
import pygame
# test commit
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)

for p in (CURRENT_DIR, PARENT_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

from database import get_progress, init_db, login_user, register_user

WIDTH, HEIGHT = 1024, 640
MAX_LEVEL = 5
HANDLE_SIZE = 12
HARGA_POTION = 30

LAYOUT_INTRO_FILE = os.path.join(CURRENT_DIR, "layout_intro.json")
LAYOUT_MENU_FILE = os.path.join(CURRENT_DIR, "layout_main_menu.json")
LAYOUT_LEVEL_FILE = os.path.join(CURRENT_DIR, "layout_level_select.json")

CANDIDATE_ASSETS = [
    os.path.join(PARENT_DIR, "assets"),
    os.path.join(CURRENT_DIR, "assets"),
    os.path.join(CURRENT_DIR, "Main.py", "assets"),
]
DEFAULT_ASSETS_DIR = next(
    (p for p in CANDIDATE_ASSETS if os.path.exists(p)),
    os.path.join(PARENT_DIR, "assets"),
)

HERO_LABELS = {
    "hero1": "KNIGHT",
    "hero2": "RANGER",
    "hero3": "ASSASSIN",
    "hero4": "MAGE",
}


# ==============================================================================
# [2] FUNGSI BANTUAN (HELPER) PENCARIAN, PEMBERSIHAN, & PEMUATAN ASET
# ==============================================================================
def normalisasi_hero_id(nilai):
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


def _bersihkan_latar_putih(raw, toleransi=20):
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
                if abs(c.r - bg_r) < toleransi and abs(c.g - bg_g) < toleransi and abs(c.b - bg_b) < toleransi:
                    px[x, y] = (0, 0, 0, 0)
        del px
        return cleaned
    return raw


def _muat_crop(assets_dir, rel_paths):
    full = _cari_file(assets_dir, rel_paths)
    if not full:
        return None
    raw = pygame.image.load(full).convert_alpha()
    img = _bersihkan_latar_putih(raw, toleransi=20)
    bbox = img.get_bounding_rect(min_alpha=15)
    if bbox.width > 0 and bbox.height > 0:
        img = img.subsurface(bbox).copy()
    return img


def _muat_bg(assets_dir, rel_paths, size, fallback_color=(18, 24, 30)):
    full = _cari_file(assets_dir, rel_paths)
    if full:
        img = pygame.image.load(full).convert()
        return pygame.transform.smoothscale(img, size)
    surf = pygame.Surface(size)
    surf.fill(fallback_color)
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


# ==============================================================================
# [3] HALAMAN 1: LOGIN / BUAT AKUN (INTRO)
# ==============================================================================
class IntroLoginScreen:
    def __init__(self, width=WIDTH, height=HEIGHT, assets_dir=None, edit_layout=False):
        self.width = width
        self.height = height
        self.assets_dir = assets_dir
        self.edit_layout = edit_layout

        init_db()

        self.font_title = pygame.font.SysFont("georgia", 38, bold=True)
        self.font_md = pygame.font.SysFont("consolas", 18, bold=True)
        self.font_sm = pygame.font.SysFont("consolas", 14, bold=True)
        self.font_dbg = pygame.font.SysFont("consolas", 12, bold=True)

        self.bg_img = _muat_bg(
            self.assets_dir,
            (
                "Background/background1.png",
                "Background/background1.jpg",
                "Background/background1.jpeg",
                "Background/intro_bg.png",
                "Background/area_1.jpeg",
            ),
            (self.width, self.height),
            (22, 28, 34),
        )

        emblem_w, emblem_h = 560, 140
        self.emblem_rect = pygame.Rect((self.width - emblem_w) // 2, 14, emblem_w, emblem_h)

        card_w, card_h = 430, 410
        self.card_rect = pygame.Rect((self.width - card_w) // 2, 168, card_w, card_h)

        btn_w, btn_h = 240, 48
        self.submit_rect = pygame.Rect(
            self.card_rect.centerx - btn_w // 2,
            self.card_rect.y + 270,
            btn_w,
            btn_h,
        )

        input_w, input_h = 260, 38
        input_x = self.card_rect.centerx - input_w // 2
        self.user_rect = pygame.Rect(input_x, self.card_rect.y + 126, input_w, input_h)
        self.pass_rect = pygame.Rect(input_x, self.card_rect.y + 202, input_w, input_h)

        self.toggle_rect = pygame.Rect(
            self.card_rect.centerx - 175,
            self.card_rect.y + 330,
            350,
            26,
        )

        self.title_text_rect = pygame.Rect(self.emblem_rect.centerx - 210, self.emblem_rect.bottom - 44, 420, 44)
        self.header_text_rect = pygame.Rect(self.card_rect.centerx - 110, self.card_rect.y + 52, 220, 32)
        self.lbl_user_rect = pygame.Rect(self.user_rect.x + 2, self.user_rect.y - 28, 140, 24)
        self.txt_user_rect = pygame.Rect(self.user_rect.x + 12, self.user_rect.y + 5, self.user_rect.w - 24, self.user_rect.h - 10)
        self.lbl_pass_rect = pygame.Rect(self.pass_rect.x + 2, self.pass_rect.y - 28, 140, 24)
        self.txt_pass_rect = pygame.Rect(self.pass_rect.x + 12, self.pass_rect.y + 5, self.pass_rect.w - 24, self.pass_rect.h - 10)
        self.btn_text_rect = pygame.Rect(self.submit_rect.x + 10, self.submit_rect.y + 8, self.submit_rect.w - 20, self.submit_rect.h - 16)
        self.toggle_text_rect = pygame.Rect(self.toggle_rect.x + 10, self.toggle_rect.y + 3, self.toggle_rect.w - 20, self.toggle_rect.h - 6)
        self.msg_text_rect = pygame.Rect(self.card_rect.centerx - 180, self.card_rect.y + 350, 360, 24)

        self._muat_layout_tersimpan()
        self._muat_gambar_ui()

        self.mode = "login"
        self.active_field = "username"
        self.username = ""
        self.password = ""
        self.pesan = ""
        self.pesan_warna = (165, 35, 30)

        self.dragging_name = None
        self.resizing_name = None
        self.selected_name = "TITLE_TXT"
        self.drag_offset = (0, 0)

    def _daftar_rects(self):
        return {
            "EMBLEM": self.emblem_rect,
            "CARD": self.card_rect,
            "USER": self.user_rect,
            "PASS": self.pass_rect,
            "BTN": self.submit_rect,
            "TOGGLE": self.toggle_rect,
            "TITLE_TXT": self.title_text_rect,
            "HEADER_TXT": self.header_text_rect,
            "LBL_USER": self.lbl_user_rect,
            "TXT_USER": self.txt_user_rect,
            "LBL_PASS": self.lbl_pass_rect,
            "TXT_PASS": self.txt_pass_rect,
            "BTN_TXT": self.btn_text_rect,
            "TOGGLE_TXT": self.toggle_text_rect,
            "MSG_TXT": self.msg_text_rect,
        }

    def _resize_handle_rect(self, rect):
        return pygame.Rect(rect.right - HANDLE_SIZE, rect.bottom - HANDLE_SIZE, HANDLE_SIZE, HANDLE_SIZE)

    def _muat_layout_tersimpan(self):
        if not os.path.exists(LAYOUT_INTRO_FILE):
            return
        try:
            with open(LAYOUT_INTRO_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            rects = self._daftar_rects()
            for nama, r in rects.items():
                if nama in data and len(data[nama]) == 4:
                    r.x, r.y, r.w, r.h = [int(v) for v in data[nama]]
        except Exception:
            pass

    def _simpan_layout(self):
        rects = self._daftar_rects()
        data = {nama: [r.x, r.y, r.w, r.h] for nama, r in rects.items()}
        try:
            with open(LAYOUT_INTRO_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

    def _muat_gambar_ui(self):
        self.emblem_img = self._load_img(("UI/judul_emblem.png", "Antarmuka/judul_emblem.png"), self.emblem_rect.size, None, True)
        self.card_img = self._load_img(("UI/kartu_login.png", "Antarmuka/kartu_login.png"), self.card_rect.size, None, True)
        self.btn_img = self._load_img(("UI/tombol_login.png", "Antarmuka/tombol_login.png"), self.submit_rect.size, None, True)

    def _load_img(self, rel_paths, size, fallback_color, convert_alpha=True):
        if size[0] <= 0 or size[1] <= 0:
            return None
        full = _cari_file(self.assets_dir, rel_paths)
        if full:
            raw = pygame.image.load(full)
            img = raw.convert_alpha() if convert_alpha else raw.convert()
            if convert_alpha:
                img = _bersihkan_latar_putih(img, toleransi=18)
            return pygame.transform.smoothscale(img, size)
        if fallback_color is None:
            return None
        surf = pygame.Surface(size, pygame.SRCALPHA if convert_alpha else 0)
        surf.fill(fallback_color)
        return surf

    def _set_pesan(self, teks, warna=(165, 35, 30)):
        self.pesan = teks
        self.pesan_warna = warna

    def _submit(self):
        init_db()
        user = self.username.strip()
        pw = self.password

        if self.mode == "login":
            ok, msg, uid = login_user(user, pw)
            if not ok:
                self._set_pesan(msg, (165, 35, 30))
                return None
            progress = get_progress(uid) or {"level": 1, "score": 0, "hp": 100}
            self._set_pesan(msg, (30, 115, 48))
            return {"user_id": uid, "username": user, "progress": progress}

        ok, msg = register_user(user, pw)
        if not ok:
            self._set_pesan(msg, (165, 35, 30))
            return None

        ok_login, _, uid = login_user(user, pw)
        progress = get_progress(uid) if ok_login else {"level": 1, "score": 0, "hp": 100}
        self._set_pesan(msg, (30, 115, 48))
        return {"user_id": uid, "username": user, "progress": progress or {"level": 1, "score": 0, "hp": 100}}

    def _ubah_ukuran_rect(self, r, dw, dh):
        r.w = max(24, r.w + dw)
        r.h = max(16, r.h + dh)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F1:
            self.edit_layout = not self.edit_layout
            self.dragging_name = None
            self.resizing_name = None
            return None

        if self.edit_layout:
            rects = self._daftar_rects()
            urutan_klik = (
                "TITLE_TXT", "HEADER_TXT", "LBL_USER", "TXT_USER", "LBL_PASS", "TXT_PASS",
                "BTN_TXT", "TOGGLE_TXT", "MSG_TXT", "TOGGLE", "BTN", "USER", "PASS", "CARD", "EMBLEM",
            )
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = event.pos
                if self.selected_name in rects and self._resize_handle_rect(rects[self.selected_name]).collidepoint(pos):
                    self.resizing_name = self.selected_name
                    return None
                for nama in urutan_klik:
                    r = rects[nama]
                    if r.collidepoint(pos):
                        self.selected_name = nama
                        if self._resize_handle_rect(r).collidepoint(pos):
                            self.resizing_name = nama
                        else:
                            self.dragging_name = nama
                            self.drag_offset = (pos[0] - r.x, pos[1] - r.y)
                        return None
            elif event.type == pygame.MOUSEMOTION:
                if self.resizing_name and self.resizing_name in rects:
                    r = rects[self.resizing_name]
                    r.w = max(24, event.pos[0] - r.x)
                    r.h = max(16, event.pos[1] - r.y)
                    return None
                if self.dragging_name and self.dragging_name in rects:
                    r = rects[self.dragging_name]
                    r.x = event.pos[0] - self.drag_offset[0]
                    r.y = event.pos[1] - self.drag_offset[1]
                    return None
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if self.dragging_name or self.resizing_name:
                    self.dragging_name = None
                    self.resizing_name = None
                    self._muat_gambar_ui()
                    self._simpan_layout()
                    return None
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_s:
                self._muat_gambar_ui()
                self._simpan_layout()
                return None

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if self.user_rect.collidepoint(pos):
                self.active_field = "username"
            elif self.pass_rect.collidepoint(pos):
                self.active_field = "password"
            elif self.submit_rect.collidepoint(pos):
                return self._submit()
            elif self.toggle_rect.collidepoint(pos):
                if self.mode == "login":
                    self.mode = "register"
                    self._set_pesan("User min. 3 huruf & pass min. 6 huruf.", (58, 38, 18))
                else:
                    self.mode = "login"
                    self._set_pesan("Masuk dengan akun yang sudah ada.", (58, 38, 18))

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_TAB:
                self.active_field = "password" if self.active_field == "username" else "username"
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                return self._submit()
            elif event.key == pygame.K_BACKSPACE:
                if self.active_field == "username":
                    self.username = self.username[:-1]
                else:
                    self.password = self.password[:-1]
            elif event.unicode and event.unicode.isprintable():
                if self.active_field == "username" and len(self.username) < 20:
                    self.username += event.unicode
                elif self.active_field == "password" and len(self.password) < 32:
                    self.password += event.unicode

        return None

    def _draw_text_in_rect(self, surface, text, font, color, rect, align="center"):
        surf = font.render(text, True, color)
        if surf.get_width() > 0 and surf.get_height() > 0 and rect.w > 0 and rect.h > 0:
            scale = min(1.0, rect.w / float(surf.get_width()), rect.h / float(surf.get_height()))
            if scale < 1.0:
                surf = pygame.transform.smoothscale(
                    surf, (max(1, int(surf.get_width() * scale)), max(1, int(surf.get_height() * scale)))
                )
        x = rect.x if align == "left" else rect.centerx - surf.get_width() // 2
        y = rect.centery - surf.get_height() // 2
        surface.blit(surf, (x, y))
        return x, y, surf.get_width(), surf.get_height()

    def draw(self, surface):
        surface.blit(self.bg_img, (0, 0))
        dark_layer = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        dark_layer.fill((10, 12, 16, 85))
        surface.blit(dark_layer, (0, 0))

        if self.emblem_img is not None:
            surface.blit(self.emblem_img, self.emblem_rect)
        else:
            pygame.draw.rect(surface, (42, 32, 22), self.emblem_rect, border_radius=10)
            pygame.draw.rect(surface, (220, 180, 90), self.emblem_rect, width=3, border_radius=10)

        title_str = "Dungeon of Numbers"
        self._draw_text_in_rect(surface, title_str, self.font_title, (35, 27, 19), self.title_text_rect.move(2, 2), "center")
        self._draw_text_in_rect(surface, title_str, self.font_title, (255, 226, 125), self.title_text_rect, "center")

        if self.card_img is not None:
            surface.blit(self.card_img, self.card_rect)
        else:
            pygame.draw.rect(surface, (236, 218, 178), self.card_rect, border_radius=12)
            pygame.draw.rect(surface, (92, 62, 32), self.card_rect, width=4, border_radius=12)

        header_str = "LOGIN AKUN" if self.mode == "login" else "BUAT AKUN"
        self._draw_text_in_rect(surface, header_str, self.font_md, (56, 36, 18), self.header_text_rect, "center")

        self._draw_text_in_rect(surface, "USERNAME", self.font_sm, (66, 44, 22), self.lbl_user_rect, "left")
        u_border = (178, 108, 24) if self.active_field == "username" else (112, 84, 52)
        pygame.draw.rect(surface, (250, 242, 224), self.user_rect, border_radius=6)
        pygame.draw.rect(surface, u_border, self.user_rect, width=2, border_radius=6)
        u_text = self.username if self.username else "masukkan username"
        u_color = (35, 25, 16) if self.username else (142, 126, 104)
        self._draw_text_in_rect(surface, u_text, self.font_md, u_color, self.txt_user_rect, "left")

        self._draw_text_in_rect(surface, "PASSWORD", self.font_sm, (66, 44, 22), self.lbl_pass_rect, "left")
        p_border = (178, 108, 24) if self.active_field == "password" else (112, 84, 52)
        pygame.draw.rect(surface, (250, 242, 224), self.pass_rect, border_radius=6)
        pygame.draw.rect(surface, p_border, self.pass_rect, width=2, border_radius=6)
        p_text = ("*" * len(self.password)) if self.password else "masukkan password"
        p_color = (35, 25, 16) if self.password else (142, 126, 104)
        self._draw_text_in_rect(surface, p_text, self.font_md, p_color, self.txt_pass_rect, "left")

        mouse_pos = pygame.mouse.get_pos()
        is_hover = self.submit_rect.collidepoint(mouse_pos)
        if self.btn_img is not None:
            surface.blit(self.btn_img, self.submit_rect)
            if is_hover:
                hover_ov = pygame.Surface(self.submit_rect.size, pygame.SRCALPHA)
                hover_ov.fill((255, 225, 130, 45))
                surface.blit(hover_ov, self.submit_rect)
        else:
            bg_c = (104, 68, 30) if is_hover else (72, 46, 22)
            pygame.draw.rect(surface, bg_c, self.submit_rect, border_radius=8)
            pygame.draw.rect(surface, (220, 180, 92), self.submit_rect, width=2, border_radius=8)

        btn_label = "LOGIN" if self.mode == "login" else "BUAT AKUN"
        btn_color = (62, 34, 10) if self.btn_img is not None else (255, 236, 175)
        self._draw_text_in_rect(surface, btn_label, self.font_md, btn_color, self.btn_text_rect, "center")

        is_toggle_hover = self.toggle_rect.collidepoint(mouse_pos)
        toggle_label = "Belum punya akun? Buat dulu" if self.mode == "login" else "Sudah punya akun? Login"
        toggle_color = (165, 36, 24) if is_toggle_hover else (64, 42, 22)
        tx, ty, tw, th = self._draw_text_in_rect(surface, toggle_label, self.font_sm, toggle_color, self.toggle_text_rect, "center")
        if is_toggle_hover:
            pygame.draw.line(surface, toggle_color, (tx, ty + th + 1), (tx + tw, ty + th + 1), 2)

        if self.pesan:
            self._draw_text_in_rect(surface, self.pesan, self.font_sm, self.pesan_warna, self.msg_text_rect, "center")


# ==============================================================================
# [4] HALAMAN 2: MAIN MENU (EXIT -> KEMBALI KE HALAMAN LOGIN)
# ==============================================================================
class MainMenuScreen:
    def __init__(self, width=WIDTH, height=HEIGHT, assets_dir=None, akun=None, edit_layout=False):
        self.width = width
        self.height = height
        self.assets_dir = assets_dir
        self.akun = dict(akun or {})
        self.edit_layout = edit_layout
        self.tag_manual_override = False

        self.font_start = pygame.font.SysFont("georgia", 24, bold=True)
        self.font_exit = pygame.font.SysFont("georgia", 18, bold=True)
        self.font_player = pygame.font.SysFont("georgia", 19, bold=True)
        self.font_stat = pygame.font.SysFont("consolas", 13, bold=True)
        self.font_tag = pygame.font.SysFont("consolas", 12, bold=True)
        self.font_label = pygame.font.SysFont("consolas", 13, bold=True)
        self.font_input = pygame.font.SysFont("georgia", 17, bold=True)
        self.font_msg = pygame.font.SysFont("consolas", 13, bold=True)

        self.bg_img = _muat_bg(
            self.assets_dir,
            (
                "Background/background2.png",
                "Background/background2.jpg",
                "Background/background2.jpeg",
                "Background/background1.png",
                "Background/background1.jpg",
                "Background/menu_bg.png",
            ),
            (self.width, self.height),
        )

        self.frame_profil_raw = _muat_crop(self.assets_dir, ("UI/frame_profil.png", "Antarmuka/frame_profil.png", "frame_profil.png"))
        self.plakat_nama_raw = _muat_crop(self.assets_dir, ("UI/plakat_nama.png", "Antarmuka/plakat_nama.png", "plakat_nama.png"))
        self.input_nama_raw = _muat_crop(self.assets_dir, ("UI/input_nama.png", "Antarmuka/input_nama.png", "input_nama.png"))
        self.btn_start_raw = _muat_crop(self.assets_dir, ("UI/start.png", "Antarmuka/start.png", "start.png"))
        self.btn_exit_raw = _muat_crop(self.assets_dir, ("UI/exit.png", "Antarmuka/exit.png", "exit.png"))
        self.magic_ring_raw = _muat_crop(self.assets_dir, ("UI/lingkaran_sihir.png", "Antarmuka/lingkaran_sihir.png", "lingkaran_sihir.png"))

        self.avatars = self._load_avatars()
        saved_avatar = self.akun.get("avatar_id", "cowok")
        self.selected_avatar_idx = next((i for i, a in enumerate(self.avatars) if a["id"] == saved_avatar), 0)

        self.heroes = self._load_heroes_normalized(target_height=148)
        saved_hero = normalisasi_hero_id(self.akun.get("hero_id", "hero1"))
        self.selected_hero_idx = next((i for i, h in enumerate(self.heroes) if h["id"] == saved_hero), 0)

        self.frame_rect = pygame.Rect(28, 16, 118, 118)
        self.plakat_rect = pygame.Rect(134, 32, 336, 86)
        self.input_rect = pygame.Rect(378, 566, 268, 42)
        self.start_rect = pygame.Rect(752, 496, 232, 64)
        self.exit_rect = pygame.Rect(764, 564, 208, 48)

        hero_xs = [282, 412, 540, 668]
        feet_y = 442
        self.hero_rects = []
        for idx, hr in enumerate(self.heroes):
            spr = hr["img"]
            rect = pygame.Rect(0, 0, max(110, spr.get_width() + 18), spr.get_height() + 28)
            rect.centerx = hero_xs[idx]
            rect.bottom = feet_y + 12
            self.hero_rects.append(rect)

        self.player_text_rect = pygame.Rect(160, 46, 220, 26)
        self.stat_text_rect = pygame.Rect(162, 76, 265, 22)
        self.tag_text_rect = pygame.Rect(198, 222, 164, 26)
        self.lbl_input_rect = pygame.Rect(422, 538, 180, 20)
        self.val_input_rect = pygame.Rect(396, 571, 236, 32)
        self.start_text_rect = pygame.Rect(782, 506, 172, 44)
        self.exit_text_rect = pygame.Rect(794, 571, 148, 34)
        self.msg_text_rect = pygame.Rect(362, 614, 300, 20)

        self.player_name = str(self.akun.get("username", "larey")).strip()[:16]
        self.name_input_active = False

        self._muat_layout_tersimpan()
        self._sinkronkan_tag_ke_hero_terpilih(paksa=True)
        self._refresh_scaled_assets()

        self.pesan = ""
        self.pesan_warna = (255, 120, 96)

    def _sinkronkan_tag_ke_hero_terpilih(self, paksa=False):
        if self.tag_manual_override and not paksa:
            return
        if not self.hero_rects or not (0 <= self.selected_hero_idx < len(self.hero_rects)):
            return
        target_hero = self.hero_rects[self.selected_hero_idx]
        self.tag_text_rect.centerx = target_hero.centerx
        self.tag_text_rect.bottom = target_hero.top - 8

    def _daftar_rects(self):
        d = {
            "AVATAR_FRAME": self.frame_rect,
            "PLAKAT": self.plakat_rect,
            "PLAYER_TXT": self.player_text_rect,
            "STAT_TXT": self.stat_text_rect,
            "TAG_TXT": self.tag_text_rect,
            "LBL_INPUT": self.lbl_input_rect,
            "INPUT_BOX": self.input_rect,
            "VAL_INPUT": self.val_input_rect,
            "BTN_START": self.start_rect,
            "START_TXT": self.start_text_rect,
            "BTN_EXIT": self.exit_rect,
            "EXIT_TXT": self.exit_text_rect,
            "MSG_TXT": self.msg_text_rect,
        }
        for i, r in enumerate(self.hero_rects):
            d[f"HERO_{i + 1}"] = r
        return d

    def _muat_layout_tersimpan(self):
        if not os.path.exists(LAYOUT_MENU_FILE):
            return
        try:
            with open(LAYOUT_MENU_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            rects = self._daftar_rects()
            for nama, r in rects.items():
                if nama in data and len(data[nama]) == 4:
                    r.x, r.y, r.w, r.h = [int(v) for v in data[nama]]
        except Exception:
            pass

    def _refresh_scaled_assets(self):
        self.frame_profil_img = pygame.transform.smoothscale(self.frame_profil_raw, self.frame_rect.size) if self.frame_profil_raw is not None and self.frame_rect.w > 0 and self.frame_rect.h > 0 else None
        self.plakat_img = pygame.transform.smoothscale(self.plakat_nama_raw, self.plakat_rect.size) if self.plakat_nama_raw is not None and self.plakat_rect.w > 0 and self.plakat_rect.h > 0 else None
        self.input_img = pygame.transform.smoothscale(self.input_nama_raw, self.input_rect.size) if self.input_nama_raw is not None and self.input_rect.w > 0 and self.input_rect.h > 0 else None
        self.start_img = pygame.transform.smoothscale(self.btn_start_raw, self.start_rect.size) if self.btn_start_raw is not None and self.start_rect.w > 0 and self.start_rect.h > 0 else None
        self.exit_img = pygame.transform.smoothscale(self.btn_exit_raw, self.exit_rect.size) if self.btn_exit_raw is not None and self.exit_rect.w > 0 and self.exit_rect.h > 0 else None

        for idx, hr in enumerate(self.heroes):
            raw_spr = hr.get("raw_img")
            if raw_spr is not None and idx < len(self.hero_rects):
                r = self.hero_rects[idx]
                hr["img"] = pygame.transform.smoothscale(raw_spr, (max(20, r.w - 18), max(20, r.h - 28)))

    def _load_avatars(self):
        specs = [
            {"id": "cowok", "label": "Cowok", "paths": ("Character/heropfp2.png", "Character/heropfp2.jpg", "heropfp2.png"), "fallback": (78, 124, 176)},
            {"id": "cewek", "label": "Cewek", "paths": ("Character/heropfp1.png", "Character/heropfp1.jpg", "heropfp1.png"), "fallback": (156, 78, 112)},
        ]
        out = []
        for s in specs:
            img = _muat_crop(self.assets_dir, s["paths"])
            if img is not None:
                img = pygame.transform.smoothscale(img, (86, 86))
            else:
                img = pygame.Surface((86, 86), pygame.SRCALPHA)
                pygame.draw.circle(img, s["fallback"], (43, 43), 38)
            out.append({"id": s["id"], "label": s["label"], "img": img})
        return out

    def _load_heroes_normalized(self, target_height=148):
        specs = [
            {"id": "hero1", "label": "KNIGHT", "paths": ("Character/hero1.png", "Character/hero1.jpg", "hero1.png"), "fallback": (195, 75, 65)},
            {"id": "hero2", "label": "RANGER", "paths": ("Character/hero2.png", "Character/hero2.jpg", "hero2.png"), "fallback": (55, 145, 92)},
            {"id": "hero3", "label": "ASSASSIN", "paths": ("Character/hero3.png", "Character/hero3.jpg", "hero3.png"), "fallback": (168, 58, 68)},
            {"id": "hero4", "label": "MAGE", "paths": ("Character/hero4.png", "Character/hero4.jpg", "hero4.png"), "fallback": (86, 92, 185)},
        ]
        out = []
        for s in specs:
            img = _muat_crop(self.assets_dir, s["paths"])
            if img is not None:
                ratio = target_height / float(img.get_height())
                norm_img = pygame.transform.smoothscale(img, (max(1, int(round(img.get_width() * ratio))), target_height))
            else:
                norm_img = pygame.Surface((78, target_height), pygame.SRCALPHA)
                pygame.draw.rect(norm_img, s["fallback"], (10, 14, 58, target_height - 20), border_radius=10)
            out.append({"id": s["id"], "label": s["label"], "img": norm_img, "raw_img": norm_img.copy()})
        return out

    def _kembali_ke_login(self):
        return {
            "action": "login",
            "logout": True,
            "goto": "login",
        }

    def _mulai_game(self):
        nama = self.player_name.strip()
        if not nama:
            self.pesan = "Isi nama akun dulu sebelum START!"
            self.pesan_warna = (255, 120, 96)
            return None

        avatar = self.avatars[self.selected_avatar_idx]
        hero = self.heroes[self.selected_hero_idx]

        akun_terupdate = dict(self.akun)
        akun_terupdate["username"] = nama
        akun_terupdate["avatar_id"] = avatar["id"]
        akun_terupdate["hero_id"] = hero["id"]
        akun_terupdate["hero_label"] = hero["label"]

        return {
            "action": "start",
            "goto": "level_select",
            "user_id": akun_terupdate.get("user_id"),
            "player_name": nama,
            "username": nama,
            "avatar_id": avatar["id"],
            "hero_id": hero["id"],
            "hero_label": hero["label"],
            "progress": akun_terupdate.get("progress") or {"level": 1, "score": 0, "hp": 100},
            "akun": akun_terupdate,
        }

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            self.name_input_active = self.input_rect.collidepoint(pos)

            if self.frame_rect.collidepoint(pos):
                self.selected_avatar_idx = (self.selected_avatar_idx + 1) % len(self.avatars)
                self.akun["avatar_id"] = self.avatars[self.selected_avatar_idx]["id"]
                self.pesan = ""

            for idx, rect in enumerate(self.hero_rects):
                if rect.collidepoint(pos):
                    self.selected_hero_idx = idx
                    self.akun["hero_id"] = self.heroes[idx]["id"]
                    self.akun["hero_label"] = self.heroes[idx]["label"]
                    self.tag_manual_override = False
                    self._sinkronkan_tag_ke_hero_terpilih(paksa=True)
                    self.pesan = ""

            if self.start_rect.collidepoint(pos):
                return self._mulai_game()
            if self.exit_rect.collidepoint(pos):
                return self._kembali_ke_login()

        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                return self._mulai_game()
            if self.name_input_active:
                if event.key == pygame.K_BACKSPACE:
                    self.player_name = self.player_name[:-1]
                elif event.unicode and event.unicode.isprintable() and len(self.player_name) < 16:
                    self.player_name += event.unicode

        return None

    def _draw_text_in_rect(self, surface, text, font, color, rect, align="center"):
        surf = font.render(text, True, color)
        if surf.get_width() > 0 and surf.get_height() > 0 and rect.w > 0 and rect.h > 0:
            scale = min(1.0, rect.w / float(surf.get_width()), rect.h / float(surf.get_height()))
            if scale < 1.0:
                surf = pygame.transform.smoothscale(
                    surf, (max(1, int(surf.get_width() * scale)), max(1, int(surf.get_height() * scale)))
                )
        x = rect.x if align == "left" else rect.centerx - surf.get_width() // 2
        y = rect.centery - surf.get_height() // 2
        surface.blit(surf, (x, y))

    def draw(self, surface):
        surface.blit(self.bg_img, (0, 0))
        self._sinkronkan_tag_ke_hero_terpilih()

        mouse_pos = pygame.mouse.get_pos()
        avatar_aktif = self.avatars[self.selected_avatar_idx]
        hero_aktif = self.heroes[self.selected_hero_idx]
        prog = self.akun.get("progress") or {}
        lv = prog.get("level", 1)
        score = prog.get("score", 0)

        if self.plakat_img is not None:
            surface.blit(self.plakat_img, self.plakat_rect)
        else:
            pygame.draw.rect(surface, (28, 34, 42), self.plakat_rect, border_radius=8)
            pygame.draw.rect(surface, (212, 168, 76), self.plakat_rect, width=2, border_radius=8)

        nama_tampil = self.player_name.strip() if self.player_name.strip() else "larey"
        self._draw_text_in_rect(surface, nama_tampil, self.font_player, (255, 238, 184), self.player_text_rect, "left")
        self._draw_text_in_rect(surface, f"LV. {lv}      |      SCORE: {score}", self.font_stat, (226, 214, 182), self.stat_text_rect, "left")

        av_w = max(24, self.frame_rect.w - 34)
        av_h = max(24, self.frame_rect.h - 34)
        av_scaled = pygame.transform.smoothscale(avatar_aktif["img"], (av_w, av_h))
        surface.blit(av_scaled, (self.frame_rect.centerx - av_scaled.get_width() // 2, self.frame_rect.centery - av_scaled.get_height() // 2))
        if self.frame_profil_img is not None:
            surface.blit(self.frame_profil_img, self.frame_rect)
        else:
            pygame.draw.circle(surface, (228, 184, 82), self.frame_rect.center, min(self.frame_rect.w, self.frame_rect.h) // 2 - 4, width=3)

        tag_bg = pygame.Surface(self.tag_text_rect.size, pygame.SRCALPHA)
        pygame.draw.rect(tag_bg, (24, 20, 16, 210), tag_bg.get_rect(), border_radius=6)
        pygame.draw.rect(tag_bg, (222, 178, 76, 240), tag_bg.get_rect(), width=2, border_radius=6)
        surface.blit(tag_bg, self.tag_text_rect)
        self._draw_text_in_rect(surface, f"SELECTED: {hero_aktif['label']}", self.font_tag, (255, 224, 120), self.tag_text_rect, "center")

        for idx, hr in enumerate(self.heroes):
            spr = hr["img"]
            r = self.hero_rects[idx]
            is_sel = idx == self.selected_hero_idx
            is_hov = r.collidepoint(mouse_pos)

            if is_sel:
                ring_rect = pygame.Rect(0, 0, max(90, r.w + 10), max(28, int(r.h * 0.24)))
                ring_rect.center = (r.centerx, r.bottom - 8)
                if self.magic_ring_raw is not None:
                    surface.blit(pygame.transform.smoothscale(self.magic_ring_raw, ring_rect.size), ring_rect)
                else:
                    pygame.draw.ellipse(surface, (255, 212, 92), ring_rect, width=3)

            draw_spr = spr
            if is_hov and not is_sel:
                draw_spr = pygame.transform.smoothscale(spr, (int(spr.get_width() * 1.04), int(spr.get_height() * 1.04)))
            surface.blit(draw_spr, (r.centerx - draw_spr.get_width() // 2, r.bottom - draw_spr.get_height() - 6))

        self._draw_text_in_rect(surface, "GANTI NAMA AKUN", self.font_label, (246, 224, 164), self.lbl_input_rect, "center")

        if self.input_img is not None:
            surface.blit(self.input_img, self.input_rect)
        else:
            pygame.draw.rect(surface, (238, 222, 188), self.input_rect, border_radius=6)
            pygame.draw.rect(surface, (182, 134, 52), self.input_rect, width=2, border_radius=6)

        if self.name_input_active:
            pygame.draw.rect(surface, (255, 216, 102), self.input_rect.inflate(4, 4), width=2, border_radius=8)

        val_str = self.player_name if self.player_name else "ketik nama akun"
        val_col = (245, 232, 200) if self.input_img is not None else (38, 26, 16)
        self._draw_text_in_rect(surface, val_str, self.font_input, val_col, self.val_input_rect, "center")

        start_hov = self.start_rect.collidepoint(mouse_pos)
        if self.start_img is not None:
            surface.blit(self.start_img, self.start_rect)
            if start_hov:
                ov = pygame.Surface(self.start_rect.size, pygame.SRCALPHA)
                ov.fill((255, 226, 120, 40))
                surface.blit(ov, self.start_rect)
        else:
            pygame.draw.rect(surface, (214, 154, 38), self.start_rect, border_radius=8)
            pygame.draw.rect(surface, (255, 228, 135), self.start_rect, width=2, border_radius=8)
        self._draw_text_in_rect(surface, "START", self.font_start, (255, 244, 202), self.start_text_rect, "center")

        exit_hov = self.exit_rect.collidepoint(mouse_pos)
        if self.exit_img is not None:
            surface.blit(self.exit_img, self.exit_rect)
            if exit_hov:
                ov = pygame.Surface(self.exit_rect.size, pygame.SRCALPHA)
                ov.fill((255, 120, 100, 35))
                surface.blit(ov, self.exit_rect)
        else:
            pygame.draw.rect(surface, (124, 34, 30), self.exit_rect, border_radius=8)
            pygame.draw.rect(surface, (215, 165, 92), self.exit_rect, width=2, border_radius=8)
        self._draw_text_in_rect(surface, "EXIT", self.font_exit, (255, 234, 228), self.exit_text_rect, "center")

        if self.pesan:
            self._draw_text_in_rect(surface, self.pesan, self.font_msg, self.pesan_warna, self.msg_text_rect, "center")


# ==============================================================================
# [5] HALAMAN 3: SELECT LEVEL (EXIT -> KEMBALI KE HALAMAN MAIN MENU)
# ==============================================================================
class LevelSelectScreen:
    def __init__(self, width=WIDTH, height=HEIGHT, assets_dir=None, akun=None, max_unlocked_level=MAX_LEVEL, edit_layout=False):
        self.width = width
        self.height = height
        self.assets_dir = assets_dir
        self.edit_layout = edit_layout
        self.akun = dict(akun or {})
        self.akun["hero_id"] = normalisasi_hero_id(self.akun.get("hero_id", "hero1"))
        self.akun["hero_label"] = self.akun.get("hero_label") or HERO_LABELS[self.akun["hero_id"]]
        self.max_unlocked_level = max(1, min(MAX_LEVEL, int(max_unlocked_level or MAX_LEVEL)))

        self.font_title = pygame.font.SysFont("georgia", 24, bold=True)
        self.font_sub = pygame.font.SysFont("consolas", 13, bold=True)
        self.font_lv = pygame.font.SysFont("georgia", 18, bold=True)
        self.font_btn = pygame.font.SysFont("georgia", 18, bold=True)
        self.font_msg = pygame.font.SysFont("consolas", 13, bold=True)

        self.bg_img = _muat_bg(
            self.assets_dir,
            (
                "Background/background3.jpeg",
                "Background/background3.jpg",
                "Background/background3.png",
                "Background/level_bg.jpeg",
                "Background/level_bg.png",
            ),
            (self.width, self.height),
        )
        self.hero_raw_img = _muat_crop(
            self.assets_dir,
            (f"Character/{self.akun['hero_id']}.png", f"{self.akun['hero_id']}.png", "Character/hero1.png"),
        )
        self.btn_exit_raw = _muat_crop(self.assets_dir, ("UI/exit.png", "Antarmuka/exit.png", "exit.png"))
        self.level_card_imgs = [
            _muat_crop(self.assets_dir, (f"UI/level{i}.png", f"Antarmuka/level{i}.png", f"level{i}.png"))
            for i in range(1, MAX_LEVEL + 1)
        ]

        base_centers = [
            (188, 488),
            (342, 430),
            (498, 376),
            (634, 304),
            (726, 206),
        ]
        sx = self.width / 1024.0
        sy = self.height / 640.0
        self.level_centers = [(int(round(x * sx)), int(round(y * sy))) for x, y in base_centers]

        self.hdr_rect = pygame.Rect(28, 22, 420, 78)

        self.level_rects = []
        btn_w, btn_h = int(round(108 * sx)), int(round(62 * sy))
        for cx, cy in self.level_centers:
            r = pygame.Rect(0, 0, btn_w, btn_h)
            r.center = (cx, cy)
            self.level_rects.append(r)

        exit_w = int(round(186 * sx))
        exit_h = int(round(46 * sy))
        self.exit_rect = pygame.Rect(0, 0, exit_w, exit_h)
        self.exit_rect.right = self.width - int(round(28 * sx))
        self.exit_rect.bottom = self.height - int(round(24 * sy))

        prog = self.akun.get("progress") or {}
        saved_lv = int(prog.get("level", 1) or 1)
        self.selected_level = max(1, min(self.max_unlocked_level, saved_lv))

        sel_r = self.level_rects[self.selected_level - 1]
        marker_h = 68
        marker_w = (
            max(36, int(round(self.hero_raw_img.get_width() * (marker_h / float(self.hero_raw_img.get_height())))))
            if self.hero_raw_img is not None
            else 48
        )
        self.hero_marker_rect = pygame.Rect(sel_r.centerx - marker_w // 2, sel_r.top - marker_h - 4, marker_w, marker_h)

        self.hdr_title_rect = pygame.Rect(self.hdr_rect.x + 18, self.hdr_rect.y + 10, 320, 28)
        self.hdr_info_rect = pygame.Rect(self.hdr_rect.x + 18, self.hdr_rect.y + 44, 380, 22)
        self.level_text_rects = [pygame.Rect(r.x + 6, r.y + 8, r.w - 12, r.h - 16) for r in self.level_rects]
        self.exit_text_rect = pygame.Rect(self.exit_rect.x + 12, self.exit_rect.y + 8, self.exit_rect.w - 24, self.exit_rect.h - 16)
        self.msg_text_rect = pygame.Rect(self.width // 2 - 180, self.height - 46, 360, 24)

        self.pesan = ""
        self._muat_layout_tersimpan()
        self._refresh_scaled_assets()

    def _daftar_rects(self):
        d = {
            "HDR_BOX": self.hdr_rect,
            "HDR_TITLE": self.hdr_title_rect,
            "HDR_INFO": self.hdr_info_rect,
            "HERO_MARKER": self.hero_marker_rect,
            "BTN_EXIT": self.exit_rect,
            "EXIT_TXT": self.exit_text_rect,
            "MSG_TXT": self.msg_text_rect,
        }
        for i, r in enumerate(self.level_rects):
            d[f"LV_{i + 1}"] = r
        for i, tr in enumerate(self.level_text_rects):
            d[f"LV_TXT_{i + 1}"] = tr
        return d

    def _muat_layout_tersimpan(self):
        if not os.path.exists(LAYOUT_LEVEL_FILE):
            return
        try:
            with open(LAYOUT_LEVEL_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            rects = self._daftar_rects()
            for nama, r in rects.items():
                if nama in data and len(data[nama]) == 4:
                    r.x, r.y, r.w, r.h = [int(v) for v in data[nama]]
            self.level_centers = [r.center for r in self.level_rects]
        except Exception:
            pass

    def _refresh_scaled_assets(self):
        self.btn_exit_img = (
            pygame.transform.smoothscale(self.btn_exit_raw, self.exit_rect.size)
            if self.btn_exit_raw is not None and self.exit_rect.w > 0 and self.exit_rect.h > 0
            else None
        )
        self.hero_img = (
            pygame.transform.smoothscale(self.hero_raw_img, self.hero_marker_rect.size)
            if self.hero_raw_img is not None and self.hero_marker_rect.w > 0 and self.hero_marker_rect.h > 0
            else None
        )

    def _kembali_ke_main_menu(self):
        return {
            "action": "back_to_menu",
            "goto": "main_menu",
            "akun": self.akun,
        }

    def _mulai_level(self, lv):
        lv = max(1, min(MAX_LEVEL, int(lv)))
        if lv > self.max_unlocked_level:
            self.pesan = f"Level {lv} masih terkunci!"
            return None

        akun_terupdate = dict(self.akun)
        prog = dict(akun_terupdate.get("progress") or {})
        prog["level"] = lv
        akun_terupdate["progress"] = prog

        return {
            "action": "play_level",
            "level": lv,
            "user_id": akun_terupdate.get("user_id"),
            "player_name": akun_terupdate.get("username", "larey"),
            "username": akun_terupdate.get("username", "larey"),
            "avatar_id": akun_terupdate.get("avatar_id", "cowok"),
            "hero_id": akun_terupdate.get("hero_id", "hero1"),
            "hero_label": akun_terupdate.get("hero_label", "KNIGHT"),
            "progress": prog,
            "akun": akun_terupdate,
        }

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            for idx, rect in enumerate(self.level_rects):
                lv = idx + 1
                if rect.collidepoint(pos):
                    if lv > self.max_unlocked_level:
                        self.pesan = f"Level {lv} masih terkunci!"
                        return None
                    self.pesan = ""
                    return self._mulai_level(lv)

            if self.exit_rect.collidepoint(pos):
                return self._kembali_ke_main_menu()

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return self._kembali_ke_main_menu()
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                return self._mulai_level(self.selected_level)
            if event.key in (pygame.K_1, pygame.K_KP1):
                return self._mulai_level(1)
            if event.key in (pygame.K_2, pygame.K_KP2):
                return self._mulai_level(2)
            if event.key in (pygame.K_3, pygame.K_KP3):
                return self._mulai_level(3)
            if event.key in (pygame.K_4, pygame.K_KP4):
                return self._mulai_level(4)
            if event.key in (pygame.K_5, pygame.K_KP5):
                return self._mulai_level(5)

        return None

    def _draw_text_in_rect(self, surface, text, font, color, rect, align="center"):
        surf = font.render(text, True, color)
        if surf.get_width() > 0 and surf.get_height() > 0 and rect.w > 0 and rect.h > 0:
            scale = min(1.0, rect.w / float(surf.get_width()), rect.h / float(surf.get_height()))
            if scale < 1.0:
                surf = pygame.transform.smoothscale(
                    surf, (max(1, int(surf.get_width() * scale)), max(1, int(surf.get_height() * scale)))
                )
        x = rect.x if align == "left" else rect.centerx - surf.get_width() // 2
        y = rect.centery - surf.get_height() // 2
        surface.blit(surf, (x, y))

    def _draw_dashed_path(self, surface):
        for i in range(len(self.level_centers) - 1):
            x1, y1 = self.level_centers[i]
            x2, y2 = self.level_centers[i + 1]
            dist = math.hypot(x2 - x1, y2 - y1)
            steps = max(1, int(dist // 18))
            unlocked_seg = (i + 2) <= self.max_unlocked_level
            col = (255, 216, 112, 210) if unlocked_seg else (130, 138, 150, 140)
            for s in range(1, steps):
                t = s / float(steps)
                px = int(round(x1 + (x2 - x1) * t))
                py = int(round(y1 + (y2 - y1) * t))
                pygame.draw.circle(surface, col, (px, py), 3)

    def draw(self, surface):
        surface.blit(self.bg_img, (0, 0))
        path_layer = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self._draw_dashed_path(path_layer)
        surface.blit(path_layer, (0, 0))

        mouse_pos = pygame.mouse.get_pos()
        nama = self.akun.get("username", "larey")
        hero_lbl = self.akun.get("hero_label") or HERO_LABELS[self.akun["hero_id"]]

        hdr_surf = pygame.Surface(self.hdr_rect.size, pygame.SRCALPHA)
        pygame.draw.rect(hdr_surf, (18, 23, 31, 210), hdr_surf.get_rect(), border_radius=10)
        pygame.draw.rect(hdr_surf, (218, 174, 76, 230), hdr_surf.get_rect(), width=2, border_radius=10)
        surface.blit(hdr_surf, self.hdr_rect)

        self._draw_text_in_rect(surface, "JALUR LEVEL 1 - 5", self.font_title, (255, 232, 152), self.hdr_title_rect, "left")
        self._draw_text_in_rect(surface, f"PLAYER: {nama}   |   HERO: {hero_lbl}", self.font_sub, (220, 228, 240), self.hdr_info_rect, "left")

        for idx, rect in enumerate(self.level_rects):
            lv = idx + 1
            unlocked = lv <= self.max_unlocked_level
            is_sel = lv == self.selected_level
            is_hov = rect.collidepoint(mouse_pos)

            custom_card = self.level_card_imgs[idx]
            if custom_card is not None:
                card_scaled = pygame.transform.smoothscale(custom_card, rect.size)
                if not unlocked:
                    card_scaled.set_alpha(120)
                surface.blit(card_scaled, rect)
            else:
                btn_s = pygame.Surface(rect.size, pygame.SRCALPHA)
                if not unlocked:
                    fill, border = (28, 32, 38, 190), (115, 122, 132, 190)
                elif is_sel or is_hov:
                    fill, border = (224, 164, 42, 240), (255, 238, 165, 255)
                else:
                    fill, border = (26, 33, 44, 225), (214, 170, 74, 235)
                pygame.draw.rect(btn_s, fill, btn_s.get_rect(), border_radius=10)
                pygame.draw.rect(btn_s, border, btn_s.get_rect(), width=3 if is_sel else 2, border_radius=10)
                surface.blit(btn_s, rect)

            if is_hov and unlocked:
                hov_ov = pygame.Surface(rect.size, pygame.SRCALPHA)
                hov_ov.fill((255, 226, 120, 42))
                surface.blit(hov_ov, rect)

            label_str = f"LV. {lv}" if unlocked else f"LV. {lv} (LOCK)"
            label_col = (255, 244, 202) if unlocked else (150, 156, 164)
            self._draw_text_in_rect(surface, label_str, self.font_lv, label_col, self.level_text_rects[idx], "center")

            if is_sel and self.hero_img is not None:
                surface.blit(self.hero_img, self.hero_marker_rect)

        exit_hov = self.exit_rect.collidepoint(mouse_pos)
        if self.btn_exit_img is not None:
            surface.blit(self.btn_exit_img, self.exit_rect)
            if exit_hov:
                ov = pygame.Surface(self.exit_rect.size, pygame.SRCALPHA)
                ov.fill((255, 120, 100, 38))
                surface.blit(ov, self.exit_rect)
        else:
            pygame.draw.rect(surface, (156, 42, 36) if exit_hov else (112, 28, 24), self.exit_rect, border_radius=8)
            pygame.draw.rect(surface, (235, 185, 102), self.exit_rect, width=2, border_radius=8)
        self._draw_text_in_rect(surface, "EXIT", self.font_btn, (255, 234, 228), self.exit_text_rect, "center")

        if self.pesan:
            self._draw_text_in_rect(surface, self.pesan, self.font_msg, (255, 120, 96), self.msg_text_rect, "center")


# ==============================================================================
# [6] HALAMAN 4: DATA GAMEPLAY, KOMBAT, MODAL SOAL, & OVERLAY
# ==============================================================================
NAMA_AREA_LEVEL = {
    1: "Area 1: Greenwood Forest",
    2: "Area 2: Whispering Woods",
    3: "Area 3: Ruined Citadel",
    4: "Area 4: Volcanic Pass",
    5: "Area 5: Boss Arena",
}

TARGET_KILL_LEVEL = {1: 3, 2: 4, 3: 5, 4: 6, 5: 1}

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

FALLBACK_BG_COLORS = {1: (45, 85, 55), 2: (68, 56, 38), 3: (38, 66, 88), 4: (66, 42, 78), 5: (88, 32, 36)}


def buat_antrean_soal(level):
    daftar = SOAL_PER_LEVEL.get(level) or SOAL_PER_LEVEL[1]
    antrean = [item.copy() for item in daftar]
    random.shuffle(antrean)
    return antrean


def ambil_soal(level, antrean=None):
    if antrean is not None:
        if len(antrean) == 0:
            antrean.extend(buat_antrean_soal(level))
        return antrean.pop(0)
    daftar = SOAL_PER_LEVEL.get(level) or SOAL_PER_LEVEL[1]
    return daftar[0].copy()


def buat_antrean_musuh(level=1):
    mulai_idx_map = {1: 0, 2: 4, 3: 8, 4: 12, 5: 18}
    start_idx = mulai_idx_map.get(int(level or 1), 0)
    return [m.copy() for m in MONSTER_1_19[start_idx:]]


def ambil_musuh(level=1, antrean=None):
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


def load_img(rel_paths, size=None, fallback_color=(180, 70, 70), assets_dir=None):
    full_path = _cari_file(assets_dir, rel_paths)
    if full_path:
        img = pygame.image.load(full_path).convert_alpha()
        img = _bersihkan_latar_putih(img, toleransi=20)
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
                jawaban = self.opsi[key_map[event.key]]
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
        self.width, self.height = width, height
        self.font_xl, self.font_md, self.font_sm = font_xl, font_md, font_sm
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
        t_pesan = self.font_md.render(f"HP kamu habis di Level {self.level_gagal}!", True, (255, 232, 225))
        t_sub = self.font_sm.render("Pilih ULANGI LEVEL untuk mencoba lagi atau EXIT untuk kembali.", True, (225, 215, 215))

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
        self.width, self.height = width, height
        self.font_lg, self.font_md, self.font_sm = font_lg, font_md, font_sm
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
        t_pesan = self.font_md.render(f"Selamat! Kamu telah menyelesaikan misi Level {self.level_selesai}.", True, (250, 240, 210))
        t_next = self.font_sm.render(f"Siap melangkah ke Level {self.level_berikutnya}?", True, (215, 222, 235))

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
        self.width, self.height = width, height
        self.font_xl, self.font_md, self.font_sm = font_xl, font_md, font_sm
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
        t_sub = self.font_md.render(f"Selamat {player_name}! Kamu Menamatkan Dungeon of Numbers!", True, (255, 246, 214))
        kata_1 = self.font_sm.render("Setiap angka dan tantangan telah kamu taklukkan dengan ketelitian", True, (225, 230, 240))
        kata_2 = self.font_sm.render("dan keberanian sejati. Sang penjaga dungeon kini tunduk padamu!", True, (225, 230, 240))
        ringkasan = self.font_sm.render(
            f"Total Kill: {player['kill']}   |   Gold: {player['gold']}G   |   DEF: {player['defense']}",
            True, (245, 205, 95),
        )

        surface.blit(t_vic, (box.centerx - t_vic.get_width() // 2, box.y + 22))
        surface.blit(t_sub, (box.centerx - t_sub.get_width() // 2, box.y + 74))
        surface.blit(kata_1, (box.centerx - kata_1.get_width() // 2, box.y + 118))
        surface.blit(kata_2, (box.centerx - kata_2.get_width() // 2, box.y + 142))
        surface.blit(ringkasan, (box.centerx - ringkasan.get_width() // 2, box.y + 182))

        hov = self.btn_exit.collidepoint(mouse_pos)
        pygame.draw.rect(surface, (182, 62, 54) if hov else (138, 44, 38), self.btn_exit, border_radius=8)
        pygame.draw.rect(surface, (250, 218, 130), self.btn_exit, width=2, border_radius=8)
        lbl = self.font_md.render("EXIT GAME", True, (255, 250, 235))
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
            lunge_mag = math.sin((1.0 - (self.lunge_timer / 0.25)) * math.pi) * 35.0 * self.facing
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
        shadow.set_alpha(alpha)
        txt.set_alpha(alpha)
        surface.blit(shadow, (int(self.x) + 2, int(self.y) + 2))
        surface.blit(txt, (int(self.x), int(self.y)))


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


def draw_panel(surface, rect):
    pygame.draw.rect(surface, (25, 23, 22), rect, border_radius=8)
    pygame.draw.rect(surface, (92, 67, 42), rect, width=5, border_radius=8)
    inner = rect.inflate(-10, -10)
    pygame.draw.rect(surface, (54, 46, 37), inner, border_radius=5)
    pygame.draw.rect(surface, (176, 139, 76), inner, width=2, border_radius=5)


def draw_action_button(surface, rect, label, icon, mouse_pos, font_sm, enabled=True):
    hovered = enabled and rect.collidepoint(mouse_pos)
    if not enabled:
        fill, border, text_color = (55, 53, 49), (105, 98, 82), (155, 148, 132)
    elif hovered:
        fill, border, text_color = (105, 76, 39), (255, 218, 132), (255, 239, 190)
    else:
        fill, border, text_color = (44, 43, 39), (184, 145, 79), (245, 231, 199)

    pygame.draw.rect(surface, (13, 12, 11), rect.move(0, 3), border_radius=7)
    pygame.draw.rect(surface, fill, rect, border_radius=7)
    pygame.draw.rect(surface, border, rect, width=2, border_radius=7)
    pygame.draw.rect(surface, (105, 83, 54), rect.inflate(-8, -8), width=1, border_radius=5)

    icon_x = rect.x + 10
    surface.blit(icon, (icon_x, rect.centery - icon.get_height() // 2))
    label_surface = font_sm.render(label, True, text_color)
    available_width = rect.width - icon.get_width() - 24
    if label_surface.get_width() > available_width:
        label_surface = pygame.transform.smoothscale(label_surface, (available_width, label_surface.get_height()))
    surface.blit(label_surface, (icon_x + icon.get_width() + 7, rect.centery - label_surface.get_height() // 2))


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
    hero_id = normalisasi_hero_id(akun_data.get("hero_id", "hero1"))
    hero_label = akun_data.get("hero_label") or HERO_LABELS.get(hero_id, "KNIGHT")
    prog = akun_data.get("progress") or {}

    level_awal = max(1, min(MAX_LEVEL, int(start_level or prog.get("level") or 1)))
    hp_awal = max(1, min(100, int(prog.get("hp") or 100)))

    hero_img = load_img((f"Character/{hero_id}.png", f"{hero_id}.png", "Character/hero1.png"), (155, 155), (70, 130, 210), assets_dir)
    ring_img = load_img(("UI/lingkaran_sihir.png", "lingkaran_sihir.png"), (135, 36), (235, 195, 85), assets_dir)
    slash_img = load_img(("Objects/battleeffect1.png", "UI/battleeffect1.png", "battleeffect1.png"), (125, 125), (255, 230, 120), assets_dir)
    potion_icon = load_img(("Objects/potion.png", "UI/potion.png", "potion.png"), (28, 28), (220, 60, 60), assets_dir)
    armor_icon = load_img(("Objects/armor.png", "UI/armor.png", "armor.png"), (28, 28), (140, 155, 175), assets_dir)
    sword_icon = load_img(("Objects/pedang.png", "UI/pedang.png", "pedang.png"), (28, 28), (200, 210, 225), assets_dir)
    buy_potion_icon = load_img(("Objects/buy_potion.png", "UI/buy_potion.png", "buy_potion.png"), (28, 28), (235, 155, 55), assets_dir)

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

    def _muat_sprite_musuh(m):
        spr_file = m.get("sprite", "monster1.png")
        ukuran = (170, 170) if m.get("is_boss") else (155, 155)
        return load_img((f"Enemies/{spr_file}", spr_file, "Enemies/monster1.png"), ukuran, (95, 175, 75), assets_dir)

    def _muat_ulang_level(lv_target):
        nonlocal bg_img, antrean, musuh
        player["level"] = lv_target
        player["kill_level"] = 0
        player["menang"] = False
        player["hp"] = player["hp_max"]
        bg_img = load_bg_for_level(lv_target, (WIDTH, 430), assets_dir)
        antrean = buat_antrean_musuh(lv_target)
        musuh = ambil_musuh(lv_target, antrean)
        monster_sprite.image = _muat_sprite_musuh(musuh)

    bg_img = load_bg_for_level(player["level"], (WIDTH, 430), assets_dir)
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

    while True:
        dt = clock.tick(60) / 1000.0
        elapsed += dt
        if slash_timer > 0:
            slash_timer = max(0.0, slash_timer - dt)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                _simpan_progress_aman(akun_data, player)
                return {"action": "quit", "player": player, "akun": akun_data}

            if gameover_overlay.aktif:
                aksi_go = gameover_overlay.tangani_event(event)
                if aksi_go == "exit":
                    _simpan_progress_aman(akun_data, player)
                    return {"action": "exit", "goto": "level_select", "player": player, "akun": akun_data}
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
                    _simpan_progress_aman(akun_data, player)
                    return {"action": "exit", "goto": "level_select", "player": player, "akun": akun_data}
                continue

            if clear_overlay.aktif:
                aksi_clr = clear_overlay.tangani_event(event)
                if aksi_clr == "exit":
                    _simpan_progress_aman(akun_data, player)
                    return {"action": "exit", "goto": "level_select", "player": player, "akun": akun_data}
                if aksi_clr == "lanjut" and pending_next_level is not None:
                    level_baru = pending_next_level
                    pending_next_level = None
                    bg_img = load_bg_for_level(level_baru, (WIDTH, 430), assets_dir)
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
                    spawn_damage_popups(popups, dmg_ke_musuh, (monster_sprite.base_x, monster_sprite.base_y), font_dmg, (255, 240, 120))

                if player["hp"] < hp_player_sebelum:
                    dmg_ke_player = hp_player_sebelum - player["hp"]
                    monster_sprite.trigger_lunge()
                    hero_sprite.trigger_shake()
                    spawn_damage_popups(popups, dmg_ke_player, (hero_sprite.base_x, hero_sprite.base_y), font_dmg, (255, 115, 115))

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
        draw_hp_bar(screen, 16, 14, 220, 20, player["hp"], player["hp_max"], font_sm, f"{player_name} ({hero_label})")
        draw_hp_bar(screen, WIDTH - 226, 14, 210, 20, max(0, musuh["hp"]), musuh.get("hp_max", musuh["hp"]), font_sm, musuh["nama"])

        area_name = NAMA_AREA_LEVEL.get(player["level"], f"AREA {player['level']}")
        target_kill = TARGET_KILL_LEVEL.get(player["level"], 1)
        top_box = pygame.Rect(312, 14, 400, 56)
        draw_panel(screen, top_box)
        t1 = font_md.render(area_name.upper(), True, (250, 225, 140))
        t2 = font_sm.render(f"TARGET KILL: {player['kill_level']}/{target_kill} MONSTERS", True, (220, 230, 240))
        screen.blit(t1, (top_box.centerx - t1.get_width() // 2, top_box.y + 8))
        screen.blit(t2, (top_box.centerx - t2.get_width() // 2, top_box.y + 32))

        hero_sprite.draw(screen)
        monster_sprite.draw(screen)

        if slash_timer > 0:
            screen.blit(slash_img, slash_img.get_rect(center=(int(monster_sprite.x), int(monster_sprite.y))))
        for p in popups:
            p.draw(screen)

        draw_hp_bar(screen, 310, 205, 170, 22, player["hp"], player["hp_max"], font_sm, hero_label)
        draw_hp_bar(screen, 540, 205, 170, 22, max(0, musuh["hp"]), musuh.get("hp_max", musuh["hp"]), font_sm, musuh["nama"])

        pygame.draw.rect(screen, (26, 22, 18), pygame.Rect(0, 430, WIDTH, HEIGHT - 430))
        pygame.draw.line(screen, (175, 140, 78), (0, 430), (WIDTH, 430), 3)

        left_panel = pygame.Rect(14, 440, 352, 188)
        mid_panel = pygame.Rect(376, 440, 272, 188)
        right_panel = pygame.Rect(658, 440, 352, 188)
        draw_panel(screen, left_panel)
        draw_panel(screen, mid_panel)
        draw_panel(screen, right_panel)

        mouse_pos = pygame.mouse.get_pos()
        controls_enabled = not (modal.aktif or gameover_overlay.aktif or clear_overlay.aktif or victory_overlay.aktif)
        for rect, label, icon in (
            (btn_attack, "ATTACK", sword_icon),
            (btn_potion, f"POTION x{player['potion']}", potion_icon),
            (btn_armor, "ARMOR 35G", armor_icon),
            (btn_shop_potion, "BUY POTION 30G", buy_potion_icon),
        ):
            draw_action_button(screen, rect, label, icon, mouse_pos, font_sm, enabled=controls_enabled)

        draw_hp_bar(screen, mid_panel.x + 20, mid_panel.y + 22, mid_panel.width - 40, 24, player["hp"], player["hp_max"], font_sm, "HP")
        stats_lines = [
            f"PLAYER : {player_name}",
            f"HERO   : {hero_label} | LV.{player['level']}",
            f"GOLD   : {player['gold']}G | DEF:{player['defense']}",
            f"KILL   : {player['kill']} ({player['kill_level']}/{target_kill})",
        ]
        for idx, line in enumerate(stats_lines):
            st = font_sm.render(line[:30], True, (244, 225, 188))
            screen.blit(st, (mid_panel.x + 20, mid_panel.y + 60 + idx * 25))

        for idx, log_line in enumerate(logs[-4:]):
            lt = font_sm.render(log_line[:39], True, (238, 231, 213))
            screen.blit(lt, (right_panel.x + 18, right_panel.y + 18 + idx * 34))

        modal.gambar(screen)
        gameover_overlay.gambar(screen, mouse_pos)
        clear_overlay.gambar(screen, mouse_pos)
        victory_overlay.gambar(screen, mouse_pos, player, player_name)
        pygame.display.flip()


# ==============================================================================
# [7] FUNGSI PEMANGGIL TIAP LAYAR & LOOP UTAMA GAME UTUH
# ==============================================================================
def jalankan_intro(screen, clock, width=WIDTH, height=HEIGHT, assets_dir=None, edit_layout=False):
    ui = IntroLoginScreen(width=width, height=height, assets_dir=assets_dir, edit_layout=edit_layout)
    while True:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            hasil = ui.handle_event(event)
            if hasil is not None:
                return hasil
        ui.draw(screen)
        pygame.display.flip()


def jalankan_main_menu(screen, clock, width=WIDTH, height=HEIGHT, assets_dir=None, akun=None, edit_layout=False):
    ui = MainMenuScreen(width=width, height=height, assets_dir=assets_dir, akun=akun, edit_layout=edit_layout)
    while True:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return {"action": "quit"}
            hasil = ui.handle_event(event)
            if hasil is not None:
                return hasil
        ui.draw(screen)
        pygame.display.flip()


def jalankan_level_select(screen, clock, width=WIDTH, height=HEIGHT, assets_dir=None, akun=None, max_unlocked_level=MAX_LEVEL, edit_layout=False):
    ui = LevelSelectScreen(
        width=width,
        height=height,
        assets_dir=assets_dir,
        akun=akun,
        max_unlocked_level=max_unlocked_level,
        edit_layout=edit_layout,
    )
    while True:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return {"action": "quit"}
            hasil = ui.handle_event(event)
            if hasil is not None:
                return hasil
        ui.draw(screen)
        pygame.display.flip()


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Dungeon of Numbers")
    clock = pygame.time.Clock()

    halaman = "login"
    akun_aktif = None

    while True:
        if halaman == "login":
            hasil_login = jalankan_intro(screen, clock, WIDTH, HEIGHT, DEFAULT_ASSETS_DIR, edit_layout=False)
            if not hasil_login:
                break
            akun_aktif = hasil_login
            halaman = "main_menu"

        elif halaman == "main_menu":
            hasil_menu = jalankan_main_menu(screen, clock, WIDTH, HEIGHT, DEFAULT_ASSETS_DIR, akun_aktif, edit_layout=False)
            aksi = (hasil_menu or {}).get("action")
            if aksi == "quit":
                break
            if aksi in ("login", "logout"):
                akun_aktif = None
                halaman = "login"
            elif aksi == "start":
                akun_aktif = (hasil_menu or {}).get("akun") or akun_aktif
                halaman = "level_select"

        elif halaman == "level_select":
            hasil_lv = jalankan_level_select(
                screen,
                clock,
                WIDTH,
                HEIGHT,
                DEFAULT_ASSETS_DIR,
                akun_aktif,
                max_unlocked_level=MAX_LEVEL,
                edit_layout=False,
            )
            aksi_lv = (hasil_lv or {}).get("action")
            if aksi_lv == "quit":
                break
            if aksi_lv in ("exit", "back_to_menu", "main_menu"):
                akun_aktif = (hasil_lv or {}).get("akun") or akun_aktif
                halaman = "main_menu"
            elif aksi_lv == "play_level":
                akun_aktif = (hasil_lv or {}).get("akun") or akun_aktif
                lv_dipilih = int((hasil_lv or {}).get("level", 1))
                hasil_battle = jalankan_battle(
                    screen,
                    clock,
                    akun=akun_aktif,
                    start_level=lv_dipilih,
                    assets_dir=DEFAULT_ASSETS_DIR,
                )
                if (hasil_battle or {}).get("action") == "quit":
                    break
                halaman = "level_select"

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
