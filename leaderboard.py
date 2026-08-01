"""
Leaderboard screen for EduSnake
- Stores top 10 scores per game mode
- Player name entry on game over
- Loads / saves from leaderboard.json
- Tabbed by mode: Classic, Bug Hunter, Word Wizard, Syntax Painter
"""

import pygame
import json
import os
import constants
from game.ui.button import Button


# ── constants ─────────────────────────────────────────────────────────────────

LEADERBOARD_FILE = constants.LEADERBOARD_FILE   # "leaderboard.json"
MAX_ENTRIES = 10

MODES = [
    ("classic",        "Snake"),
    ("bug_hunter",     "Bug Hunter"),
    ("word_wizard",    "Word Wizard"),
    ("syntax_painter", "Syntax Painter"),
]


# ── persistence helpers ───────────────────────────────────────────────────────

def load_leaderboard() -> dict:
    """Return the leaderboard dict, creating it if absent or corrupt."""
    empty = {m: [] for m, _ in MODES}
    if not os.path.exists(LEADERBOARD_FILE):
        return empty
    try:
        with open(LEADERBOARD_FILE, "r") as f:
            data = json.load(f)
        for m, _ in MODES:
            data.setdefault(m, [])
        return data
    except Exception:
        return empty


def save_leaderboard(data: dict) -> None:
    try:
        with open(LEADERBOARD_FILE, "w") as f:
            json.dump(data, f, indent=4)
    except Exception as e:
        print(f"[Leaderboard] Save error: {e}")


def add_score(mode: str, name: str, score: int) -> int:
    """
    Insert a score for the given mode and persist it.
    Returns the 1-based rank achieved, or -1 if it doesn't crack the top list.
    """
    from datetime import datetime
    data = load_leaderboard()
    entries = data.get(mode, [])
    entry = {
        "name":  name[:12].strip() or "Player",
        "score": score,
        "date":  datetime.now().strftime("%d %b %Y"),
    }
    entries.append(entry)
    entries.sort(key=lambda e: e["score"], reverse=True)
    entries = entries[:MAX_ENTRIES]
    data[mode] = entries
    save_leaderboard(data)
    for i, e in enumerate(entries):
        if e["name"] == entry["name"] and e["score"] == entry["score"]:
            return i + 1
    return -1


def qualifies(mode: str, score: int) -> bool:
    """Return True if this score would make it into the top-10 for the mode."""
    data = load_leaderboard()
    entries = data.get(mode, [])
    if len(entries) < MAX_ENTRIES:
        return True
    return score > entries[-1]["score"]


# ── name-entry overlay ────────────────────────────────────────────────────────

