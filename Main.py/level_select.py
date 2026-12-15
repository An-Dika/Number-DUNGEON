# ==============================================================================
# [1] IMPORT MODUL & PENYIAPAN PATH FOLDER
# ==============================================================================
import json
import math
import os
import sys
import pygame

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)

# Memastikan folder proyek bisa di-import saat dijalankan dari mana saja
for p in (CURRENT_DIR, PARENT_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

HERO_LABELS = {
    "hero1": "KNIGHT",
    "hero2": "RANGER",
    "hero3": "ASSASSIN",
    "hero4": "MAGE",
}

LAYOUT_FILE = os.path.join(CURRENT_DIR, "layout_level_select.json")
HANDLE_SIZE = 12


def sfx_klik():
    main_mod = sys.modules.get("__main__")
    fn = getattr(main_mod, "putar_sfx_klik", None)
    if callable(fn):
        fn()


def sfx_pilih():
    main_mod = sys.modules.get("__main__")
    fn = getattr(main_mod, "putar_sfx_pilih", None)
    if callable(fn):
        fn()


# ==============================================================================
# [2] FUNGSI BANTUAN (HELPER) PENCARIAN & PEMUATAN ASET GAMBAR
# ==============================================================================
def normalisasi_hero_id(nilai):
    """Menyeragamkan berbagai input nama/kode hero menjadi 'hero1' s.d. 'hero4'."""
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
    """Mencari path file aset yang tersedia dari beberapa kandidat direktori."""
    roots = []
    if assets_dir:
        roots.append(assets_dir)
    roots.extend(
        [
            os.path.join(PARENT_DIR, "assets"),
            os.path.join(CURRENT_DIR, "assets"),
            PARENT_DIR,
            CURRENT_DIR,
        ]
    )

    for root in roots:
        if not root or not os.path.exists(root):
            continue
        for rel in rel_paths:
            for cand in (rel, rel.replace(" ", "_")):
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
    """Menjadikan latar putih/terang di sudut gambar menjadi transparan."""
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


def _muat_crop(assets_dir, rel_paths):
    """Memuat gambar ber-alpha, membersihkan latar terang, lalu memotong margin kosong."""
    full = _cari_file(assets_dir, rel_paths)
    if not full:
        return None
    raw = pygame.image.load(full).convert_alpha()
    img = _bersihkan_latar_putih(raw)
    bbox = img.get_bounding_rect(min_alpha=15)
    if bbox.width > 0 and bbox.height > 0:
        img = img.subsurface(bbox).copy()
    return img


def _muat_bg(assets_dir, rel_paths, size, fallback_color=(18, 24, 30)):
    """Memuat gambar background dan menyesuaikannya dengan ukuran layar."""
    full = _cari_file(assets_dir, rel_paths)
    if full:
        img = pygame.image.load(full).convert()
        return pygame.transform.smoothscale(img, size)
    surf = pygame.Surface(size)
    surf.fill(fallback_color)
    return surf


# ==============================================================================
# [3] CLASS LAYAR PILIH LEVEL + MODE GESER & ZOOM OUT/IN ELEMEN & TEKS
# ==============================================================================
class LevelSelectScreen:
    def __init__(self, width=1024, height=640, assets_dir=None, akun=None, max_unlocked_level=5, edit_layout=True):
        # --- [3A] Konfigurasi dasar & data akun pemain ---
        self.width = width
        self.height = height
        self.assets_dir = assets_dir
        self.edit_layout = edit_layout
        self.akun = dict(akun or {})
        self.akun["hero_id"] = normalisasi_hero_id(self.akun.get("hero_id", "hero1"))
        self.akun["hero_label"] = self.akun.get("hero_label") or HERO_LABELS[self.akun["hero_id"]]
        self.max_unlocked_level = max(1, min(5, int(max_unlocked_level or 5)))

        # --- [3B] Pengaturan font ---
        self.font_title = pygame.font.SysFont("georgia", 24, bold=True)
        self.font_sub = pygame.font.SysFont("consolas", 13, bold=True)
        self.font_lv = pygame.font.SysFont("georgia", 18, bold=True)
        self.font_btn = pygame.font.SysFont("georgia", 18, bold=True)
        self.font_msg = pygame.font.SysFont("consolas", 13, bold=True)
        self.font_dbg = pygame.font.SysFont("consolas", 12, bold=True)

        # --- [3C] Pemuatan background, kartu level, tombol exit, & hero ---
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
        self.hero_raw_img = self._load_selected_hero_raw()
        self.hero_img = self.hero_raw_img.copy() if self.hero_raw_img is not None else None
        self.btn_exit_raw = _muat_crop(self.assets_dir, ("UI/exit.png", "Antarmuka/exit.png", "exit.png"))
        self.level_card_imgs = [
            _muat_crop(self.assets_dir, (f"UI/level{i}.png", f"Antarmuka/level{i}.png", f"level{i}.png"))
            for i in range(1, 6)
        ]

        # --- [3D] Koordinat jalur level & kotak elemen utama ---
        base_centers = [
            (188, 488),  # Level 1: jalan batu depan kiri
            (342, 430),  # Level 2: tangga menuju jembatan
            (498, 376),  # Level 3: jembatan batu tengah
            (634, 304),  # Level 4: tanjakan setelah jembatan
            (726, 206),  # Level 5: gerbang rune di ujung jalur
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
        self.hero_marker_rect = pygame.Rect(
            sel_r.centerx - marker_w // 2,
            sel_r.top - marker_h - 4,
            marker_w,
            marker_h,
        )

        # --- [3E] Kotak tiap teks (bisa digeser & di-zoom out/in sendiri-sendiri) ---
        self.hdr_title_rect = pygame.Rect(self.hdr_rect.x + 18, self.hdr_rect.y + 10, 320, 28)
        self.hdr_info_rect = pygame.Rect(self.hdr_rect.x + 18, self.hdr_rect.y + 44, 380, 22)
        self.level_text_rects = [
            pygame.Rect(r.x + 6, r.y + 8, r.w - 12, r.h - 16) for r in self.level_rects
        ]
        self.exit_text_rect = pygame.Rect(
            self.exit_rect.x + 12,
            self.exit_rect.y + 8,
            self.exit_rect.w - 24,
            self.exit_rect.h - 16,
        )
        self.msg_text_rect = pygame.Rect(self.width // 2 - 180, self.height - 46, 360, 24)

        self.pesan = ""

        # Muat layout tersimpan jika ada, lalu sesuaikan ukuran gambar
        self._muat_layout_tersimpan()
        self._refresh_scaled_assets()

        # State mode edit (geser & zoom out/in)
        self.dragging_name = None
        self.resizing_name = None
        self.selected_name = "LV_1"
        self.drag_offset = (0, 0)

    def _daftar_rects(self):
        """Mengembalikan kamus semua kotak elemen & teks yang bisa diedit."""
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

    def _resize_handle_rect(self, rect):
        """Kotak gagang pojok kanan bawah untuk zoom out / zoom in."""
        return pygame.Rect(
            rect.right - HANDLE_SIZE,
            rect.bottom - HANDLE_SIZE,
            HANDLE_SIZE,
            HANDLE_SIZE,
        )

    def _muat_layout_tersimpan(self):
        """Membaca posisi & ukuran tersimpan dari layout_level_select.json jika ada."""
        if not os.path.exists(LAYOUT_FILE):
            return
        try:
            with open(LAYOUT_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            rects = self._daftar_rects()
            for nama, r in rects.items():
                if nama in data and len(data[nama]) == 4:
                    r.x, r.y, r.w, r.h = [int(v) for v in data[nama]]
            self.level_centers = [r.center for r in self.level_rects]
        except Exception:
            pass

    def _simpan_layout(self):
        """Menyimpan posisi & ukuran semua elemen/teks ke JSON dan mencetak ke terminal."""
        rects = self._daftar_rects()
        data = {nama: [r.x, r.y, r.w, r.h] for nama, r in rects.items()}
        try:
            with open(LAYOUT_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

        print("\n=== POSISI & UKURAN LEVEL SELECT (Tersimpan ke layout_level_select.json) ===")
        for nama, r in rects.items():
            print(f"{nama:12s}: x={r.x}, y={r.y}, w={r.w}, h={r.h}")
        print("===========================================================================\n")

    def _refresh_scaled_assets(self):
        """Menyesuaikan ukuran gambar tombol EXIT & hero marker dengan ukuran rect saat ini."""
        if self.btn_exit_raw is not None and self.exit_rect.w > 0 and self.exit_rect.h > 0:
            self.btn_exit_img = pygame.transform.smoothscale(self.btn_exit_raw, self.exit_rect.size)
        else:
            self.btn_exit_img = None

        if self.hero_raw_img is not None and self.hero_marker_rect.w > 0 and self.hero_marker_rect.h > 0:
            self.hero_img = pygame.transform.smoothscale(self.hero_raw_img, self.hero_marker_rect.size)
        else:
            self.hero_img = None

    def _load_selected_hero_raw(self):
        """Memuat sprite hero yang sedang aktif dipilih pemain."""
        hero_id = normalisasi_hero_id(self.akun.get("hero_id", "hero1"))
        full = _cari_file(
            self.assets_dir,
            (f"Character/{hero_id}.png", f"Character/{hero_id}.jpg", f"{hero_id}.png", "Character/hero1.png"),
        )
        if full:
            raw = pygame.image.load(full).convert_alpha()
            img = _bersihkan_latar_putih(raw)
            bbox = img.get_bounding_rect(min_alpha=15)
            if bbox.width > 0 and bbox.height > 0:
                img = img.subsurface(bbox).copy()
            return img
        return None

    def _zoom_rect(self, r, factor, anchor_center=True):
        """Zoom out (<1.0) atau zoom in (>1.0) kotak elemen/teks."""
        old_center = r.center
        r.w = max(24, int(round(r.w * factor)))
        r.h = max(16, int(round(r.h * factor)))
        if anchor_center:
            r.center = old_center

    def _kembali_ke_main_menu(self):
        """Mengembalikan sinyal kembali ke halaman Main Menu."""
        return {
            "action": "back_to_menu",
            "goto": "main_menu",
            "akun": self.akun,
        }

    def _mulai_level(self, lv):
        """Memulai level yang dipilih bila sudah terbuka dan mengembalikan data ke game."""
        lv = max(1, min(5, int(lv)))
        if lv > self.max_unlocked_level:
            self.pesan = f"Level {lv} masih terkunci!"
            return None

        self.selected_level = lv
        sel_r = self.level_rects[lv - 1]
        self.hero_marker_rect.centerx = sel_r.centerx
        self.hero_marker_rect.bottom = sel_r.top - 4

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
        """Menangani event mode edit (geser & zoom out/in) serta pemilihan level normal."""
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F1:
            self.edit_layout = not self.edit_layout
            self.dragging_name = None
            self.resizing_name = None
            return None

        if self.edit_layout:
            rects = self._daftar_rects()
            urutan_klik = (
                "HDR_TITLE", "HDR_INFO",
                "LV_TXT_1", "LV_TXT_2", "LV_TXT_3", "LV_TXT_4", "LV_TXT_5",
                "EXIT_TXT", "MSG_TXT",
                "HERO_MARKER",
                "LV_1", "LV_2", "LV_3", "LV_4", "LV_5",
                "BTN_EXIT", "HDR_BOX",
            )

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = event.pos

                if self.selected_name in rects:
                    sel_r = rects[self.selected_name]
                    if self._resize_handle_rect(sel_r).collidepoint(pos):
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
                    mx, my = event.pos
                    r.w = max(24, mx - r.x)
                    r.h = max(16, my - r.y)
                    return None
                if self.dragging_name and self.dragging_name in rects:
                    r = rects[self.dragging_name]
                    mx, my = event.pos
                    r.x = mx - self.drag_offset[0]
                    r.y = my - self.drag_offset[1]
                    return None

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if self.dragging_name or self.resizing_name:
                    self.dragging_name = None
                    self.resizing_name = None
                    self.level_centers = [r.center for r in self.level_rects]
                    self._refresh_scaled_assets()
                    self._simpan_layout()
                    return None

            elif event.type == pygame.MOUSEWHEEL and self.selected_name in rects:
                r = rects[self.selected_name]
                factor = 1.08 if event.y > 0 else 0.92
                self._zoom_rect(r, factor)
                self.level_centers = [rec.center for rec in self.level_rects]
                self._refresh_scaled_assets()
                self._simpan_layout()
                return None

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_s:
                    self.level_centers = [rec.center for rec in self.level_rects]
                    self._refresh_scaled_assets()
                    self._simpan_layout()
                    return None
                elif self.selected_name in rects:
                    r = rects[self.selected_name]
                    step = 10 if (pygame.key.get_mods() & pygame.KMOD_SHIFT) else 2
                    changed = False
                    if event.key == pygame.K_LEFT:
                        r.x -= step
                        changed = True
                    elif event.key == pygame.K_RIGHT:
                        r.x += step
                        changed = True
                    elif event.key == pygame.K_UP:
                        r.y -= step
                        changed = True
                    elif event.key == pygame.K_DOWN:
                        r.y += step
                        changed = True
                    elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS, pygame.K_z):
                        self._zoom_rect(r, 0.92)
                        changed = True
                    elif event.key in (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS, pygame.K_x):
                        self._zoom_rect(r, 1.08)
                        changed = True

                    if changed:
                        self.level_centers = [rec.center for rec in self.level_rects]
                        self._refresh_scaled_assets()
                        self._simpan_layout()
                        return None

        # --- Interaksi normal saat tidak menggeser elemen ---
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos

            for idx, rect in enumerate(self.level_rects):
                lv = idx + 1
                if rect.collidepoint(pos):
                    if lv > self.max_unlocked_level:
                        sfx_klik()
                        self.pesan = f"Level {lv} masih terkunci!"
                        return None
                    sfx_pilih()
                    self.pesan = ""
                    return self._mulai_level(lv)

            if self.exit_rect.collidepoint(pos):
                sfx_klik()
                return self._kembali_ke_main_menu()

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                sfx_klik()
                return self._kembali_ke_main_menu()
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                sfx_pilih()
                return self._mulai_level(self.selected_level)
            if event.key in (pygame.K_1, pygame.K_KP1):
                sfx_pilih()
                return self._mulai_level(1)
            if event.key in (pygame.K_2, pygame.K_KP2):
                sfx_pilih()
                return self._mulai_level(2)
            if event.key in (pygame.K_3, pygame.K_KP3):
                sfx_pilih()
                return self._mulai_level(3)
            if event.key in (pygame.K_4, pygame.K_KP4):
                sfx_pilih()
                return self._mulai_level(4)
            if event.key in (pygame.K_5, pygame.K_KP5):
                sfx_pilih()
                return self._mulai_level(5)

        return None

    def _draw_text_in_rect(self, surface, text, font, color, rect, align="center"):
        """Menggambar teks dan menyesuaikannya agar muat di dalam kotak teks (rect)."""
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
        """Menggambar garis titik-titik penghubung antar titik level."""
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

    def _draw_edit_overlay(self, surface):
        """Menggambar bingkai bantu, gagang zoom out/in, dan info kontrol."""
        rects = self._daftar_rects()
        for nama, r in rects.items():
            is_sel = nama in (self.selected_name, self.dragging_name, self.resizing_name)
            col = (255, 220, 70) if is_sel else (90, 210, 255)
            pygame.draw.rect(surface, col, r, width=3 if is_sel else 1)

            if is_sel:
                handle = self._resize_handle_rect(r)
                pygame.draw.rect(surface, (255, 230, 70), handle)
                pygame.draw.rect(surface, (20, 20, 20), handle, width=1)

            if is_sel or not nama.endswith("_TXT"):
                tag = f"{nama} ({r.x},{r.y}) {r.w}x{r.h}"
                t_surf = self.font_dbg.render(tag, True, (255, 255, 255))
                bg = pygame.Surface((t_surf.get_width() + 6, t_surf.get_height() + 2))
                bg.fill((15, 18, 24))
                surface.blit(bg, (r.x, max(2, r.y - bg.get_height())))
                surface.blit(t_surf, (r.x + 3, max(3, r.y - bg.get_height() + 1)))

        hint = (
            f"PILIH: [{self.selected_name}] | Drag: geser | Pojok kuning / Scroll / -(+zoom out) / +(zoom in) | "
            f"Panah: geser | S: simpan | F1: tutup"
        )
        h_surf = self.font_dbg.render(hint, True, (255, 245, 140))
        bar = pygame.Surface((h_surf.get_width() + 12, h_surf.get_height() + 6))
        bar.fill((12, 14, 20))
        pygame.draw.rect(bar, (255, 210, 80), bar.get_rect(), width=1)
        surface.blit(bar, (12, self.height - bar.get_height() - 10))
        surface.blit(h_surf, (18, self.height - bar.get_height() - 7))

    def draw(self, surface):
        """Menggambar seluruh elemen layar pilih level ke layar."""
        surface.blit(self.bg_img, (0, 0))

        path_layer = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self._draw_dashed_path(path_layer)
        surface.blit(path_layer, (0, 0))

        mouse_pos = pygame.mouse.get_pos()
        nama = self.akun.get("username", "larey")
        hero_lbl = self.akun.get("hero_label") or HERO_LABELS[self.akun["hero_id"]]

        # 1. Kotak header & teks info pemain
        hdr_surf = pygame.Surface(self.hdr_rect.size, pygame.SRCALPHA)
        pygame.draw.rect(hdr_surf, (18, 23, 31, 210), hdr_surf.get_rect(), border_radius=10)
        pygame.draw.rect(hdr_surf, (218, 174, 76, 230), hdr_surf.get_rect(), width=2, border_radius=10)
        surface.blit(hdr_surf, self.hdr_rect)

        self._draw_text_in_rect(surface, "JALUR LEVEL 1 - 5", self.font_title, (255, 232, 152), self.hdr_title_rect, "left")
        self._draw_text_in_rect(surface, f"PLAYER: {nama}   |   HERO: {hero_lbl}", self.font_sub, (220, 228, 240), self.hdr_info_rect, "left")

        # 2. Tombol level 1 - 5, label level, & marker hero aktif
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
                    fill = (28, 32, 38, 190)
                    border = (115, 122, 132, 190)
                elif is_sel or is_hov:
                    fill = (224, 164, 42, 240)
                    border = (255, 238, 165, 255)
                else:
                    fill = (26, 33, 44, 225)
                    border = (214, 170, 74, 235)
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

        # 3. Tombol EXIT & teks EXIT
        exit_hov = self.exit_rect.collidepoint(mouse_pos)
        if self.btn_exit_img is not None:
            surface.blit(self.btn_exit_img, self.exit_rect)
            if exit_hov:
                ov = pygame.Surface(self.exit_rect.size, pygame.SRCALPHA)
                ov.fill((255, 120, 100, 38))
                surface.blit(ov, self.exit_rect)
        else:
            pygame.draw.rect(
                surface,
                (156, 42, 36) if exit_hov else (112, 28, 24),
                self.exit_rect,
                border_radius=8,
            )
            pygame.draw.rect(surface, (235, 185, 102), self.exit_rect, width=2, border_radius=8)

        self._draw_text_in_rect(surface, "EXIT", self.font_btn, (255, 234, 228), self.exit_text_rect, "center")

        # 4. Pesan status (misalnya level terkunci)
        if self.pesan:
            self._draw_text_in_rect(surface, self.pesan, self.font_msg, (255, 120, 96), self.msg_text_rect, "center")

        if self.edit_layout:
            self._draw_edit_overlay(surface)


# ==============================================================================
# [4] FUNGSI PEMANGGIL LAYAR & PENGETESAN MANDIRI
# ==============================================================================
def jalankan_level_select(screen, clock, width=1024, height=640, assets_dir=None, akun=None, max_unlocked_level=5, edit_layout=False):
    """Menjalankan loop layar Pilih Level sampai pemain memilih level atau kembali ke Main Menu."""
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
                return ui._kembali_ke_main_menu()
            hasil = ui.handle_event(event)
            if hasil is not None:
                return hasil

        ui.draw(screen)
        pygame.display.flip()


if __name__ == "__main__":
    pygame.init()
    cand = [
        os.path.join(PARENT_DIR, "assets"),
        os.path.join(CURRENT_DIR, "assets"),
    ]
    a_dir = next((p for p in cand if os.path.exists(p)), None)
    scr = pygame.display.set_mode((1024, 640))
    pygame.display.set_caption("Dungeon of Number - Pilih Level")
    clk = pygame.time.Clock()
    akun_aktif = {
        "user_id": 1,
        "username": "larey",
        "hero_id": "hero1",
        "hero_label": "KNIGHT",
        "progress": {"level": 1, "score": 0, "hp": 100},
    }

    from main_menu import jalankan_main_menu

    while True:
        hasil = jalankan_level_select(
            scr,
            clk,
            1024,
            640,
            a_dir,
            akun_aktif,
            max_unlocked_level=5,
            edit_layout=False,
        )
        print("Hasil:", hasil)
        aksi = (hasil or {}).get("action")
        if aksi in ("exit", "back_to_menu", "main_menu"):
            akun_aktif = (hasil or {}).get("akun") or akun_aktif
            hasil_menu = jalankan_main_menu(scr, clk, 1024, 640, a_dir, akun_aktif, edit_layout=False)
            if (hasil_menu or {}).get("action") == "start":
                akun_aktif = (hasil_menu or {}).get("akun") or akun_aktif
            elif (hasil_menu or {}).get("action") in ("login", "logout"):
                akun_aktif = None
                break
        elif aksi == "play_level":
            akun_aktif = (hasil or {}).get("akun") or akun_aktif
            break
        else:
            break

    pygame.quit()
