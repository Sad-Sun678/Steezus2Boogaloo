from lights import SmartDevice
import pygame
import time
import os


# ── retro 80s palette ──────────────────────────────────────────────
NEON_PINK    = (255, 16, 120)
NEON_CYAN    = (0, 255, 255)
NEON_PURPLE  = (180, 0, 255)
NEON_BLUE    = (0, 100, 255)
DARK_BG      = (10, 5, 20)
PANEL_BG     = (15, 8, 35)
SIDEBAR_BG   = (12, 6, 28)
ROW_DEFAULT  = (25, 12, 50)
ROW_HOVER    = (40, 18, 75)
ROW_SELECTED = (60, 20, 100)
GRID_LINE    = (40, 20, 80)
TEXT_DIM     = (140, 100, 180)
TEXT_BRIGHT  = (255, 255, 255)
BUTTON_BG    = (30, 14, 60)
BUTTON_HOVER = (50, 24, 90)
BUTTON_BORDER = NEON_CYAN
STATUS_OK    = (0, 255, 100)
STATUS_ERR   = (255, 60, 60)
SCANLINE_CLR = (0, 0, 0, 18)

# preset colors for the color buttons
COLOR_PRESETS = [
    ("Red",     (255, 0, 0)),
    ("Green",   (0, 255, 0)),
    ("Blue",    (0, 0, 255)),
    ("Cyan",    (0, 255, 255)),
    ("Magenta", (255, 0, 255)),
    ("Yellow",  (255, 255, 0)),
    ("Orange",  (255, 140, 0)),
    ("Pink",    (255, 80, 180)),
    ("Purple",  (128, 0, 255)),
    ("White",   (255, 255, 255)),
    ("Warm",    (255, 180, 100)),
    ("Ice",     (180, 220, 255)),
]

BRIGHTNESS_PRESETS = [10, 25, 50, 75, 100]

TEMP_PRESETS = [
    ("Candle",  2000),
    ("Warm",    3000),
    ("Neutral", 4000),
    ("Cool",    5000),
    ("Day",     6500),
]


# ── API key file path ──────────────────────────────────────────────
_KEY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".api_key")


def load_saved_key():
    """Return saved API key string or None."""
    if os.path.exists(_KEY_FILE):
        with open(_KEY_FILE, "r") as f:
            key = f.read().strip()
            if key:
                return key
    return None


def save_key(key):
    with open(_KEY_FILE, "w") as f:
        f.write(key.strip())