class NameEntryOverlay:
    """
    Modal shown when the player earns a top-10 score.
    Check .done each frame; when True, read .player_name.
    """

    def __init__(self, score: int, rank: int):
        self.score       = score
        self.rank        = rank
        self.player_name = ""
        self.done        = False
        self.cancelled   = False
        self.cursor_tick = 0

        self.title_font = pygame.font.SysFont("Arial", 36, bold=True)
        self.label_font = pygame.font.SysFont("Arial", 26)
        self.input_font = pygame.font.SysFont("Arial", 32, bold=True)
        self.hint_font  = pygame.font.SysFont("Arial", 20)

        w, h = 520, 290
        self.box = pygame.Rect(
            constants.CENTER_X - w // 2,
            constants.CENTER_Y - h // 2,
            w, h,
        )

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                self.done = True
            elif event.key == pygame.K_ESCAPE:
                self.player_name = "Player"
                self.done        = True
                self.cancelled   = True
            elif event.key == pygame.K_BACKSPACE:
                self.player_name = self.player_name[:-1]
            else:
                if len(self.player_name) < 12 and event.unicode.isprintable():
                    self.player_name += event.unicode

    def update(self):
        self.cursor_tick += 1

    def draw(self, surface):
        # Dim the background
        veil = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        veil.fill((0, 0, 0, 170))
        surface.blit(veil, (0, 0))

        # Panel
        pygame.draw.rect(surface, constants.COLORS["PANEL"], self.box, border_radius=20)
        pygame.draw.rect(surface, constants.COLORS["ACCENT"], self.box, 3, border_radius=20)

        cx = self.box.centerx
        y  = self.box.top + 30

        # ── rank badge ──
        rank_colors = [(255, 215, 0), (192, 192, 192), (205, 127, 50)]
        r_color = rank_colors[self.rank - 1] if self.rank <= 3 else constants.COLORS["PRIMARY"]
        medals  = {1: "#1", 2: "#2", 3: "#3"}
        badge   = medals.get(self.rank, f"#{self.rank}")
        title_t = self.title_font.render(f"{badge}  New High Score!", True, r_color)
        surface.blit(title_t, title_t.get_rect(center=(cx, y))); y += 52

        # ── score ──
        sc_t = self.label_font.render(f"Score: {self.score:,}", True, constants.COLORS["TEXT"])
        surface.blit(sc_t, sc_t.get_rect(center=(cx, y))); y += 46

        # ── label ──
        lb_t = self.label_font.render("Enter your name:", True, constants.COLORS["SECONDARY"])
        surface.blit(lb_t, lb_t.get_rect(center=(cx, y))); y += 42

        # ── input box ──
        inp = pygame.Rect(self.box.left + 44, y, self.box.width - 88, 46)
        pygame.draw.rect(surface, (20, 20, 36), inp, border_radius=10)
        pygame.draw.rect(surface, constants.COLORS["BORDER"], inp, 2, border_radius=10)
        caret   = "|" if (self.cursor_tick // 30) % 2 == 0 else " "
        display = self.player_name + caret
        in_t    = self.input_font.render(display, True, constants.COLORS["TEXT"])
        surface.blit(in_t, in_t.get_rect(center=inp.center)); y += 58

        # ── hint ──
        ht = self.hint_font.render("ENTER to confirm  •  ESC to skip", True, constants.COLORS["BORDER"])
        surface.blit(ht, ht.get_rect(center=(cx, y)))


# ── main Leaderboard screen ───────────────────────────────────────────────────

class Leaderboard:
    """
    Full leaderboard display with four mode tabs, animated rows, and clear button.
    """

    def __init__(self, screen_manager):
        self.screen_manager = screen_manager

        self.title_font  = pygame.font.SysFont("Arial", 50, bold=True)
        self.tab_font    = pygame.font.SysFont("Arial", 22, bold=True)
        self.header_font = pygame.font.SysFont("Arial", 20, bold=True)
        self.row_font    = pygame.font.SysFont("Arial", 22)
        self.rank_font   = pygame.font.SysFont("Arial", 24, bold=True)
        self.empty_font  = pygame.font.SysFont("Arial", 26)
        self.msg_font    = pygame.font.SysFont("Arial", 20, bold=True)

        self.active_mode   = "classic"
        self.data          = load_leaderboard()
        self.message       = ""
        self.message_timer = 0
        self.row_alpha     = 0

        self._build_tabs()

        self.back_button = Button(
            30, 20, 140, 45, "< BACK",
            lambda: screen_manager.go_back(),
            font_size=26,
        )
        self.clear_button = Button(
            constants.SCREEN_WIDTH - 190, 20, 160, 45, "CLEAR",
            self._clear_current,
            font_size=24,
            color=(120, 40, 40),
            hover_color=(180, 60, 60),
        )

    # ── tabs ──────────────────────────────────────────────────────────────────

    def _build_tabs(self):
        self.tab_buttons = []
        tab_w  = 200
        tab_h  = 44
        gap    = 10
        total  = len(MODES) * tab_w + (len(MODES) - 1) * gap
        sx     = constants.CENTER_X - total // 2

        for i, (mode_id, label) in enumerate(MODES):
            x   = sx + i * (tab_w + gap)
            btn = Button(
                x, 88, tab_w, tab_h, label,
                lambda m=mode_id: self._switch_tab(m),
                font_size=22,
            )
            self.tab_buttons.append((btn, mode_id))

    def _switch_tab(self, mode_id):
        self.active_mode = mode_id
        self.row_alpha   = 0

    # ── actions ───────────────────────────────────────────────────────────────

    def _clear_current(self):
        self.data[self.active_mode] = []
        save_leaderboard(self.data)
        label = next(lbl for mid, lbl in MODES if mid == self.active_mode)
        self.message       = f"Cleared {label} scores"
        self.message_timer = 180

    def refresh(self):
        """Reload from disk (call after add_score)."""
        self.data = load_leaderboard()

    # ── lifecycle ─────────────────────────────────────────────────────────────

    def handle_event(self, event):
        self.back_button.handle_event(event)
        self.clear_button.handle_event(event)
        for btn, _ in self.tab_buttons:
            btn.handle_event(event)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.screen_manager.go_back()

    def update(self):
        self.back_button.update()
        self.clear_button.update()
        for btn, _ in self.tab_buttons:
            btn.update()
        if self.row_alpha < 255:
            self.row_alpha = min(255, self.row_alpha + 15)
        if self.message_timer > 0:
            self.message_timer -= 1

    # ── drawing ───────────────────────────────────────────────────────────────

    def draw(self, surface):
        # Title
        t = self.title_font.render("LEADERBOARD", True, constants.COLORS["SECONDARY"])
        surface.blit(t, t.get_rect(center=(constants.CENTER_X, 46)))

        # Tabs
        for btn, mode_id in self.tab_buttons:
            if mode_id == self.active_mode:
                glow = btn.rect.inflate(6, 6)
                pygame.draw.rect(surface, constants.COLORS["ACCENT"], glow, 3, border_radius=12)
            btn.draw(surface)

        # Table panel
        tbl = pygame.Rect(constants.CENTER_X - 520, 148, 1040, 490)
        pygame.draw.rect(surface, constants.COLORS["PANEL"], tbl, border_radius=16)
        pygame.draw.rect(surface, constants.COLORS["BORDER"], tbl, 2, border_radius=16)

        # Column layout: rank | name | score | date
        lx = tbl.left + 24
        col_offsets = [0, 80, 520, 720]
        col_xs      = [lx + o for o in col_offsets]
        hy          = tbl.top + 16

        for header, cx in zip(["#", "PLAYER", "SCORE", "DATE"], col_xs):
            hs = self.header_font.render(header, True, constants.COLORS["SECONDARY"])
            surface.blit(hs, (cx, hy))

        div_y = hy + 32
        pygame.draw.line(surface, constants.COLORS["BORDER"],
                         (tbl.left + 10, div_y), (tbl.right - 10, div_y), 2)

        entries = self.data.get(self.active_mode, [])

        if not entries:
            es = self.empty_font.render("No scores yet — play a game first!",
                                        True, constants.COLORS["BORDER"])
            surface.blit(es, es.get_rect(center=(constants.CENTER_X, tbl.centery + 20)))
        else:
            row_h = 44
            ry    = div_y + 8
            medal_col = [(255, 215, 0), (192, 192, 192), (205, 127, 50)]

            for i, entry in enumerate(entries):
                rank  = i + 1
                alpha = max(0, min(255, self.row_alpha - i * 10))
                if alpha <= 0:
                    continue

                # Alternating tint
                if i % 2 == 0:
                    bg = pygame.Surface((tbl.width - 20, row_h - 4), pygame.SRCALPHA)
                    bg.fill((255, 255, 255, 16))
                    surface.blit(bg, (tbl.left + 10, ry))

                # Rank
                r_col  = medal_col[rank - 1] if rank <= 3 else constants.COLORS["TEXT"]
                rk_txt = {1: "1st", 2: "2nd", 3: "3rd"}.get(rank, f"#{rank}")
                rks    = self.rank_font.render(rk_txt, True, r_col)
                surface.blit(rks, (col_xs[0], ry + 8))

                # Name
                ns = self.row_font.render(entry.get("name", "---"), True, constants.COLORS["TEXT"])
                surface.blit(ns, (col_xs[1], ry + 8))

                # Score
                ss = self.row_font.render(f"{entry.get('score', 0):,}", True, constants.COLORS["PRIMARY"])
                surface.blit(ss, (col_xs[2], ry + 8))

                # Date
                ds = self.row_font.render(entry.get("date", ""), True, constants.COLORS["BORDER"])
                surface.blit(ds, (col_xs[3], ry + 8))

                ry += row_h

        # Message
        if self.message_timer > 0:
            mc  = constants.COLORS["ACCENT"] if "Cleared" in self.message else (255, 100, 100)
            ms  = self.msg_font.render(self.message, True, mc)
            surface.blit(ms, ms.get_rect(center=(constants.CENTER_X, tbl.bottom + 28)))

        # Buttons
        self.back_button.draw(surface)
        self.clear_button.draw(surface)
