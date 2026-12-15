# ==============================================================================
# [1] IMPORT MODUL & PENYIAPAN PATH FOLDER
# ==============================================================================
import json
import os
import sys
import pygame

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)

# Menambahkan folder saat ini dan folder induk agar modul lain bisa di-import
for p in (CURRENT_DIR, PARENT_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

HERO_LABELS = {
    "hero1": "KNIGHT",
    "hero2": "RANGER",
    "hero3": "ASSASSIN",
    "hero4": "MAGE",
}

LAYOUT_FILE = os.path.join(CURRENT_DIR, "layout_main_menu.json")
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
    """Menyeragamkan berbagai format nama/kode hero menjadi 'hero1' s.d. 'hero4'."""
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
    """Mencari path file aset yang tersedia dari beberapa kandidat folder."""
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
    """Menghapus latar putih/terang di sudut gambar menjadi transparan."""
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
    """Memuat gambar background dan menyesuaikannya ke ukuran layar."""
    full = _cari_file(assets_dir, rel_paths)
    if full:
        img = pygame.image.load(full).convert()
        return pygame.transform.smoothscale(img, size)
    surf = pygame.Surface(size)
    surf.fill(fallback_color)
    return surf


# ==============================================================================
# [3] CLASS LAYAR MAIN MENU + MODE GESER & ZOOM OUT/IN ELEMEN & TEKS
# ==============================================================================
class MainMenuScreen:
    def __init__(self, width=1024, height=640, assets_dir=None, akun=None, edit_layout=True):
        # --- [3A] Konfigurasi dasar & data akun ---
        self.width = width
        self.height = height
        self.assets_dir = assets_dir
        self.akun = dict(akun or {})
        self.edit_layout = edit_layout
        self.tag_manual_override = False

        # --- [3B] Pengaturan font ---
        self.font_start = pygame.font.SysFont("georgia", 24, bold=True)
        self.font_exit = pygame.font.SysFont("georgia", 18, bold=True)
        self.font_player = pygame.font.SysFont("georgia", 19, bold=True)
        self.font_stat = pygame.font.SysFont("consolas", 13, bold=True)
        self.font_tag = pygame.font.SysFont("consolas", 12, bold=True)
        self.font_label = pygame.font.SysFont("consolas", 13, bold=True)
        self.font_input = pygame.font.SysFont("georgia", 17, bold=True)
        self.font_msg = pygame.font.SysFont("consolas", 13, bold=True)
        self.font_dbg = pygame.font.SysFont("consolas", 12, bold=True)

        # --- [3C] Pemuatan background & aset UI ---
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

        self.frame_profil_raw = _muat_crop(
            self.assets_dir, ("UI/frame_profil.png", "Antarmuka/frame_profil.png", "frame_profil.png")
        )
        self.plakat_nama_raw = _muat_crop(
            self.assets_dir, ("UI/plakat_nama.png", "Antarmuka/plakat_nama.png", "plakat_nama.png")
        )
        self.input_nama_raw = _muat_crop(
            self.assets_dir, ("UI/input_nama.png", "Antarmuka/input_nama.png", "input_nama.png")
        )
        self.btn_start_raw = _muat_crop(
            self.assets_dir, ("UI/start.png", "Antarmuka/start.png", "start.png")
        )
        self.btn_exit_raw = _muat_crop(
            self.assets_dir, ("UI/exit.png", "Antarmuka/exit.png", "exit.png")
        )
        self.magic_ring_raw = _muat_crop(
            self.assets_dir,
            ("UI/lingkaran_sihir.png", "Antarmuka/lingkaran_sihir.png", "lingkaran_sihir.png")
        )

        # --- [3D] Avatar & karakter hero ---
        self.avatars = self._load_avatars()
        saved_avatar = self.akun.get("avatar_id", "cowok")
        self.selected_avatar_idx = next(
            (i for i, a in enumerate(self.avatars) if a["id"] == saved_avatar), 0
        )

        self.heroes = self._load_heroes_normalized(target_height=148)
        saved_hero = normalisasi_hero_id(self.akun.get("hero_id", "hero1"))
        self.selected_hero_idx = next(
            (i for i, h in enumerate(self.heroes) if h["id"] == saved_hero), 0
        )

        # --- [3E] Kotak utama (elemen UI & hero) ---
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
            cx = hero_xs[idx]
            rect = pygame.Rect(0, 0, max(110, spr.get_width() + 18), spr.get_height() + 28)
            rect.centerx = cx
            rect.bottom = feet_y + 12
            self.hero_rects.append(rect)

        # --- [3F] Kotak tiap teks (bisa digeser & di-zoom out/in sendiri-sendiri) ---
        self.player_text_rect = pygame.Rect(160, 46, 220, 26)
        self.stat_text_rect = pygame.Rect(162, 76, 265, 22)
        self.tag_text_rect = pygame.Rect(198, 222, 164, 26)
        self.lbl_input_rect = pygame.Rect(422, 538, 180, 20)
        self.val_input_rect = pygame.Rect(396, 571, 236, 32)
        self.start_text_rect = pygame.Rect(782, 506, 172, 44)
        self.exit_text_rect = pygame.Rect(794, 571, 148, 34)
        self.msg_text_rect = pygame.Rect(362, 614, 300, 20)

        default_name = str(self.akun.get("username", "larey")).strip()[:16]
        self.player_name = default_name
        self.name_input_active = False

        # Muat layout tersimpan jika ada, lalu sesuaikan gambar ke ukuran kotak
        self._muat_layout_tersimpan()
        self._sinkronkan_tag_ke_hero_terpilih(paksa=True)
        self._refresh_scaled_assets()

        self.pesan = ""
        self.pesan_warna = (255, 120, 96)

        # State mode edit (geser & zoom out/in)
        self.dragging_name = None
        self.resizing_name = None
        self.selected_name = "HERO_1"
        self.drag_offset = (0, 0)

    def _sinkronkan_tag_ke_hero_terpilih(self, paksa=False):
        """Memindahkan posisi TAG_TXT ke atas hero yang sedang dipilih."""
        if self.tag_manual_override and not paksa:
            return
        if not self.hero_rects or not (0 <= self.selected_hero_idx < len(self.hero_rects)):
            return
        target_hero = self.hero_rects[self.selected_hero_idx]
        self.tag_text_rect.centerx = target_hero.centerx
        self.tag_text_rect.bottom = target_hero.top - 8

    def _daftar_rects(self):
        """Mengembalikan kamus semua kotak elemen & teks yang bisa diedit."""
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

    def _resize_handle_rect(self, rect):
        """Kotak gagang pojok kanan bawah untuk zoom out / zoom in."""
        return pygame.Rect(
            rect.right - HANDLE_SIZE,
            rect.bottom - HANDLE_SIZE,
            HANDLE_SIZE,
            HANDLE_SIZE,
        )

    def _muat_layout_tersimpan(self):
        """Membaca posisi & ukuran tersimpan dari layout_main_menu.json jika ada."""
        if not os.path.exists(LAYOUT_FILE):
            return
        try:
            with open(LAYOUT_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            rects = self._daftar_rects()
            for nama, r in rects.items():
                if nama in data and len(data[nama]) == 4:
                    r.x, r.y, r.w, r.h = [int(v) for v in data[nama]]
        except Exception:
            pass

    def _simpan_layout(self):
        """Menyimpan posisi & ukuran semua elemen/teks ke file JSON dan mencetak ke terminal."""
        rects = self._daftar_rects()
        data = {nama: [r.x, r.y, r.w, r.h] for nama, r in rects.items()}
        try:
            with open(LAYOUT_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

        print("\n=== POSISI & UKURAN MAIN MENU (Tersimpan ke layout_main_menu.json) ===")
        for nama, r in rects.items():
            print(f"{nama:12s}: x={r.x}, y={r.y}, w={r.w}, h={r.h}")
        print("========================================================================\n")

    def _refresh_scaled_assets(self):
        """Menyesuaikan ukuran gambar UI & sprite hero dengan ukuran rect saat ini."""
        self.frame_profil_img = (
            pygame.transform.smoothscale(self.frame_profil_raw, self.frame_rect.size)
            if self.frame_profil_raw is not None and self.frame_rect.w > 0 and self.frame_rect.h > 0
            else None
        )
        self.plakat_img = (
            pygame.transform.smoothscale(self.plakat_nama_raw, self.plakat_rect.size)
            if self.plakat_nama_raw is not None and self.plakat_rect.w > 0 and self.plakat_rect.h > 0
            else None
        )
        self.input_img = (
            pygame.transform.smoothscale(self.input_nama_raw, self.input_rect.size)
            if self.input_nama_raw is not None and self.input_rect.w > 0 and self.input_rect.h > 0
            else None
        )
        self.start_img = (
            pygame.transform.smoothscale(self.btn_start_raw, self.start_rect.size)
            if self.btn_start_raw is not None and self.start_rect.w > 0 and self.start_rect.h > 0
            else None
        )
        self.exit_img = (
            pygame.transform.smoothscale(self.btn_exit_raw, self.exit_rect.size)
            if self.btn_exit_raw is not None and self.exit_rect.w > 0 and self.exit_rect.h > 0
            else None
        )

        for idx, hr in enumerate(self.heroes):
            raw_spr = hr.get("raw_img")
            if raw_spr is not None and idx < len(self.hero_rects):
                r = self.hero_rects[idx]
                spr_w = max(20, r.w - 18)
                spr_h = max(20, r.h - 28)
                hr["img"] = pygame.transform.smoothscale(raw_spr, (spr_w, spr_h))

    def _load_avatars(self):
        """Memuat gambar avatar Cowok & Cewek."""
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
                txt = self.font_player.render(s["label"][0], True, (255, 255, 255))
                img.blit(txt, (43 - txt.get_width() // 2, 43 - txt.get_height() // 2))
            out.append({"id": s["id"], "label": s["label"], "img": img})
        return out

    def _load_heroes_normalized(self, target_height=148):
        """Memuat 4 karakter hero dengan tinggi awal yang dinormalisasi."""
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
                new_w = max(1, int(round(img.get_width() * ratio)))
                norm_img = pygame.transform.smoothscale(img, (new_w, target_height))
            else:
                norm_img = pygame.Surface((78, target_height), pygame.SRCALPHA)
                pygame.draw.rect(norm_img, s["fallback"], (10, 14, 58, target_height - 20), border_radius=10)
            out.append({"id": s["id"], "label": s["label"], "img": norm_img, "raw_img": norm_img.copy()})
        return out

    def _set_pesan(self, teks, warna=(255, 120, 96)):
        self.pesan = teks
        self.pesan_warna = warna

    def _zoom_rect(self, r, factor, anchor_center=True):
        """Zoom out (<1.0) atau zoom in (>1.0) kotak elemen/teks."""
        old_center = r.center
        new_w = max(24, int(round(r.w * factor)))
        new_h = max(16, int(round(r.h * factor)))
        r.w, r.h = new_w, new_h
        if anchor_center:
            r.center = old_center

    def _kembali_ke_login(self):
        """Mengembalikan sinyal kembali ke halaman login."""
        return {
            "action": "login",
            "logout": True,
            "goto": "login",
        }

    def _mulai_game(self):
        """Memvalidasi nama pemain lalu mengembalikan data pilihan untuk masuk ke Level Select."""
        nama = self.player_name.strip()
        if not nama:
            self._set_pesan("Isi nama akun dulu sebelum START!", (255, 120, 96))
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
        """Menangani event mode edit (geser & zoom out/in) serta interaksi menu normal."""
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F1:
            self.edit_layout = not self.edit_layout
            self.dragging_name = None
            self.resizing_name = None
            return None

        if self.edit_layout:
            rects = self._daftar_rects()
            urutan_klik = (
                "PLAYER_TXT", "STAT_TXT", "TAG_TXT", "LBL_INPUT", "VAL_INPUT",
                "START_TXT", "EXIT_TXT", "MSG_TXT",
                "BTN_START", "BTN_EXIT", "INPUT_BOX", "PLAKAT", "AVATAR_FRAME",
                "HERO_1", "HERO_2", "HERO_3", "HERO_4",
            )

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = event.pos

                if self.selected_name in rects:
                    sel_r = rects[self.selected_name]
                    if self._resize_handle_rect(sel_r).collidepoint(pos):
                        self.resizing_name = self.selected_name
                        if self.selected_name == "TAG_TXT":
                            self.tag_manual_override = True
                        return None

                for nama in urutan_klik:
                    r = rects[nama]
                    if r.collidepoint(pos):
                        self.selected_name = nama
                        if self._resize_handle_rect(r).collidepoint(pos):
                            self.resizing_name = nama
                            if nama == "TAG_TXT":
                                self.tag_manual_override = True
                        else:
                            self.dragging_name = nama
                            self.drag_offset = (pos[0] - r.x, pos[1] - r.y)
                            if nama == "TAG_TXT":
                                self.tag_manual_override = True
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
                    if self.dragging_name.startswith("HERO_"):
                        self._sinkronkan_tag_ke_hero_terpilih()
                    return None

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if self.dragging_name or self.resizing_name:
                    self.dragging_name = None
                    self.resizing_name = None
                    self._refresh_scaled_assets()
                    self._simpan_layout()
                    return None

            elif event.type == pygame.MOUSEWHEEL and self.selected_name in rects:
                r = rects[self.selected_name]
                factor = 1.08 if event.y > 0 else 0.92
                self._zoom_rect(r, factor)
                if self.selected_name == "TAG_TXT":
                    self.tag_manual_override = True
                elif self.selected_name.startswith("HERO_"):
                    self._sinkronkan_tag_ke_hero_terpilih()
                self._refresh_scaled_assets()
                self._simpan_layout()
                return None

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_s:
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
                        if self.selected_name == "TAG_TXT":
                            self.tag_manual_override = True
                        elif self.selected_name.startswith("HERO_"):
                            self._sinkronkan_tag_ke_hero_terpilih()
                        self._refresh_scaled_assets()
                        self._simpan_layout()
                        return None

        # --- Interaksi normal saat tidak menggeser elemen ---
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            self.name_input_active = self.input_rect.collidepoint(pos)
            if self.name_input_active:
                sfx_klik()

            if self.frame_rect.collidepoint(pos):
                sfx_pilih()
                self.selected_avatar_idx = (self.selected_avatar_idx + 1) % len(self.avatars)
                self.akun["avatar_id"] = self.avatars[self.selected_avatar_idx]["id"]
                self.pesan = ""

            for idx, rect in enumerate(self.hero_rects):
                if rect.collidepoint(pos):
                    sfx_pilih()
                    self.selected_hero_idx = idx
                    self.akun["hero_id"] = self.heroes[idx]["id"]
                    self.akun["hero_label"] = self.heroes[idx]["label"]
                    self.tag_manual_override = False
                    self._sinkronkan_tag_ke_hero_terpilih(paksa=True)
                    self.pesan = ""

            if self.start_rect.collidepoint(pos):
                sfx_klik()
                return self._mulai_game()
            if self.exit_rect.collidepoint(pos):
                sfx_klik()
                return self._kembali_ke_login()

        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                sfx_klik()
                return self._mulai_game()
            if self.name_input_active:
                if event.key == pygame.K_BACKSPACE:
                    self.player_name = self.player_name[:-1]
                elif event.unicode and event.unicode.isprintable() and len(self.player_name) < 16:
                    self.player_name += event.unicode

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
        """Menggambar seluruh elemen main menu ke layar."""
        surface.blit(self.bg_img, (0, 0))
        self._sinkronkan_tag_ke_hero_terpilih()

        mouse_pos = pygame.mouse.get_pos()
        avatar_aktif = self.avatars[self.selected_avatar_idx]
        hero_aktif = self.heroes[self.selected_hero_idx]
        prog = self.akun.get("progress") or {}
        lv = prog.get("level", 1)
        score = prog.get("score", 0)

        # 1. Plakat nama & statistik
        if self.plakat_img is not None:
            surface.blit(self.plakat_img, self.plakat_rect)
        else:
            pygame.draw.rect(surface, (28, 34, 42), self.plakat_rect, border_radius=8)
            pygame.draw.rect(surface, (212, 168, 76), self.plakat_rect, width=2, border_radius=8)

        nama_tampil = self.player_name.strip() if self.player_name.strip() else "larey"
        self._draw_text_in_rect(surface, nama_tampil, self.font_player, (255, 238, 184), self.player_text_rect, "left")
        self._draw_text_in_rect(
            surface,
            f"LV. {lv}      |      SCORE: {score}",
            self.font_stat,
            (226, 214, 182),
            self.stat_text_rect,
            "left",
        )

        # 2. Avatar & bingkai profil
        av_w = max(24, self.frame_rect.w - 34)
        av_h = max(24, self.frame_rect.h - 34)
        av_scaled = pygame.transform.smoothscale(avatar_aktif["img"], (av_w, av_h))
        surface.blit(
            av_scaled,
            (
                self.frame_rect.centerx - av_scaled.get_width() // 2,
                self.frame_rect.centery - av_scaled.get_height() // 2,
            ),
        )
        if self.frame_profil_img is not None:
            surface.blit(self.frame_profil_img, self.frame_rect)
        else:
            pygame.draw.circle(surface, (228, 184, 82), self.frame_rect.center, min(self.frame_rect.w, self.frame_rect.h) // 2 - 4, width=3)

        # 3. Tag hero terpilih & deretan karakter hero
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
                    ring_img = pygame.transform.smoothscale(self.magic_ring_raw, ring_rect.size)
                    surface.blit(ring_img, ring_rect)
                else:
                    pygame.draw.ellipse(surface, (255, 212, 92), ring_rect, width=3)

            draw_spr = spr
            if is_hov and not is_sel:
                draw_spr = pygame.transform.smoothscale(
                    spr, (int(spr.get_width() * 1.04), int(spr.get_height() * 1.04))
                )

            surface.blit(draw_spr, (r.centerx - draw_spr.get_width() // 2, r.bottom - draw_spr.get_height() - 6))

        # 4. Label & kotak input ganti nama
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

        # 5. Tombol START & EXIT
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

        # 6. Pesan peringatan (jika ada)
        if self.pesan:
            self._draw_text_in_rect(surface, self.pesan, self.font_msg, self.pesan_warna, self.msg_text_rect, "center")

        if self.edit_layout:
            self._draw_edit_overlay(surface)


# ==============================================================================
# [4] FUNGSI PEMANGGIL LAYAR & PENGETESAN ALUR
# ==============================================================================
def jalankan_main_menu(screen, clock, width=1024, height=640, assets_dir=None, akun=None, edit_layout=False):
    """Menjalankan loop layar Main Menu sampai pemain klik START atau EXIT (ke halaman login)."""
    menu_ui = MainMenuScreen(
        width=width,
        height=height,
        assets_dir=assets_dir,
        akun=akun,
        edit_layout=edit_layout,
    )
    while True:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return menu_ui._kembali_ke_login()
            hasil = menu_ui.handle_event(event)
            if hasil is not None:
                return hasil

        menu_ui.draw(screen)
        pygame.display.flip()


if __name__ == "__main__":
    pygame.init()
    cand = [
        os.path.join(PARENT_DIR, "assets"),
        os.path.join(CURRENT_DIR, "assets"),
    ]
    a_dir = next((p for p in cand if os.path.exists(p)), None)
    scr = pygame.display.set_mode((1024, 640))
    pygame.display.set_caption("Dungeon of Number")
    clk = pygame.time.Clock()

    from intro import jalankan_intro
    from level_select import jalankan_level_select
    from gameplay import jalankan_battle

    halaman = "login"
    akun_aktif = None

    while True:
        if halaman == "login":
            akun_aktif = jalankan_intro(scr, clk, 1024, 640, a_dir, edit_layout=False)
            halaman = "main_menu"
        elif halaman == "main_menu":
            hasil_menu = jalankan_main_menu(scr, clk, 1024, 640, a_dir, akun_aktif, edit_layout=False)
            aksi = (hasil_menu or {}).get("action")
            if aksi in ("login", "logout"):
                akun_aktif = None
                halaman = "login"
            elif aksi == "start":
                akun_aktif = (hasil_menu or {}).get("akun") or akun_aktif
                halaman = "level_select"
            else:
                halaman = "login"
        elif halaman == "level_select":
            hasil_lv = jalankan_level_select(scr, clk, 1024, 640, a_dir, akun_aktif, max_unlocked_level=5, edit_layout=False)
            aksi_lv = (hasil_lv or {}).get("action")
            if aksi_lv in ("exit", "back_to_menu", "main_menu"):
                akun_aktif = (hasil_lv or {}).get("akun") or akun_aktif
                halaman = "main_menu"
            elif aksi_lv == "play_level":
                akun_aktif = (hasil_lv or {}).get("akun") or akun_aktif
                jalankan_battle(scr, clk, akun=akun_aktif, start_level=hasil_lv.get("level", 1), assets_dir=a_dir)
                halaman = "level_select"
            else:
                halaman = "main_menu"

    pygame.quit()
