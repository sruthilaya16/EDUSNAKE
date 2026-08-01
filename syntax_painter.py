"""
Syntax Painter — fixed version.
Key fixes:
  - Violet / any colour NEVER blinks unless CHECK was pressed and marked it wrong
  - Clicking a token clears its wrong flag immediately so no stale red border
  - All palette colours are stored as plain tuples — comparison always works
  - Multi-row word-wrap layout for long code lines
  - Leaderboard name-entry on level completion
"""

import pygame
import constants
from game.ui.button import Button
from game.token_parser import TokenParser
from game.painter_levels import PaintingLevels
from game.screens.leaderboard import NameEntryOverlay, add_score, qualifies
from game.audio_manager import AudioManager

# ── layout ────────────────────────────────────────────────────────────────────
CX        = constants.CENTER_X
CY        = constants.CENTER_Y
SCW       = constants.SCREEN_WIDTH
SCH       = constants.SCREEN_HEIGHT

CANVAS_X  = CX - 490
CANVAS_Y  = 145
CANVAS_W  = 980
CANVAS_H  = 300
PAL_Y     = CANVAS_Y + CANVAS_H + 14
PAL_H     = 68
BTN_Y     = PAL_Y + PAL_H + 14
TOK_H     = 46
TOK_PAD   = 8
ROW_GAP   = TOK_H + 10
MAX_ROW_W = CANVAS_W - 40


