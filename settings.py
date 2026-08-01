"""
Settings screen for EduSnake
Tabbed layout: Gameplay | Audio | Display | Learning
All controls are fully wired to the settings dict.
Changes are applied live and saved to game_settings.json.
"""

import pygame
import json
import os
import constants
from game.ui.button import Button
from game.ui.slider import Slider
from game.ui.toggle import Toggle
from game.audio_manager import AudioManager


# ── defaults ──────────────────────────────────────────────────────────────────

DEFAULT_SETTINGS = {
    # Gameplay
    "difficulty":       "normal",
    "snake_speed":      10,
    "initial_length":   3,
    "pause_on_new_word": True,
    "show_hints":       True,

    # Audio
    "music_volume":          0.5,
    "sound_effects_volume":  0.7,
    "mute":                  False,

    # Display
    "show_grid":      True,
    "grid_opacity":   30,
    "animation_speed": 1.0,
    "show_fps":       False,

    # Learning
    "auto_advance":       True,
    "show_explanations":  True,
    "practice_mode":      False,
}

SETTINGS_FILE = constants.SETTINGS_FILE   # "game_settings.json"

TABS = [
    ("gameplay",  "Gameplay"),
    ("audio",     "Audio"),
    ("display",   "Display"),
    ("learning",  "Learning"),
]


# ── helpers ───────────────────────────────────────────────────────────────────

def _label(font, text, color, surface, x, y):
    s = font.render(text, True, color)
    surface.blit(s, (x, y))
    return s


# ── Settings class ────────────────────────────────────────────────────────────

