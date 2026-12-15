# ==============================================================================
# [1] IMPORT MODUL & PENYIAPAN PATH FOLDER
# ==============================================================================
import json
import os
import sys
import pygame

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)

for p in (CURRENT_DIR, PARENT_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

from database import get_progress, init_db, login_user, register_user

LAYOUT_FILE = os.path.join(CURRENT_DIR, "layout_intro.json")
HANDLE_SIZE = 12


def sfx_klik():
    main_mod = sys.modules.get("__main__")
    fn = getattr(main_mod, "putar_sfx_klik", None)
    if callable(fn):
        fn()


# ==============================================================================
# [2] CLASS LAYAR LOGIN / BUAT AKUN (INTRO) + GESER & RESIZE KOTAK/TEKS
# ==============================================================================
class IntroLoginScreen:
    def __init__(self, width=1024, height=640, assets_dir=None, edit_layout=True):
        self.width = width
        self.height = height
        self.assets_dir = assets_dir
        self.edit_layout = edit_layout

        init_db()

        self.font_title = pygame.font.SysFont("georgia", 38, bold=True)
        self.font_sub = pygame.font.SysFont("consolas", 16, bold=True)
        self.font_md = pygame.font.SysFont("consolas", 18, bold=True)
        self.font_sm = pygame.font.SysFont("consolas", 14, bold=True)
        self.font_dbg = pygame.font.SysFont("consolas", 12, bold=True)

        self.bg_img = self._load_img(
            (
                "Background/background1.png",
                "Background/background1.jpg",
                "Background/background1.jpeg",
                "Background/intro_bg.png",
                "Background/area_1.jpeg",
            ),
            (self.width, self.height),
            (22, 28, 34),
            convert_alpha=False,
        )

        # --- [2A] Kotak utama & kontrol ---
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

        # --- [2B] Posisi & ukuran tiap teks (bisa digeser & dibesar-kecilkan) ---
        self.title_text_rect = pygame.Rect(
            self.emblem_rect.centerx - 210,
            self.emblem_rect.bottom - 44,
            420,
            44,
        )
        self.header_text_rect = pygame.Rect(
            self.card_rect.centerx - 110,
            self.card_rect.y + 52,
            220,
            32,
        )
        self.lbl_user_rect = pygame.Rect(
            self.user_rect.x + 2,
            self.user_rect.y - 28,
            140,
            24,
        )
        self.txt_user_rect = pygame.Rect(
            self.user_rect.x + 12,
            self.user_rect.y + 5,
            self.user_rect.w - 24,
            self.user_rect.h - 10,
        )
        self.lbl_pass_rect = pygame.Rect(
            self.pass_rect.x + 2,
            self.pass_rect.y - 28,
            140,
            24,
        )
        self.txt_pass_rect = pygame.Rect(
            self.pass_rect.x + 12,
            self.pass_rect.y + 5,
            self.pass_rect.w - 24,
            self.pass_rect.h - 10,
        )
        self.btn_text_rect = pygame.Rect(
            self.submit_rect.x + 10,
            self.submit_rect.y + 8,
            self.submit_rect.w - 20,
            self.submit_rect.h - 16,
        )
        self.toggle_text_rect = pygame.Rect(
            self.toggle_rect.x + 10,
            self.toggle_rect.y + 3,
            self.toggle_rect.w - 20,
            self.toggle_rect.h - 6,
        )
        self.msg_text_rect = pygame.Rect(
            self.card_rect.centerx - 180,
            self.card_rect.y + 350,
            360,
            24,
        )

        self._muat_layout_tersimpan()
        self._muat_gambar_ui()

        # State form
        self.mode = "login"
        self.active_field = "username"
        self.username = ""
        self.password = ""
        self.pesan = ""
        self.pesan_warna = (165, 35, 30)

        # State geser & resize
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
        return pygame.Rect(
            rect.right - HANDLE_SIZE,
            rect.bottom - HANDLE_SIZE,
            HANDLE_SIZE,
            HANDLE_SIZE,
        )

    def _muat_layout_tersimpan(self):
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
        rects = self._daftar_rects()
        data = {nama: [r.x, r.y, r.w, r.h] for nama, r in rects.items()}
        try:
            with open(LAYOUT_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

        print("\n=== POSISI & UKURAN KOTAK + TEKS (Tersimpan ke layout_intro.json) ===")
        for nama, r in rects.items():
            print(f"{nama:10s}: x={r.x}, y={r.y}, w={r.w}, h={r.h}")
        print("======================================================================\n")

    def _muat_gambar_ui(self):
        self.emblem_img = self._load_img(
            ("UI/judul_emblem.png", "Antarmuka/judul_emblem.png"),
            self.emblem_rect.size,
            None,
            convert_alpha=True,
        )
        self.card_img = self._load_img(
            ("UI/kartu_login.png", "Antarmuka/kartu_login.png"),
            self.card_rect.size,
            None,
            convert_alpha=True,
        )
        self.btn_img = self._load_img(
            ("UI/tombol_login.png", "Antarmuka/tombol_login.png"),
            self.submit_rect.size,
            None,
            convert_alpha=True,
        )

    def _load_img(self, rel_paths, size, fallback_color, convert_alpha=True):
        if size[0] <= 0 or size[1] <= 0:
            return None
        if self.assets_dir:
            for rel in rel_paths:
                full = os.path.join(self.assets_dir, rel)
                if os.path.exists(full):
                    raw = pygame.image.load(full)
                    img = raw.convert_alpha() if convert_alpha else raw.convert()
                    if convert_alpha:
                        img = self._bersihkan_latar_putih(img)
                    return pygame.transform.smoothscale(img, size)

        if fallback_color is None:
            return None
        surf = pygame.Surface(size, pygame.SRCALPHA if convert_alpha else 0)
        surf.fill(fallback_color)
        return surf

    def _bersihkan_latar_putih(self, raw):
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
                    if abs(c.r - bg_r) < 18 and abs(c.g - bg_g) < 18 and abs(c.b - bg_b) < 18:
                        px[x, y] = (0, 0, 0, 0)
            del px
            return cleaned
        return raw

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
                "TITLE_TXT",
                "HEADER_TXT",
                "LBL_USER",
                "TXT_USER",
                "LBL_PASS",
                "TXT_PASS",
                "BTN_TXT",
                "TOGGLE_TXT",
                "MSG_TXT",
                "TOGGLE",
                "BTN",
                "USER",
                "PASS",
                "CARD",
                "EMBLEM",
            )

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = event.pos

                # Cek gagang resize elemen terpilih dulu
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
                    self._muat_gambar_ui()
                    self._simpan_layout()
                    return None

            elif event.type == pygame.MOUSEWHEEL and self.selected_name in rects:
                r = rects[self.selected_name]
                mods = pygame.key.get_mods()
                delta = event.y * 12
                if mods & pygame.KMOD_SHIFT:
                    self._ubah_ukuran_rect(r, 0, delta)
                else:
                    self._ubah_ukuran_rect(r, delta, 0)
                self._muat_gambar_ui()
                self._simpan_layout()
                return None

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_s:
                    self._muat_gambar_ui()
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
                    elif event.key in (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS):
                        self._ubah_ukuran_rect(r, step * 2, step)
                        changed = True
                    elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                        self._ubah_ukuran_rect(r, -step * 2, -step)
                        changed = True
                    elif event.key == pygame.K_RIGHTBRACKET:
                        self._ubah_ukuran_rect(r, step * 2, 0)
                        changed = True
                    elif event.key == pygame.K_LEFTBRACKET:
                        self._ubah_ukuran_rect(r, -step * 2, 0)
                        changed = True

                    if changed:
                        self._muat_gambar_ui()
                        self._simpan_layout()
                        return None

        # --- Event normal (login / register) ---
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if self.user_rect.collidepoint(pos):
                sfx_klik()
                self.active_field = "username"
            elif self.pass_rect.collidepoint(pos):
                sfx_klik()
                self.active_field = "password"
            elif self.submit_rect.collidepoint(pos):
                sfx_klik()
                return self._submit()
            elif self.toggle_rect.collidepoint(pos):
                sfx_klik()
                if self.mode == "login":
                    self.mode = "register"
                    self._set_pesan("User min. 3 huruf & pass min. 6 huruf.", (58, 38, 18))
                else:
                    self.mode = "login"
                    self._set_pesan("Masuk dengan akun yang sudah ada.", (58, 38, 18))

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_TAB:
                sfx_klik()
                self.active_field = "password" if self.active_field == "username" else "username"
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                sfx_klik()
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

    def _fit_text_to_rect(self, text, font, color, rect):
        """Render teks lalu kecilkan otomatis jika lebih lebar/tinggi dari rect."""
        surf = font.render(text, True, color)
        if surf.get_width() <= 0 or surf.get_height() <= 0:
            return surf
        scale_w = rect.w / surf.get_width() if rect.w > 0 else 1.0
        scale_h = rect.h / surf.get_height() if rect.h > 0 else 1.0
        scale = min(1.0, scale_w, scale_h)
        if scale < 1.0:
            new_w = max(1, int(surf.get_width() * scale))
            new_h = max(1, int(surf.get_height() * scale))
            surf = pygame.transform.smoothscale(surf, (new_w, new_h))
        return surf

    def _draw_text_in_rect(self, surface, text, font, color, rect, align="center"):
        surf_text = self._fit_text_to_rect(text, font, color, rect)
        if align == "left":
            x = rect.x
        else:
            x = rect.centerx - surf_text.get_width() // 2
        y = rect.centery - surf_text.get_height() // 2
        surface.blit(surf_text, (x, y))
        return x, y, surf_text.get_width(), surf_text.get_height()

    def _draw_edit_overlay(self, surface):
        rects = self._daftar_rects()
        colors = {
            "EMBLEM": (80, 220, 255),
            "CARD": (255, 200, 60),
            "USER": (90, 255, 130),
            "PASS": (90, 255, 130),
            "BTN": (255, 110, 110),
            "TOGGLE": (220, 130, 255),
            "TITLE_TXT": (255, 230, 110),
            "HEADER_TXT": (255, 175, 70),
            "LBL_USER": (130, 240, 255),
            "TXT_USER": (160, 255, 180),
            "LBL_PASS": (130, 240, 255),
            "TXT_PASS": (160, 255, 180),
            "BTN_TXT": (255, 160, 120),
            "TOGGLE_TXT": (245, 160, 255),
            "MSG_TXT": (255, 130, 130),
        }

        for nama, r in rects.items():
            is_sel = (nama == self.selected_name) or (nama == self.dragging_name) or (nama == self.resizing_name)
            pygame.draw.rect(surface, colors.get(nama, (255, 255, 255)), r, width=3 if is_sel else 1)

            if is_sel:
                handle = self._resize_handle_rect(r)
                pygame.draw.rect(surface, (255, 230, 70), handle)
                pygame.draw.rect(surface, (20, 20, 20), handle, width=1)

            if is_sel or nama in ("EMBLEM", "CARD", "USER", "PASS", "BTN", "TOGGLE"):
                tag = f"{nama} ({r.x},{r.y}) {r.w}x{r.h}"
                t_surf = self.font_dbg.render(tag, True, (255, 255, 255))
                bg = pygame.Surface((t_surf.get_width() + 6, t_surf.get_height() + 2))
                bg.fill((15, 18, 24))
                surface.blit(bg, (r.x, max(2, r.y - bg.get_height())))
                surface.blit(t_surf, (r.x + 3, max(3, r.y - bg.get_height() + 1)))

        hint = (
            f"TERPILIH: [{self.selected_name}] | Drag: geser | Pojok kuning / +/- / Scroll: besar-kecil | "
            f"Panah: geser halus | S: simpan | F1: tutup"
        )
        h_surf = self.font_dbg.render(hint, True, (255, 245, 140))
        bar = pygame.Surface((h_surf.get_width() + 12, h_surf.get_height() + 6))
        bar.fill((12, 14, 20))
        pygame.draw.rect(bar, (255, 210, 80), bar.get_rect(), width=1)
        surface.blit(bar, (12, self.height - bar.get_height() - 10))
        surface.blit(h_surf, (18, self.height - bar.get_height() - 7))

    def draw(self, surface):
        surface.blit(self.bg_img, (0, 0))

        dark_layer = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        dark_layer.fill((10, 12, 16, 85))
        surface.blit(dark_layer, (0, 0))

        # 1. Emblem & Judul
        if self.emblem_img is not None:
            surface.blit(self.emblem_img, self.emblem_rect)
        else:
            pygame.draw.rect(surface, (42, 32, 22), self.emblem_rect, border_radius=10)
            pygame.draw.rect(surface, (220, 180, 90), self.emblem_rect, width=3, border_radius=10)

        title_str = "Dungeon of Numbers"
        self._draw_text_in_rect(surface, title_str, self.font_title, (35, 27, 19), self.title_text_rect.move(2, 2), "center")
        self._draw_text_in_rect(surface, title_str, self.font_title, (255, 226, 125), self.title_text_rect, "center")

        # 2. Kartu Login / Buat Akun & Header
        if self.card_img is not None:
            surface.blit(self.card_img, self.card_rect)
        else:
            pygame.draw.rect(surface, (236, 218, 178), self.card_rect, border_radius=12)
            pygame.draw.rect(surface, (92, 62, 32), self.card_rect, width=4, border_radius=12)

        header_str = "LOGIN AKUN" if self.mode == "login" else "BUAT AKUN"
        self._draw_text_in_rect(surface, header_str, self.font_md, (56, 36, 18), self.header_text_rect, "center")

        # 3. Label & Isi Field Username
        self._draw_text_in_rect(surface, "USERNAME", self.font_sm, (66, 44, 22), self.lbl_user_rect, "left")

        u_border = (178, 108, 24) if self.active_field == "username" else (112, 84, 52)
        pygame.draw.rect(surface, (250, 242, 224), self.user_rect, border_radius=6)
        pygame.draw.rect(surface, u_border, self.user_rect, width=2, border_radius=6)

        u_text = self.username if self.username else "masukkan username"
        u_color = (35, 25, 16) if self.username else (142, 126, 104)
        self._draw_text_in_rect(surface, u_text, self.font_md, u_color, self.txt_user_rect, "left")

        # 4. Label & Isi Field Password
        self._draw_text_in_rect(surface, "PASSWORD", self.font_sm, (66, 44, 22), self.lbl_pass_rect, "left")

        p_border = (178, 108, 24) if self.active_field == "password" else (112, 84, 52)
        pygame.draw.rect(surface, (250, 242, 224), self.pass_rect, border_radius=6)
        pygame.draw.rect(surface, p_border, self.pass_rect, width=2, border_radius=6)

        p_text = ("*" * len(self.password)) if self.password else "masukkan password"
        p_color = (35, 25, 16) if self.password else (142, 126, 104)
        self._draw_text_in_rect(surface, p_text, self.font_md, p_color, self.txt_pass_rect, "left")

        # 5. Tombol Submit & Teks Tombol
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

        # 6. Link Toggle & Teks Toggle
        is_toggle_hover = self.toggle_rect.collidepoint(mouse_pos)
        toggle_label = (
            "Belum punya akun? Buat dulu" if self.mode == "login" else "Sudah punya akun? Login"
        )
        toggle_color = (165, 36, 24) if is_toggle_hover else (64, 42, 22)
        tx, ty, tw, th = self._draw_text_in_rect(surface, toggle_label, self.font_sm, toggle_color, self.toggle_text_rect, "center")
        if is_toggle_hover:
            pygame.draw.line(surface, toggle_color, (tx, ty + th + 1), (tx + tw, ty + th + 1), 2)

        # 7. Pesan status
        if self.pesan:
            self._draw_text_in_rect(surface, self.pesan, self.font_sm, self.pesan_warna, self.msg_text_rect, "center")

        if self.edit_layout:
            self._draw_edit_overlay(surface)


# ==============================================================================
# [3] FUNGSI PEMANGGIL LAYAR & PENGETESAN MANDIRI
# ==============================================================================
def jalankan_intro(screen, clock, width=1024, height=640, assets_dir=None, edit_layout=False):
    intro_ui = IntroLoginScreen(
        width=width,
        height=height,
        assets_dir=assets_dir,
        edit_layout=edit_layout,
    )
    while True:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            hasil = intro_ui.handle_event(event)
            if hasil is not None:
                return hasil

        intro_ui.draw(screen)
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
    akun = jalankan_intro(scr, pygame.time.Clock(), 1024, 640, a_dir, edit_layout=True)
    print("Login sukses:", akun)