class SyntaxPainterScreen:

    # ── init ──────────────────────────────────────────────────────────────────
    def __init__(self, screen_manager):
        self.screen_manager = screen_manager

        self.title_f = pygame.font.SysFont("Arial", 34, bold=True)
        self.inst_f  = pygame.font.SysFont("Arial", 20)
        self.tok_f   = pygame.font.SysFont("Consolas", 21, bold=True)
        self.hud_f   = pygame.font.SysFont("Arial", 22)
        self.big_f   = pygame.font.SysFont("Arial", 44, bold=True)
        self.msg_f   = pygame.font.SysFont("Arial", 24)
        self.lbl_f   = pygame.font.SysFont("Arial", 16, bold=True)

        # State
        self.level       = 1
        self.score       = 0
        self.time_left   = 0.0
        self.active      = False
        self.complete    = False
        self.show_win    = False
        self.time_up     = False
        self.name_entry  = None
        self.score_saved = False
        self.tokens      = []
        self.sel_color   = None   # currently selected palette colour (tuple)

        # Build palette as plain tuples — MUST match token_parser colour values exactly
        self.palette = [
            ("Keyword",   (65,  105, 225)),   # Royal Blue
            ("String",    (255, 215,   0)),   # Gold
            ("Number",    (255, 140,   0)),   # Orange
            ("Variable",  (34,  139,  34)),   # Forest Green
            ("Function",  (138,  43, 226)),   # Blue Violet  ← violet
            ("Operator",  (220,  20,  60)),   # Crimson Red
        ]

        self.canvas_rect = pygame.Rect(CANVAS_X, CANVAS_Y, CANVAS_W, CANVAS_H)
        self.pal_rect    = pygame.Rect(CANVAS_X, PAL_Y,    CANVAS_W, PAL_H)

        self._build_buttons()
        self.load_level(1)

    # ── level load ────────────────────────────────────────────────────────────
    def load_level(self, n):
        data = PaintingLevels.get_level(n)
        if not data:
            return False

        self.level      = n
        self.code       = data["code"]
        self.title      = data["title"]
        self.inst       = data["instructions"]
        self.time_left  = float(data["time_limit"])

        raw = TokenParser.parse_code(self.code)
        self.tokens = []
        for t in raw:
            cc = t["correct_color"]
            self.tokens.append({
                "text":  t["text"],
                "type":  t["type"],
                "color": None,          # painted colour (tuple) or None
                "cc":    tuple(cc),     # correct colour, always tuple
                "wrong": False,         # only True after CHECK pressed
                "rect":  None,
            })

        self._layout()
        self.sel_color   = None
        self.active      = True
        self.complete    = False
        self.show_win    = False
        self.time_up     = False
        self.name_entry  = None
        self.score_saved = False

        self.check_btn.visible = True
        self.next_btn.visible  = False
        self.cont_btn.visible  = False
        return True

    # ── token layout ──────────────────────────────────────────────────────────
    def _layout(self):
        if not self.tokens:
            return
        for t in self.tokens:
            t["_w"] = max(self.tok_f.size(t["text"])[0] + TOK_PAD * 2, 38)

        rows, row, row_w = [], [], 0
        for t in self.tokens:
            if row and row_w + t["_w"] + TOK_PAD > MAX_ROW_W:
                rows.append(row); row = [t]; row_w = t["_w"] + TOK_PAD
            else:
                row.append(t);    row_w += t["_w"] + TOK_PAD
        if row:
            rows.append(row)

        total_h = len(rows) * ROW_GAP - 10
        sy = self.canvas_rect.centery - total_h // 2
        for ri, rrow in enumerate(rows):
            rw = sum(t["_w"] for t in rrow) + TOK_PAD * (len(rrow) - 1)
            sx = self.canvas_rect.centerx - rw // 2
            x  = sx
            y  = sy + ri * ROW_GAP
            for t in rrow:
                t["rect"] = pygame.Rect(x, y, t["_w"], TOK_H)
                x += t["_w"] + TOK_PAD

    # ── buttons ───────────────────────────────────────────────────────────────
    def _build_buttons(self):
        bw, bh = 210, 48
        self.back_btn  = Button(20, 20, 160, 44, "< BACK",
                                lambda: self.screen_manager.switch_to("mode_select"),
                                font_size=22)
        self.check_btn = Button(CX - bw // 2, BTN_Y, bw, bh, "CHECK PAINTING",
                                self._check, font_size=24,
                                color=(35, 110, 35), hover_color=(55, 160, 55))
        self.retry_btn = Button(CX - bw - 18, BTN_Y, bw, bh, "RETRY LEVEL",
                                lambda: self.load_level(self.level), font_size=24)
        self.next_btn  = Button(CX + 18, BTN_Y, bw, bh, "NEXT LEVEL",
                                self._next, font_size=24,
                                color=(40, 80, 160), hover_color=(60, 110, 210))
        self.cont_btn  = Button(CX - bw // 2, BTN_Y, bw, bh, "CONTINUE",
                                self._cont, font_size=24)
        self.next_btn.visible = False
        self.cont_btn.visible = False

    def _next(self):
        nxt = self.level + 1
        if nxt <= PaintingLevels.get_total_levels():
            self.load_level(nxt)
        else:
            self.screen_manager.switch_to("mode_select")

    def _cont(self):
        self.show_win          = False
        self.cont_btn.visible  = False
        self.check_btn.visible = True

    # ── CHECK logic ───────────────────────────────────────────────────────────
    def _check(self):
        # First clear all wrong flags
        for t in self.tokens:
            t["wrong"] = False

        unpainted = [t for t in self.tokens if t["color"] is None]
        if unpainted:
            for t in unpainted:
                t["wrong"] = True   # flag only unpainted ones
            return

        correct = sum(1 for t in self.tokens if t["color"] == t["cc"])

        if correct == len(self.tokens):
            bonus = max(0, int(self.time_left)) * 2
            self.score      += 100 * self.level + bonus
            self.complete    = True
            self.active      = False
            self.show_win    = True
            self.check_btn.visible = False
            self.next_btn.visible  = True
            self.cont_btn.visible  = True
            AudioManager.play("check_ok")
            if not self.score_saved and qualifies("syntax_painter", self.score):
                from game.screens.leaderboard import load_leaderboard
                entries = load_leaderboard().get("syntax_painter", [])
                rank = sum(1 for e in entries if e["score"] >= self.score) + 1
                self.name_entry = NameEntryOverlay(self.score, max(1, rank))
        else:
            AudioManager.play("check_bad")
            # Only mark WRONG tokens (those with a colour but wrong one)
            for t in self.tokens:
                if t["color"] is not None and t["color"] != t["cc"]:
                    t["wrong"] = True

    # ── palette / token click ─────────────────────────────────────────────────
    def _pal_click(self, mx, my):
        cw = CANVAS_W // len(self.palette)
        for i, (_, col) in enumerate(self.palette):
            r = pygame.Rect(self.pal_rect.x + i * cw + 4,
                            self.pal_rect.y + 4, cw - 8, PAL_H - 8)
            if r.collidepoint(mx, my):
                self.sel_color = col
                return

    def _tok_click(self, mx, my):
        if self.sel_color is None:
            return
        for t in self.tokens:
            if t["rect"] and t["rect"].collidepoint(mx, my):
                t["color"] = self.sel_color
                t["wrong"] = False   # clear wrong immediately on repaint
                AudioManager.play("paint")
                return

    # ── events ────────────────────────────────────────────────────────────────
    def handle_event(self, event):
        self.back_btn.handle_event(event)

        if self.name_entry and not self.name_entry.done:
            self.name_entry.handle_event(event)
            return

        if self.show_win:
            self.next_btn.handle_event(event)
            self.cont_btn.handle_event(event)
            self.retry_btn.handle_event(event)
        elif self.time_up:
            self.retry_btn.handle_event(event)
        else:
            self.check_btn.handle_event(event)
            self.retry_btn.handle_event(event)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            if self.show_win or self.time_up:
                return
            if self.pal_rect.collidepoint(mx, my):
                self._pal_click(mx, my)
            elif self.canvas_rect.collidepoint(mx, my):
                self._tok_click(mx, my)

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.screen_manager.switch_to("mode_select")

    # ── update ────────────────────────────────────────────────────────────────
    def update(self):
        self.back_btn.update()

        if self.name_entry:
            self.name_entry.update()
            if self.name_entry.done and not self.score_saved:
                add_score("syntax_painter", self.name_entry.player_name, self.score)
                self.score_saved = True
            return

        if self.show_win:
            self.next_btn.update()
            self.cont_btn.update()
            self.retry_btn.update()
            return

        if self.active:
            self.time_left -= 1 / 60.0
            if self.time_left <= 0:
                self.time_left = 0
                self.active    = False
                self.time_up   = True

        self.check_btn.update()
        self.retry_btn.update()

    # ── draw ──────────────────────────────────────────────────────────────────
    def draw(self, surface):
        surface.fill(constants.COLORS["BACKGROUND"])
        self._draw_grid(surface)
        self._draw_title(surface)
        self._draw_canvas(surface)
        self._draw_tokens(surface)
        self._draw_palette(surface)
        self._draw_hud(surface)
        self._draw_buttons(surface)
        if self.time_up:
            self._draw_timeup(surface)
        if self.show_win:
            self._draw_win(surface)
        if self.name_entry and not self.name_entry.done:
            self.name_entry.draw(surface)

    def _draw_title(self, surface):
        t = self.title_f.render(
            f"Syntax Painter  |  Level {self.level}: {self.title}",
            True, constants.COLORS["PRIMARY"])
        surface.blit(t, t.get_rect(center=(CX, 26)))
        i = self.inst_f.render(self.inst, True, constants.COLORS["SECONDARY"])
        surface.blit(i, i.get_rect(center=(CX, 58)))

    def _draw_canvas(self, surface):
        pygame.draw.rect(surface, constants.COLORS["SYNTAX_CANVAS"],
                         self.canvas_rect, border_radius=12)
        pygame.draw.rect(surface, constants.COLORS["BORDER"],
                         self.canvas_rect, 2, border_radius=12)

    def _draw_tokens(self, surface):
        tick = pygame.time.get_ticks()
        for t in self.tokens:
            if t["rect"] is None:
                continue

            col   = t["color"]
            wrong = t["wrong"]

            # ── background colour ─────────────────────────────────────────
            if col is not None:
                if wrong:
                    # blink between painted colour and red — slow 700 ms period
                    bg = (200, 40, 40) if (tick // 700) % 2 == 0 else col
                else:
                    bg = col          # STEADY — no blink at all when correct
            else:
                if wrong:
                    # unpainted but CHECK said "paint me" — gentle pulse
                    bg = (90, 55, 55) if (tick // 700) % 2 == 0 else (60, 60, 80)
                else:
                    bg = (60, 60, 80)  # normal unpainted grey-blue

            pygame.draw.rect(surface, bg, t["rect"], border_radius=6)

            # border: red if wrong, bright white if just painted, else dim
            if wrong:
                border_col = (255, 60, 60)
                bw = 2
            elif col is not None:
                border_col = (220, 220, 240)
                bw = 1
            else:
                border_col = (100, 100, 120)
                bw = 1
            pygame.draw.rect(surface, border_col, t["rect"], bw, border_radius=6)

            # text — dark on painted, light on unpainted
            text_col = (10, 10, 10) if col is not None else (190, 190, 210)
            ts = self.tok_f.render(t["text"], True, text_col)
            surface.blit(ts, ts.get_rect(center=t["rect"].center))

    def _draw_palette(self, surface):
        pygame.draw.rect(surface, constants.COLORS["PANEL"], self.pal_rect, border_radius=10)
        pygame.draw.rect(surface, constants.COLORS["BORDER"], self.pal_rect, 2, border_radius=10)
        cw = CANVAS_W // len(self.palette)
        for i, (name, col) in enumerate(self.palette):
            r = pygame.Rect(self.pal_rect.x + i * cw + 4,
                            self.pal_rect.y + 4, cw - 8, PAL_H - 8)
            pygame.draw.rect(surface, col, r, border_radius=8)
            selected = (self.sel_color == col)
            bc = (255, 255, 255) if selected else (70, 70, 80)
            bw = 4 if selected else 1
            pygame.draw.rect(surface, bc, r, bw, border_radius=8)
            # Draw a little checkmark indicator if selected
            if selected:
                ix = r.right - 14
                iy = r.top + 6
                pygame.draw.polygon(surface, (255, 255, 255),
                                    [(ix, iy+6), (ix+4, iy+10), (ix+10, iy)])
            lbl = self.lbl_f.render(name, True, (0, 0, 0))
            surface.blit(lbl, lbl.get_rect(center=r.center))

    def _draw_hud(self, surface):
        # Left: score
        s = self.hud_f.render(f"Score: {self.score}", True, constants.COLORS["TEXT"])
        surface.blit(s, (CANVAS_X, CANVAS_Y - 32))

        # Centre: progress
        painted = sum(1 for t in self.tokens if t["color"] is not None)
        correct = sum(1 for t in self.tokens if t["color"] == t["cc"])
        p = self.hud_f.render(
            f"Painted {painted}/{len(self.tokens)}   Correct {correct}/{len(self.tokens)}",
            True, constants.COLORS["SECONDARY"])
        surface.blit(p, p.get_rect(center=(CX, CANVAS_Y - 18)))

        # Right: timer
        tc = constants.COLORS["ACCENT"] if self.time_left > 15 else (255, 80, 80)
        ts = self.hud_f.render(f"Time: {int(self.time_left)}s", True, tc)
        surface.blit(ts, (CANVAS_X + CANVAS_W - ts.get_width(), CANVAS_Y - 32))

        # Selected colour indicator above palette
        if self.sel_color:
            sw = pygame.Rect(CANVAS_X + CANVAS_W - 130, PAL_Y - 34, 26, 26)
            pygame.draw.rect(surface, self.sel_color, sw, border_radius=5)
            pygame.draw.rect(surface, (200, 200, 200), sw, 2, border_radius=5)
            name = next((n for n, c in self.palette if c == self.sel_color), "")
            ns = self.hud_f.render(name, True, constants.COLORS["TEXT"])
            surface.blit(ns, (sw.left - ns.get_width() - 6, sw.top + 3))

    def _draw_buttons(self, surface):
        self.back_btn.draw(surface)
        if self.show_win:
            self.next_btn.draw(surface)
            self.cont_btn.draw(surface)
            self.retry_btn.draw(surface)
        elif self.time_up:
            self.retry_btn.draw(surface)
        else:
            self.check_btn.draw(surface)
            self.retry_btn.draw(surface)

    def _draw_win(self, surface):
        veil = pygame.Surface((SCW, SCH), pygame.SRCALPHA)
        veil.fill((0, 0, 0, 155))
        surface.blit(veil, (0, 0))
        pw, ph = 600, 340
        pr = pygame.Rect(CX - pw // 2, CY - ph // 2 - 40, pw, ph)
        pygame.draw.rect(surface, (24, 24, 44), pr, border_radius=20)
        pygame.draw.rect(surface, constants.COLORS["ACCENT"], pr, 4, border_radius=20)
        cx = pr.centerx; y = pr.top + 36
        t = self.big_f.render("LEVEL COMPLETE!", True, (90, 255, 120))
        surface.blit(t, t.get_rect(center=(cx, y))); y += 54
        bonus = max(0, int(self.time_left)) * 2
        for line in [
            f"All syntax colours correct!",
            f"Time bonus: +{bonus}  Level bonus: +{100 * self.level}",
            f"Total Score: {self.score}",
        ]:
            ls = self.msg_f.render(line, True, (220, 220, 200))
            surface.blit(ls, ls.get_rect(center=(cx, y))); y += 38
        box = pygame.Rect(pr.left + 36, y + 8, pw - 72, 40)
        pygame.draw.rect(surface, (16, 16, 32), box, border_radius=7)
        cs = self.inst_f.render(self.code, True, (170, 190, 255))
        surface.blit(cs, cs.get_rect(center=box.center))

    def _draw_timeup(self, surface):
        veil = pygame.Surface((SCW, SCH), pygame.SRCALPHA)
        veil.fill((0, 0, 0, 145))
        surface.blit(veil, (0, 0))
        pw, ph = 480, 220
        pr = pygame.Rect(CX - pw // 2, CY - ph // 2 - 30, pw, ph)
        pygame.draw.rect(surface, (44, 18, 18), pr, border_radius=18)
        pygame.draw.rect(surface, (210, 55, 55), pr, 4, border_radius=18)
        cx = pr.centerx; y = pr.top + 40
        t = self.big_f.render("TIME'S UP!", True, (255, 70, 70))
        surface.blit(t, t.get_rect(center=(cx, y))); y += 56
        s = self.msg_f.render(f"Score: {self.score}", True, (220, 220, 200))
        surface.blit(s, s.get_rect(center=(cx, y))); y += 40
        h = self.inst_f.render("Click RETRY LEVEL to try again", True, (170, 170, 210))
        surface.blit(h, h.get_rect(center=(cx, y)))

    def _draw_grid(self, surface):
        col = (44, 44, 62)
        for x in range(0, SCW, 40):
            pygame.draw.line(surface, col, (x, 0), (x, SCH))
        for y in range(0, SCH, 40):
            pygame.draw.line(surface, col, (0, y), (SCW, y))