class ApiKeyScreen:
    """Full-screen retro prompt that collects the Govee API key.
    Returns the key string when the user presses ENTER, or None on quit."""

    def __init__(self, screen_size):
        pygame.init()
        self.screen_size = screen_size
        self.screen = pygame.display.set_mode(screen_size)
        pygame.display.set_caption("STEEZUS // CONNECT")
        self.clock = pygame.time.Clock()

        self.font_title = pygame.font.Font("assets/fonts/vhs-vcr-osd.ttf", 48)
        self.font_sub   = pygame.font.Font("assets/fonts/vhs-vcr-osd.ttf", 22)
        self.font_input = pygame.font.Font("assets/fonts/vhs-vcr-osd.ttf", 26)
        self.font_hint  = pygame.font.Font("assets/fonts/vhs-vcr-osd.ttf", 16)

        self.input_text = ""
        self.cursor_visible = True
        self.cursor_timer = 0
        self.error_message = ""
        self.error_time = 0

        self._build_scanlines()

    def _build_scanlines(self):
        w, h = self.screen_size
        self.scanline_surf = pygame.Surface((w, h), pygame.SRCALPHA)
        for y in range(0, h, 3):
            pygame.draw.line(self.scanline_surf, SCANLINE_CLR, (0, y), (w, y))

    def set_error(self, msg):
        self.error_message = msg
        self.error_time = time.time()

    def run(self):
        """Blocking loop. Returns api_key string or None."""
        # pre-fill if we have a saved key
        saved = load_saved_key()
        if saved:
            self.input_text = saved

        while True:
            dt = self.clock.tick(60)
            self.cursor_timer += dt
            if self.cursor_timer >= 500:
                self.cursor_visible = not self.cursor_visible
                self.cursor_timer = 0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return None

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        key = self.input_text.strip()
                        if len(key) < 10:
                            self.set_error("KEY TOO SHORT")
                        else:
                            save_key(key)
                            return key
                    elif event.key == pygame.K_BACKSPACE:
                        self.input_text = self.input_text[:-1]
                    elif event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        return None
                    elif event.key == pygame.K_v and (event.mod & pygame.KMOD_CTRL):
                        # paste from clipboard
                        try:
                            clip = pygame.scrap.get(pygame.SCRAP_TEXT)
                            if clip:
                                self.input_text += clip.decode("utf-8").rstrip("\x00")
                        except Exception:
                            pass
                    else:
                        if event.unicode and event.unicode.isprintable():
                            self.input_text += event.unicode

            self._draw()

    def _draw(self):
        sw, sh = self.screen_size
        self.screen.fill(DARK_BG)

        cx = sw // 2
        # ── title ──────────────────────────────────────────────────
        title = self.font_title.render("STEEZUS", True, NEON_PINK)
        tr = title.get_rect(center=(cx, sh // 2 - 160))
        self.screen.blit(title, tr)

        sub = self.font_sub.render("SMART HOME CONTROL SYSTEM", True, NEON_CYAN)
        sr = sub.get_rect(center=(cx, sh // 2 - 110))
        self.screen.blit(sub, sr)

        # decorative line
        line_y = sh // 2 - 88
        pygame.draw.line(self.screen, NEON_PURPLE,
                         (cx - 260, line_y), (cx + 260, line_y), 2)

        # ── prompt label ───────────────────────────────────────────
        prompt = self.font_sub.render("ENTER GOVEE API KEY", True, TEXT_BRIGHT)
        pr = prompt.get_rect(center=(cx, sh // 2 - 50))
        self.screen.blit(prompt, pr)

        # ── input box ──────────────────────────────────────────────
        box_w, box_h = 620, 50
        box_x = cx - box_w // 2
        box_y = sh // 2 - 20

        box_rect = pygame.Rect(box_x, box_y, box_w, box_h)
        pygame.draw.rect(self.screen, (20, 10, 40), box_rect, border_radius=4)
        pygame.draw.rect(self.screen, NEON_CYAN, box_rect, 2, border_radius=4)

        # text with cursor
        display_text = self.input_text
        if self.cursor_visible:
            display_text += "_"
        txt_surf = self.font_input.render(display_text, True, NEON_CYAN)
        # clip to box
        txt_rect = txt_surf.get_rect(midleft=(box_x + 12, box_y + 15 + box_h // 2))
        clip = pygame.Rect(box_x + 8, box_y + 4, box_w - 16, box_h - 8)
        self.screen.set_clip(clip)
        self.screen.blit(txt_surf, txt_rect)
        self.screen.set_clip(None)

        # ── hints ──────────────────────────────────────────────────
        hint = self.font_hint.render("[ENTER] CONNECT    [ESC] QUIT    [CTRL+V] PASTE", True, TEXT_DIM)
        hr = hint.get_rect(center=(cx, box_y + box_h + 30))
        self.screen.blit(hint, hr)

        # ── saved key note ─────────────────────────────────────────
        if load_saved_key():
            saved_note = self.font_hint.render("KEY LOADED FROM PREVIOUS SESSION", True, STATUS_OK)
            snr = saved_note.get_rect(center=(cx, box_y + box_h + 56))
            self.screen.blit(saved_note, snr)

        # ── error message ──────────────────────────────────────────
        if self.error_message and (time.time() - self.error_time) < 3:
            err = self.font_sub.render(self.error_message, True, STATUS_ERR)
            er = err.get_rect(center=(cx, box_y + box_h + 86))
            self.screen.blit(err, er)

        # ── how to get a key ───────────────────────────────────────
        info_y = sh // 2 + 140
        info1 = self.font_hint.render("GET YOUR KEY AT: developer.govee.com", True, TEXT_DIM)
        ir1 = info1.get_rect(center=(cx, info_y))
        self.screen.blit(info1, ir1)

        # scanlines
        self.screen.blit(self.scanline_surf, (0, 0))
        pygame.display.flip()


class Game:
    def __init__(self, smart_home_objects: list[SmartDevice], screen_size: tuple[int, int]):
        pygame.init()
        self.smart_home_objects = smart_home_objects
        self.screen_size = screen_size
        self.gui = GUI(self.smart_home_objects, screen_size)
        self.display = self.gui.create_display_surface(screen_size)
        pygame.display.set_caption("STEEZUS // SMART HOME")
        self.clock = pygame.time.Clock()
        self.running = True

    def run_loop(self):
        while self.running:
            mouse_pos = pygame.mouse.get_pos()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.gui.handle_click(mouse_pos)

            self.display.fill(DARK_BG)
            self.gui.render(self.display, mouse_pos)
            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()


class ShapeFactory:
    """Constructs shapes for widgets returns pygame shape primatives"""
    def rect(self, x_y, w_h) -> pygame.Rect:
        x, y = x_y
        w, h = w_h
        return pygame.Rect(x, y, w, h)

    def surface(self, size, color=None, alpha=False) -> pygame.Surface:
        flags = pygame.SRCALPHA if alpha else 0
        surf = pygame.Surface(size, flags)
        if color:
            surf.fill(color)
        return surf


class Widgets:
    """takes primitive shapes from the shape factory and turns them into widgets"""

    def __init__(self, smart_home_objects, display_size):
        self.smart_home_objects = smart_home_objects
        self.device_display_layout = {}
        self.command_panel_layout = {}
        self.display_size = display_size
        self.shapes = ShapeFactory()

        self.font_lg = pygame.font.Font("assets/fonts/vhs-vcr-osd.ttf", 32)
        self.font_md = pygame.font.Font("assets/fonts/vhs-vcr-osd.ttf", 24)
        self.font_sm = pygame.font.Font("assets/fonts/vhs-vcr-osd.ttf", 18)
        self.font_xs = pygame.font.Font("assets/fonts/vhs-vcr-osd.ttf", 14)

        self.selected_device = None
        self.status_message = ""
        self.status_time = 0
        self.status_color = STATUS_OK

        self._build_scanline_overlay()
        self.create_device_display_panel()
        self.create_command_panel()

    # ── scanlines ───────────────────────────────────────────────────
    def _build_scanline_overlay(self):
        w, h = self.display_size
        self.scanline_surf = pygame.Surface((w, h), pygame.SRCALPHA)
        for y in range(0, h, 3):
            pygame.draw.line(self.scanline_surf, SCANLINE_CLR, (0, y), (w, y))

    # ── sidebar (left 1/3) ──────────────────────────────────────────
    def create_device_display_panel(self):
        display_w, display_h = self.display_size
        panel_w = display_w // 3
        panel_h = display_h
        padding = int(panel_w * 0.04)

        panel_rect = self.shapes.rect((0, 0), (panel_w, panel_h))
        panel_surface = self.shapes.surface((panel_w, panel_h), SIDEBAR_BG)

        # title bar
        title_h = 60
        title_surface = self.font_lg.render(">> DEVICES", True, NEON_CYAN)
        title_rect = title_surface.get_rect(midleft=(padding, title_h // 2 + 25))

        inner_rect = pygame.Rect(padding, title_h + padding + 6,
                                 panel_w - padding * 2,
                                 panel_h - title_h - padding * 2 - 6)
        row_h = 52

        self.device_display_layout = {
            "panel": {
                "rect": panel_rect,
                "surface": panel_surface,
                "inner_rect": inner_rect,
                "title_surface": title_surface,
                "title_rect": title_rect,
            },
            "devices": []
        }

        for i, device in enumerate(self.smart_home_objects):
            x = inner_rect.x
            y = inner_rect.y + i * (row_h + 4)

            frame_rect = pygame.Rect(x, y, inner_rect.width, row_h)
            display_name = device.device_name.title()
            text_surface = self.font_md.render(display_name, True, TEXT_BRIGHT)
            text_rect = text_surface.get_rect(midleft=(x + 14, y + 10 + row_h // 2 + 2))

            self.device_display_layout["devices"].append({
                "device": device,
                "frame_rect": frame_rect,
                "text_surface": text_surface,
                "text_rect": text_rect,
            })

    # ── command panel (right 2/3) ───────────────────────────────────
    def create_command_panel(self):
        display_w, display_h = self.display_size
        panel_x = display_w // 3
        panel_w = display_w - panel_x
        panel_h = display_h
        pad = 20

        panel_rect = self.shapes.rect((panel_x, 0), (panel_w, panel_h))

        # title
        title_surface = self.font_lg.render(">> CONTROLS", True, NEON_PINK)
        title_rect = title_surface.get_rect(midleft=(panel_x + pad, 52))

        content_y = 100
        label_to_btn = 38   # gap from section label to its buttons
        section_gap = 42    # gap between sections

        # ── on / off row ───────────────────────────────────────────
        section_power_y = content_y
        power_label = self.font_md.render("POWER", True, NEON_CYAN)
        power_label_rect = power_label.get_rect(topleft=(panel_x + pad, section_power_y))

        btn_w, btn_h = 140, 44
        btn_y = section_power_y + label_to_btn
        on_rect  = pygame.Rect(panel_x + pad, btn_y, btn_w, btn_h)
        off_rect = pygame.Rect(panel_x + pad + btn_w + 12, btn_y, btn_w, btn_h)

        # ── brightness row ─────────────────────────────────────────
        section_brt_y = btn_y + btn_h + section_gap
        brt_label = self.font_md.render("BRIGHTNESS", True, NEON_CYAN)
        brt_label_rect = brt_label.get_rect(topleft=(panel_x + pad, section_brt_y))

        brt_btn_w = 80
        brt_btns = []
        for j, val in enumerate(BRIGHTNESS_PRESETS):
            r = pygame.Rect(panel_x + pad + j * (brt_btn_w + 10),
                            section_brt_y + label_to_btn, brt_btn_w, btn_h)
            brt_btns.append({"rect": r, "value": val,
                             "label": self.font_sm.render(f"{val}%", True, TEXT_BRIGHT)})

        # ── color grid ─────────────────────────────────────────────
        section_clr_y = section_brt_y + label_to_btn + btn_h + section_gap
        clr_label = self.font_md.render("COLOR", True, NEON_CYAN)
        clr_label_rect = clr_label.get_rect(topleft=(panel_x + pad, section_clr_y))

        clr_btn_size = 72
        clr_btns = []
        cols = 6
        for j, (name, rgb) in enumerate(COLOR_PRESETS):
            col = j % cols
            row = j // cols
            r = pygame.Rect(panel_x + pad + col * (clr_btn_size + 12),
                            section_clr_y + label_to_btn + row * (clr_btn_size + 12),
                            clr_btn_size, clr_btn_size)
            label = self.font_xs.render(name, True, TEXT_BRIGHT)
            clr_btns.append({"rect": r, "rgb": rgb, "name": name, "label": label})

        # ── color temp row ─────────────────────────────────────────
        color_grid_rows = (len(COLOR_PRESETS) + cols - 1) // cols
        section_tmp_y = section_clr_y + label_to_btn + color_grid_rows * (clr_btn_size + 12) + section_gap
        tmp_label = self.font_md.render("TEMPERATURE", True, NEON_CYAN)
        tmp_label_rect = tmp_label.get_rect(topleft=(panel_x + pad, section_tmp_y))

        tmp_btn_w = 110
        tmp_btns = []
        for j, (name, kelvin) in enumerate(TEMP_PRESETS):
            r = pygame.Rect(panel_x + pad + j * (tmp_btn_w + 10),
                            section_tmp_y + label_to_btn, tmp_btn_w, btn_h)
            label = self.font_sm.render(f"{name}", True, TEXT_BRIGHT)
            sub = self.font_xs.render(f"{kelvin}K", True, TEXT_DIM)
            tmp_btns.append({"rect": r, "kelvin": kelvin, "name": name,
                             "label": label, "sub": sub})

        self.command_panel_layout = {
            "panel_rect": panel_rect,
            "title_surface": title_surface,
            "title_rect": title_rect,
            "power": {
                "label": power_label,
                "label_rect": power_label_rect,
                "on_rect": on_rect,
                "off_rect": off_rect,
            },
            "brightness": {
                "label": brt_label,
                "label_rect": brt_label_rect,
                "buttons": brt_btns,
            },
            "color": {
                "label": clr_label,
                "label_rect": clr_label_rect,
                "buttons": clr_btns,
            },
            "temperature": {
                "label": tmp_label,
                "label_rect": tmp_label_rect,
                "buttons": tmp_btns,
            },
        }

    # ── click handling ──────────────────────────────────────────────
    def handle_click(self, pos):
        # check device sidebar
        for item in self.device_display_layout["devices"]:
            if item["frame_rect"].collidepoint(pos):
                self.selected_device = item["device"]
                self._set_status(f"Selected: {item['device'].device_name}", STATUS_OK)
                return

        if self.selected_device is None:
            return

        cmd = self.command_panel_layout

        # power
        if cmd["power"]["on_rect"].collidepoint(pos):
            self._send_command(lambda: self.selected_device.turn_on(), "ON")
            return
        if cmd["power"]["off_rect"].collidepoint(pos):
            self._send_command(lambda: self.selected_device.turn_off(), "OFF")
            return

        # brightness
        for btn in cmd["brightness"]["buttons"]:
            if btn["rect"].collidepoint(pos):
                val = btn["value"]
                self._send_command(lambda v=val: self.selected_device.set_brightness(v),
                                   f"BRT {val}%")
                return

        # color
        for btn in cmd["color"]["buttons"]:
            if btn["rect"].collidepoint(pos):
                r, g, b = btn["rgb"]
                name = btn["name"]
                self._send_command(lambda r=r, g=g, b=b: self.selected_device.set_color(r, g, b),
                                   f"CLR {name}")
                return

        # temperature
        for btn in cmd["temperature"]["buttons"]:
            if btn["rect"].collidepoint(pos):
                k = btn["kelvin"]
                name = btn["name"]
                self._send_command(lambda k=k: self.selected_device.set_color_temp(k),
                                   f"TMP {name}")
                return

    def _send_command(self, fn, label):
        try:
            result = fn()
            code = result.get("code", -1) if isinstance(result, dict) else -1
            if code == 200:
                self._set_status(f">> {label} -- OK", STATUS_OK)
            else:
                msg = result.get("message", "Unknown") if isinstance(result, dict) else str(result)
                self._set_status(f">> {label} -- {msg}", STATUS_ERR)
        except Exception as e:
            self._set_status(f">> ERR: {e}", STATUS_ERR)

    def _set_status(self, msg, color):
        self.status_message = msg
        self.status_color = color
        self.status_time = time.time()

    # ── drawing helpers ─────────────────────────────────────────────
    def _draw_retro_btn(self, screen, rect, label_surf, mouse_pos,
                        border_color=BUTTON_BORDER, fill=None, sub_surf=None):
        hovered = rect.collidepoint(mouse_pos)
        bg = BUTTON_HOVER if hovered else (fill or BUTTON_BG)
        pygame.draw.rect(screen, bg, rect, border_radius=3)
        pygame.draw.rect(screen, border_color, rect, 2, border_radius=3)
        # glow on hover
        if hovered:
            glow = pygame.Surface((rect.width + 6, rect.height + 6), pygame.SRCALPHA)
            glow.fill((*border_color[:3], 30))
            screen.blit(glow, (rect.x - 3, rect.y - 3))
        lbl_rect = label_surf.get_rect(center=rect.center if not sub_surf
                                        else (rect.centerx, rect.centery - 8))
        screen.blit(label_surf, lbl_rect)
        if sub_surf:
            sr = sub_surf.get_rect(center=(rect.centerx, rect.centery + 12))
            screen.blit(sub_surf, sr)

    def _draw_color_swatch(self, screen, rect, rgb, label_surf, mouse_pos):
        hovered = rect.collidepoint(mouse_pos)
        # swatch fill
        pygame.draw.rect(screen, rgb, rect, border_radius=4)
        # border
        border_c = TEXT_BRIGHT if hovered else (*rgb[:3],)
        pygame.draw.rect(screen, border_c, rect, 2, border_radius=4)
        if hovered:
            glow = pygame.Surface((rect.width + 8, rect.height + 8), pygame.SRCALPHA)
            glow.fill((*rgb[:3], 40))
            screen.blit(glow, (rect.x - 4, rect.y - 4))
        lr = label_surf.get_rect(center=(rect.centerx, rect.bottom - 12))
        screen.blit(label_surf, lr)

    # ── public getters ──────────────────────────────────────────────
    def get_layouts(self):
        return [self.device_display_layout, self.command_panel_layout]


class GUI:
    """GUI should take in a list of all smart home objects and pull data
    from its id fields for rendering"""
    def __init__(self, smart_home_objects, display_size):
        self.smart_home_objects = smart_home_objects
        self.widgets = Widgets(self.smart_home_objects, display_size)
        layouts = self.widgets.get_layouts()
        self.device_layout = layouts[0]
        self.command_layout = layouts[1]

    def create_display_surface(self, screen_size):
        width, height = screen_size
        screen = pygame.display.set_mode((width, height))
        return screen

    def handle_click(self, pos):
        self.widgets.handle_click(pos)

    def render(self, screen, mouse_pos):
        self._render_sidebar(screen, mouse_pos)
        self._render_command_panel(screen, mouse_pos)
        self._render_status_bar(screen)
        # scanlines on top of everything
        screen.blit(self.widgets.scanline_surf, (0, 0))

    # ── sidebar ─────────────────────────────────────────────────────
    def _render_sidebar(self, screen, mouse_pos):
        panel = self.device_layout["panel"]
        screen.blit(panel["surface"], panel["rect"])

        # vertical divider line
        div_x = panel["rect"].right - 1
        pygame.draw.line(screen, NEON_PURPLE, (div_x, 0),
                         (div_x, panel["rect"].height), 2)

        # title
        screen.blit(panel["title_surface"], panel["title_rect"])
        # title underline
        ty = panel["title_rect"].bottom + 4
        pygame.draw.line(screen, NEON_CYAN,
                         (panel["title_rect"].left, ty),
                         (panel["rect"].right - 20, ty), 1)

        for item in self.device_layout["devices"]:
            rect = item["frame_rect"]
            device = item["device"]
            is_selected = (device is self.widgets.selected_device)
            is_hovered = rect.collidepoint(mouse_pos)

            if is_selected:
                bg = ROW_SELECTED
            elif is_hovered:
                bg = ROW_HOVER
            else:
                bg = ROW_DEFAULT

            pygame.draw.rect(screen, bg, rect, border_radius=3)

            if is_selected:
                pygame.draw.rect(screen, NEON_PINK, rect, 2, border_radius=3)
                # left accent bar
                accent = pygame.Rect(rect.x, rect.y + 4, 3, rect.height - 8)
                pygame.draw.rect(screen, NEON_PINK, accent)
            else:
                pygame.draw.rect(screen, GRID_LINE, rect, 1, border_radius=3)

            screen.blit(item["text_surface"], item["text_rect"])

            # status dot
            dot_x = rect.right - 16
            dot_y = rect.centery
            dot_clr = STATUS_OK if device.is_on else TEXT_DIM
            pygame.draw.circle(screen, dot_clr, (dot_x, dot_y), 5)

    # ── command panel ───────────────────────────────────────────────
    def _render_command_panel(self, screen, mouse_pos):
        cmd = self.command_layout

        # background
        pygame.draw.rect(screen, PANEL_BG, cmd["panel_rect"])

        # title
        screen.blit(cmd["title_surface"], cmd["title_rect"])
        ty = cmd["title_rect"].bottom + 4
        pygame.draw.line(screen, NEON_PINK,
                         (cmd["title_rect"].left, ty),
                         (cmd["panel_rect"].right - 20, ty), 1)

        if self.widgets.selected_device is None:
            # prompt to select
            prompt = self.widgets.font_md.render("< SELECT A DEVICE >", True, TEXT_DIM)
            pr = prompt.get_rect(center=cmd["panel_rect"].center)
            screen.blit(prompt, pr)
            return

        # selected device name
        dev = self.widgets.selected_device
        name_surf = self.widgets.font_md.render(f">> {dev.device_name.title()}", True, NEON_PINK)
        screen.blit(name_surf, (cmd["panel_rect"].x + 20, 68))

        # ── power ──────────────────────────────────────────────────
        pwr = cmd["power"]
        screen.blit(pwr["label"], pwr["label_rect"])

        on_label = self.widgets.font_sm.render("ON", True, STATUS_OK)
        off_label = self.widgets.font_sm.render("OFF", True, STATUS_ERR)
        self.widgets._draw_retro_btn(screen, pwr["on_rect"], on_label, mouse_pos,
                                     border_color=STATUS_OK)
        self.widgets._draw_retro_btn(screen, pwr["off_rect"], off_label, mouse_pos,
                                     border_color=STATUS_ERR)

        # ── brightness ─────────────────────────────────────────────
        brt = cmd["brightness"]
        screen.blit(brt["label"], brt["label_rect"])
        for btn in brt["buttons"]:
            self.widgets._draw_retro_btn(screen, btn["rect"], btn["label"], mouse_pos)

        # ── colors ─────────────────────────────────────────────────
        clr = cmd["color"]
        screen.blit(clr["label"], clr["label_rect"])
        for btn in clr["buttons"]:
            self.widgets._draw_color_swatch(screen, btn["rect"], btn["rgb"],
                                            btn["label"], mouse_pos)

        # ── temperature ────────────────────────────────────────────
        tmp = cmd["temperature"]
        screen.blit(tmp["label"], tmp["label_rect"])
        for btn in tmp["buttons"]:
            self.widgets._draw_retro_btn(screen, btn["rect"], btn["label"], mouse_pos,
                                         sub_surf=btn["sub"])

    # ── status bar ──────────────────────────────────────────────────
    def _render_status_bar(self, screen):
        w = self.widgets
        if not w.status_message:
            return
        elapsed = time.time() - w.status_time
        if elapsed > 4:
            return
        # fade out in last second
        alpha = 255 if elapsed < 3 else int(255 * (4 - elapsed))
        bar_h = 36
        bar_y = self.widgets.display_size[1] - bar_h
        bar_rect = pygame.Rect(0, bar_y, self.widgets.display_size[0], bar_h)

        bar_surf = pygame.Surface((bar_rect.width, bar_rect.height), pygame.SRCALPHA)
        bar_surf.fill((0, 0, 0, min(180, alpha)))
        screen.blit(bar_surf, bar_rect)

        color = (*w.status_color[:3], alpha)
        txt = w.font_sm.render(w.status_message, True, color)
        text_rect = txt.get_rect(midleft=(20, bar_y + bar_h // 2 + 10))
        screen.blit(txt, text_rect)