class Settings:
    """Full settings screen with four tabs and live controls."""

    # ── init ──────────────────────────────────────────────────────────────────

    def __init__(self, screen_manager):
        self.screen_manager = screen_manager

        # Fonts
        self.title_font   = pygame.font.SysFont("Arial", 46, bold=True)
        self.section_font = pygame.font.SysFont("Arial", 28, bold=True)
        self.label_font   = pygame.font.SysFont("Arial", 22)
        self.small_font   = pygame.font.SysFont("Arial", 18)
        self.msg_font     = pygame.font.SysFont("Arial", 20, bold=True)

        # State
        self.active_tab    = "gameplay"
        self.save_message  = ""
        self.message_timer = 0

        # Load / create settings
        self.settings = self._load()

        # Build UI
        self._build_tabs()
        self._build_nav_buttons()
        self._build_gameplay_controls()
        self._build_audio_controls()
        self._build_display_controls()
        self._build_learning_controls()

        print("[Settings] Initialized")

    # ── persistence ───────────────────────────────────────────────────────────

    def _load(self) -> dict:
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, "r") as f:
                    saved = json.load(f)
                return {**DEFAULT_SETTINGS, **saved}
            except Exception:
                pass
        return dict(DEFAULT_SETTINGS)

    def save_settings(self):
        self._collect_from_ui()
        try:
            with open(SETTINGS_FILE, "w") as f:
                json.dump(self.settings, f, indent=4)
            self.save_message  = "Settings saved!"
            self.message_timer = 180
            AudioManager.play("save")
            AudioManager.apply_settings(self.settings)
        except Exception as e:
            self.save_message  = f"Error: {e}"
            self.message_timer = 180

    def reset_to_defaults(self):
        self.settings = dict(DEFAULT_SETTINGS)
        self._push_to_ui()
        self.save_message  = "Reset to defaults"
        self.message_timer = 180
        AudioManager.play("click")
        AudioManager.apply_settings(self.settings)

    # ── tab building ──────────────────────────────────────────────────────────

    def _build_tabs(self):
        self.tab_buttons = []
        tab_w = 180
        tab_h = 42
        gap   = 10
        total = len(TABS) * tab_w + (len(TABS) - 1) * gap
        sx    = constants.CENTER_X - total // 2

        for i, (tab_id, label) in enumerate(TABS):
            x   = sx + i * (tab_w + gap)
            btn = Button(x, 88, tab_w, tab_h, label,
                         lambda t=tab_id: self._switch_tab(t),
                         font_size=22)
            self.tab_buttons.append((btn, tab_id))

    def _switch_tab(self, tab_id):
        self.active_tab = tab_id

    # ── nav buttons ───────────────────────────────────────────────────────────

    def _build_nav_buttons(self):
        bw, bh = 150, 46
        bottom = constants.SCREEN_HEIGHT - 52

        self.back_button = Button(
            30, 20, 140, 45, "< BACK",
            lambda: self.screen_manager.switch_to("main_menu"),
            font_size=24,
        )
        self.save_button = Button(
            constants.CENTER_X - bw - 8, bottom, bw, bh, "SAVE",
            self.save_settings,
            font_size=24,
            color=(40, 120, 40), hover_color=(60, 160, 60),
        )
        self.reset_button = Button(
            constants.CENTER_X + 8, bottom, bw, bh, "RESET",
            self.reset_to_defaults,
            font_size=24,
            color=(120, 80, 30), hover_color=(160, 110, 40),
        )

    # ── gameplay controls ─────────────────────────────────────────────────────

    def _build_gameplay_controls(self):
        sx    = constants.CENTER_X - 150
        sw    = 320
        sh    = 20
        base  = 220

        self.speed_slider = Slider(
            sx, base, sw, sh,
            min_val=5, max_val=20,
            initial_val=self.settings["snake_speed"],
            label="Snake Speed",
        )
        self.length_slider = Slider(
            sx, base + 70, sw, sh,
            min_val=2, max_val=8,
            initial_val=self.settings["initial_length"],
            label="Starting Length",
        )

        # Difficulty buttons
        diff_y = 155
        bx     = constants.CENTER_X - 170
        self.easy_btn   = Button(bx,       diff_y, 105, 38, "EASY",
                                 lambda: self._set_difficulty("easy"),   font_size=20)
        self.normal_btn = Button(bx + 115, diff_y, 105, 38, "NORMAL",
                                 lambda: self._set_difficulty("normal"), font_size=20)
        self.hard_btn   = Button(bx + 230, diff_y, 105, 38, "HARD",
                                 lambda: self._set_difficulty("hard"),   font_size=20)

        tx = constants.CENTER_X - 240
        self.pause_toggle = Toggle(tx, base + 150, 60, 28,
                                   self.settings["pause_on_new_word"],
                                   label="Pause on New Word")
        self.hints_toggle = Toggle(tx, base + 200, 60, 28,
                                   self.settings["show_hints"],
                                   label="Show Hints")

    def _set_difficulty(self, level):
        self.settings["difficulty"] = level
        speeds = {"easy": 8, "normal": 10, "hard": 14}
        self.settings["snake_speed"] = speeds[level]
        self.speed_slider.value      = speeds[level]

    # ── audio controls ────────────────────────────────────────────────────────

    def _build_audio_controls(self):
        sx   = constants.CENTER_X - 160
        sw   = 340
        sh   = 20
        base = 210

        self.music_slider = Slider(
            sx, base, sw, sh,
            min_val=0, max_val=100,
            initial_val=int(self.settings["music_volume"] * 100),
            label="Music Volume",
        )
        self.sfx_slider = Slider(
            sx, base + 80, sw, sh,
            min_val=0, max_val=100,
            initial_val=int(self.settings["sound_effects_volume"] * 100),
            label="SFX Volume",
        )
        tx = constants.CENTER_X - 200
        self.mute_toggle = Toggle(tx, base + 170, 60, 28,
                                  self.settings["mute"], label="Mute All")

    # ── display controls ──────────────────────────────────────────────────────

    def _build_display_controls(self):
        sx   = constants.CENTER_X - 160
        sw   = 340
        sh   = 20
        base = 210
        tx   = constants.CENTER_X - 200

        self.grid_opacity_slider = Slider(
            sx, base + 60, sw, sh,
            min_val=0, max_val=100,
            initial_val=self.settings["grid_opacity"],
            label="Grid Opacity",
        )
        self.grid_toggle = Toggle(tx, base,      60, 28, self.settings["show_grid"],  label="Show Grid")
        self.fps_toggle  = Toggle(tx, base + 160, 60, 28, self.settings["show_fps"],   label="Show FPS")

    # ── learning controls ─────────────────────────────────────────────────────

    def _build_learning_controls(self):
        tx   = constants.CENTER_X - 220
        base = 200

        self.auto_toggle     = Toggle(tx, base,       60, 28, self.settings["auto_advance"],      label="Auto Advance")
        self.explain_toggle  = Toggle(tx, base + 60,  60, 28, self.settings["show_explanations"], label="Show Explanations")
        self.practice_toggle = Toggle(tx, base + 120, 60, 28, self.settings["practice_mode"],     label="Practice Mode")

    # ── sync helpers ──────────────────────────────────────────────────────────

    def _collect_from_ui(self):
        """Read UI widgets -> update self.settings."""
        # Gameplay
        self.settings["snake_speed"]       = self.speed_slider.value
        self.settings["initial_length"]    = self.length_slider.value
        self.settings["pause_on_new_word"] = self.pause_toggle.active
        self.settings["show_hints"]        = self.hints_toggle.active

        # Determine difficulty from speed
        spd = self.speed_slider.value
        if spd <= 8:
            self.settings["difficulty"] = "easy"
        elif spd <= 11:
            self.settings["difficulty"] = "normal"
        else:
            self.settings["difficulty"] = "hard"

        # Audio
        self.settings["music_volume"]         = self.music_slider.value / 100
        self.settings["sound_effects_volume"] = self.sfx_slider.value  / 100
        self.settings["mute"]                 = self.mute_toggle.active

        # Display
        self.settings["show_grid"]    = self.grid_toggle.active
        self.settings["grid_opacity"] = self.grid_opacity_slider.value
        self.settings["show_fps"]     = self.fps_toggle.active

        # Learning
        self.settings["auto_advance"]      = self.auto_toggle.active
        self.settings["show_explanations"] = self.explain_toggle.active
        self.settings["practice_mode"]     = self.practice_toggle.active

    def _push_to_ui(self):
        """Write self.settings -> UI widgets after a reset."""
        self.speed_slider.value          = self.settings["snake_speed"]
        self.length_slider.value         = self.settings["initial_length"]
        self.music_slider.value          = int(self.settings["music_volume"] * 100)
        self.sfx_slider.value            = int(self.settings["sound_effects_volume"] * 100)
        self.grid_opacity_slider.value   = self.settings["grid_opacity"]

        self.pause_toggle.active    = self.settings["pause_on_new_word"]
        self.hints_toggle.active    = self.settings["show_hints"]
        self.mute_toggle.active     = self.settings["mute"]
        self.grid_toggle.active     = self.settings["show_grid"]
        self.fps_toggle.active      = self.settings["show_fps"]
        self.auto_toggle.active     = self.settings["auto_advance"]
        self.explain_toggle.active  = self.settings["show_explanations"]
        self.practice_toggle.active = self.settings["practice_mode"]

    # ── event handling ────────────────────────────────────────────────────────

    def handle_event(self, event):
        self.back_button.handle_event(event)
        self.save_button.handle_event(event)
        self.reset_button.handle_event(event)

        for btn, _ in self.tab_buttons:
            btn.handle_event(event)

        if self.active_tab == "gameplay":
            self.speed_slider.handle_event(event)
            self.length_slider.handle_event(event)
            self.easy_btn.handle_event(event)
            self.normal_btn.handle_event(event)
            self.hard_btn.handle_event(event)
            self.pause_toggle.handle_event(event)
            self.hints_toggle.handle_event(event)

        elif self.active_tab == "audio":
            self.music_slider.handle_event(event)
            self.sfx_slider.handle_event(event)
            self.mute_toggle.handle_event(event)

        elif self.active_tab == "display":
            self.grid_toggle.handle_event(event)
            self.grid_opacity_slider.handle_event(event)
            self.fps_toggle.handle_event(event)

        elif self.active_tab == "learning":
            self.auto_toggle.handle_event(event)
            self.explain_toggle.handle_event(event)
            self.practice_toggle.handle_event(event)

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.screen_manager.switch_to("main_menu")

    # ── update ────────────────────────────────────────────────────────────────

    def update(self):
        self.back_button.update()
        self.save_button.update()
        self.reset_button.update()

        for btn, _ in self.tab_buttons:
            btn.update()

        if self.active_tab == "gameplay":
            self.speed_slider.update()
            self.length_slider.update()
            self.easy_btn.update()
            self.normal_btn.update()
            self.hard_btn.update()
            self.pause_toggle.update()
            self.hints_toggle.update()

        elif self.active_tab == "audio":
            self.music_slider.update()
            self.sfx_slider.update()
            self.mute_toggle.update()

        elif self.active_tab == "display":
            self.grid_toggle.update()
            self.grid_opacity_slider.update()
            self.fps_toggle.update()

        elif self.active_tab == "learning":
            self.auto_toggle.update()
            self.explain_toggle.update()
            self.practice_toggle.update()

        if self.message_timer > 0:
            self.message_timer -= 1

    # ── drawing ───────────────────────────────────────────────────────────────

    def draw(self, surface):
        # ── Title ──
        t = self.title_font.render("SETTINGS", True, constants.COLORS["PRIMARY"])
        surface.blit(t, t.get_rect(center=(constants.CENTER_X, 46)))

        # ── Tabs ──
        for btn, tab_id in self.tab_buttons:
            if tab_id == self.active_tab:
                glow = btn.rect.inflate(6, 6)
                pygame.draw.rect(surface, constants.COLORS["ACCENT"], glow, 3, border_radius=12)
            btn.draw(surface)

        # ── Content panel ──
        panel = pygame.Rect(constants.CENTER_X - 480, 144, 960, 502)
        pygame.draw.rect(surface, constants.COLORS["PANEL"], panel, border_radius=16)
        pygame.draw.rect(surface, constants.COLORS["BORDER"], panel, 2,  border_radius=16)

        # ── Tab content ──
        if self.active_tab == "gameplay":
            self._draw_gameplay(surface)
        elif self.active_tab == "audio":
            self._draw_audio(surface)
        elif self.active_tab == "display":
            self._draw_display(surface)
        elif self.active_tab == "learning":
            self._draw_learning(surface)

        # ── Nav buttons ──
        self.back_button.draw(surface)
        self.save_button.draw(surface)
        self.reset_button.draw(surface)

        # ── Save message ──
        if self.message_timer > 0:
            alpha = min(255, self.message_timer * 4)
            col   = constants.COLORS["ACCENT"] if "saved" in self.save_message.lower() else constants.COLORS["SECONDARY"]
            ms    = self.msg_font.render(self.save_message, True, col)
            surface.blit(ms, ms.get_rect(center=(constants.CENTER_X, constants.SCREEN_HEIGHT - 90)))

    # ── tab draw helpers ──────────────────────────────────────────────────────

    def _draw_section(self, surface, title, y):
        s = self.section_font.render(title, True, constants.COLORS["SECONDARY"])
        surface.blit(s, s.get_rect(center=(constants.CENTER_X, y)))
        return y + 36

    def _draw_gameplay(self, surface):
        y = self._draw_section(surface, "Gameplay Settings", 164)

        # Difficulty row
        lbl = self.label_font.render("Difficulty:", True, constants.COLORS["TEXT"])
        surface.blit(lbl, (constants.CENTER_X - 330, 158))

        diff_colors = {"easy": (100, 220, 100), "normal": (255, 220, 60), "hard": (255, 90, 90)}
        for btn, diff_id in [
            (self.easy_btn,   "easy"),
            (self.normal_btn, "normal"),
            (self.hard_btn,   "hard"),
        ]:
            if self.settings["difficulty"] == diff_id:
                pygame.draw.rect(surface, diff_colors[diff_id], btn.rect.inflate(4, 4), 3, border_radius=10)
            btn.draw(surface)

        # Speed slider
        self.speed_slider.draw(surface)
        sv = self.small_font.render(f"Current: {self.speed_slider.value} cells/s",
                                    True, constants.COLORS["BORDER"])
        surface.blit(sv, (constants.CENTER_X + 185, 217))

        # Length slider
        self.length_slider.draw(surface)
        lv = self.small_font.render(f"Current: {self.length_slider.value} segments",
                                    True, constants.COLORS["BORDER"])
        surface.blit(lv, (constants.CENTER_X + 185, 287))

        # Toggles
        self.pause_toggle.draw(surface)
        self.hints_toggle.draw(surface)

    def _draw_audio(self, surface):
        self._draw_section(surface, "Audio Settings", 164)

        self.music_slider.draw(surface)
        mv = self.small_font.render(f"{self.music_slider.value}%", True, constants.COLORS["BORDER"])
        surface.blit(mv, (constants.CENTER_X + 195, 207))

        self.sfx_slider.draw(surface)
        sv = self.small_font.render(f"{self.sfx_slider.value}%", True, constants.COLORS["BORDER"])
        surface.blit(sv, (constants.CENTER_X + 195, 287))

        self.mute_toggle.draw(surface)

        # Volume bar preview
        if not self.mute_toggle.active:
            bar_y   = 415
            bar_w   = 300
            bar_x   = constants.CENTER_X - bar_w // 2
            pygame.draw.rect(surface, (50, 50, 70), (bar_x, bar_y, bar_w, 14), border_radius=7)
            fill_w = int(self.music_slider.value / 100 * bar_w)
            if fill_w > 0:
                pygame.draw.rect(surface, constants.COLORS["PRIMARY"],
                                 (bar_x, bar_y, fill_w, 14), border_radius=7)
            note = self.small_font.render("Music preview bar", True, constants.COLORS["BORDER"])
            surface.blit(note, note.get_rect(center=(constants.CENTER_X, bar_y + 28)))
        else:
            muted_t = self.label_font.render("MUTED", True, (180, 80, 80))
            surface.blit(muted_t, muted_t.get_rect(center=(constants.CENTER_X, 415)))

    def _draw_display(self, surface):
        self._draw_section(surface, "Display Settings", 164)

        self.grid_toggle.draw(surface)

        lbl = self.label_font.render("Grid opacity:", True, constants.COLORS["TEXT"])
        surface.blit(lbl, (constants.CENTER_X - 350, 270))
        self.grid_opacity_slider.draw(surface)
        ov = self.small_font.render(f"{self.grid_opacity_slider.value}%",
                                    True, constants.COLORS["BORDER"])
        surface.blit(ov, (constants.CENTER_X + 195, 267))

        self.fps_toggle.draw(surface)

        # Grid preview box
        prv = pygame.Rect(constants.CENTER_X + 200, 200, 120, 120)
        pygame.draw.rect(surface, (20, 20, 36), prv, border_radius=6)
        pygame.draw.rect(surface, constants.COLORS["BORDER"], prv, 2, border_radius=6)
        if self.grid_toggle.active:
            op  = max(10, self.grid_opacity_slider.value)
            col = (100 + op, 100 + op, 160)
            for gx in range(prv.left, prv.right, 20):
                pygame.draw.line(surface, col, (gx, prv.top), (gx, prv.bottom), 1)
            for gy in range(prv.top, prv.bottom, 20):
                pygame.draw.line(surface, col, (prv.left, gy), (prv.right, gy), 1)
        pl = self.small_font.render("Grid preview", True, constants.COLORS["BORDER"])
        surface.blit(pl, pl.get_rect(center=(prv.centerx, prv.bottom + 14)))

    def _draw_learning(self, surface):
        self._draw_section(surface, "Learning Preferences", 164)

        self.auto_toggle.draw(surface)
        self.explain_toggle.draw(surface)
        self.practice_toggle.draw(surface)

        # Descriptions
        descs = [
            ("Auto Advance",      "Automatically progress to the next question when correct."),
            ("Show Explanations", "Display brief concept explanations after each answer."),
            ("Practice Mode",     "No score penalty for wrong answers — great for learning!"),
        ]
        dy = 350
        for title, desc in descs:
            t_s = self.small_font.render(f"• {title}: {desc}", True, (140, 140, 160))
            surface.blit(t_s, (constants.CENTER_X - 380, dy))
            dy += 28
