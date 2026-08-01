"""
How To Play — full instructions + inline SVG-style diagrams for all 4 modes.
Tabs: Classic Snake | Bug Hunter | Word Wizard | Syntax Painter
"""

import pygame
import math
import constants
from game.ui.button import Button

C   = constants.COLORS
SCW = constants.SCREEN_WIDTH
SCH = constants.SCREEN_HEIGHT
CX  = constants.CENTER_X
CY  = constants.CENTER_Y

TABS = [
    ("classic", "Classic Snake"),
    ("bug",     "Bug Hunter"),
    ("word",    "Word Wizard"),
    ("syntax",  "Syntax Painter"),
]


class HowToPlay:
    def __init__(self, screen_manager):
        self.screen_manager = screen_manager
        self.active = "classic"
        self.tick   = 0

        self.t_title = pygame.font.SysFont("Arial", 44, bold=True)
        self.t_tab   = pygame.font.SysFont("Arial", 20, bold=True)
        self.t_head  = pygame.font.SysFont("Arial", 24, bold=True)
        self.t_body  = pygame.font.SysFont("Arial", 19)
        self.t_small = pygame.font.SysFont("Arial", 16)
        self.t_code  = pygame.font.SysFont("Consolas", 18, bold=True)
        self.t_key   = pygame.font.SysFont("Arial", 17, bold=True)

        self._build_tabs()
        self.back_btn = Button(28, 16, 140, 42, "< BACK",
                               lambda: screen_manager.go_back(), font_size=22)

    # ── tabs ──────────────────────────────────────────────────────────────────
    def _build_tabs(self):
        self.tab_btns = []
        tw, th, gap = 188, 40, 8
        total = len(TABS) * tw + (len(TABS) - 1) * gap
        sx = CX - total // 2
        for i, (tid, lbl) in enumerate(TABS):
            btn = Button(sx + i * (tw + gap), 84, tw, th, lbl,
                         lambda t=tid: setattr(self, "active", t), font_size=20)
            self.tab_btns.append((btn, tid))

    # ── lifecycle ─────────────────────────────────────────────────────────────
    def handle_event(self, event):
        self.back_btn.handle_event(event)
        for btn, _ in self.tab_btns:
            btn.handle_event(event)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.screen_manager.go_back()

    def update(self):
        self.tick += 1
        self.back_btn.update()
        for btn, _ in self.tab_btns:
            btn.update()

    def draw(self, surface):
        # Title bar
        t = self.t_title.render("HOW TO PLAY", True, C["PRIMARY"])
        surface.blit(t, t.get_rect(center=(CX, 44)))

        # Tabs
        for btn, tid in self.tab_btns:
            if tid == self.active:
                g = btn.rect.inflate(6, 6)
                pygame.draw.rect(surface, C["ACCENT"], g, 3, border_radius=12)
            btn.draw(surface)

        # Content panel
        panel = pygame.Rect(36, 138, SCW - 72, 530)
        pygame.draw.rect(surface, C["PANEL"], panel, border_radius=14)
        pygame.draw.rect(surface, C["BORDER"], panel, 2, border_radius=14)

        {
            "classic": self._classic,
            "bug":     self._bug,
            "word":    self._word,
            "syntax":  self._syntax,
        }[self.active](surface, panel)

        self.back_btn.draw(surface)

    # ── shared helpers ────────────────────────────────────────────────────────
    def _head(self, sf, txt, x, y, col=None):
        s = self.t_head.render(txt, True, col or C["SECONDARY"])
        sf.blit(s, (x, y))
        return y + 30

    def _line(self, sf, txt, x, y, col=None, indent=0):
        s = self.t_body.render(txt, True, col or C["TEXT"])
        sf.blit(s, (x + indent, y))
        return y + 24

    def _key(self, sf, label, x, y):
        w = max(34, self.t_key.size(label)[0] + 14)
        r = pygame.Rect(x, y, w, 26)
        pygame.draw.rect(sf, (65, 65, 95), r, border_radius=5)
        pygame.draw.rect(sf, (140, 140, 200), r, 2, border_radius=5)
        ks = self.t_key.render(label, True, (220, 220, 255))
        sf.blit(ks, ks.get_rect(center=r.center))
        return r

    def _box(self, sf, txt, x, y, w, h, bg, border, text_col=(220, 220, 200)):
        r = pygame.Rect(x, y, w, h)
        pygame.draw.rect(sf, bg, r, border_radius=7)
        pygame.draw.rect(sf, border, r, 2, border_radius=7)
        ts = self.t_code.render(txt, True, text_col)
        sf.blit(ts, ts.get_rect(center=r.center))
        return r

    def _arrow(self, sf, x1, y, x2):
        pygame.draw.line(sf, C["BORDER"], (x1, y), (x2 - 8, y), 2)
        pygame.draw.polygon(sf, C["BORDER"],
                            [(x2 - 8, y - 5), (x2 - 8, y + 5), (x2, y)])

    # ── ① Classic Snake ───────────────────────────────────────────────────────
    def _classic(self, sf, panel):
        lx = panel.left + 24
        y  = panel.top  + 16

        y = self._head(sf, "Objective", lx, y)
        y = self._line(sf, "Guide the snake to eat food pellets. Grow longer. Don't hit walls or yourself!", lx, y)
        y = self._line(sf, "Eat 3 pellets in a row to spawn a golden BONUS star worth 50 extra points.", lx, y, C["SECONDARY"])
        y += 8

        # ── animated snake diagram ──
        dr = pygame.Rect(lx, y, 700, 120)
        pygame.draw.rect(sf, (18, 18, 32), dr, border_radius=10)
        pygame.draw.rect(sf, C["BORDER"], dr, 2, border_radius=10)

        cs = 16
        # snake body: 9 segments moving right with sine wobble
        n_seg = 9
        hx = dr.left + 30 + (self.tick % 200)
        hy = dr.centery
        for i in range(n_seg - 1, -1, -1):
            bx = hx - i * cs
            by = hy + int(math.sin((self.tick * 0.14) - i * 0.5) * 14)
            seg_r = pygame.Rect(bx - cs // 2, by - cs // 2, cs - 1, cs - 1)
            if dr.contains(seg_r):
                if i == 0:   col = C["PRIMARY"]
                elif i == n_seg - 1: col = C["SECONDARY"]
                else:        col = C["ACCENT"]
                pygame.draw.rect(sf, col, seg_r, border_radius=4)

        # Food pellet (red circle, fixed)
        fx, fy = dr.left + 560, dr.centery + 10
        pygame.draw.circle(sf, (210, 50, 50), (fx, fy), 10)
        pygame.draw.circle(sf, (255, 120, 120), (fx, fy), 10, 2)
        fl = self.t_small.render("Food +10", True, (210, 100, 100))
        sf.blit(fl, fl.get_rect(center=(fx, fy + 18)))

        # Bonus star (flashing)
        bx2, by2 = dr.left + 620, dr.top + 28
        if (self.tick // 30) % 2 == 0:
            pygame.draw.circle(sf, (255, 215, 0), (bx2, by2), 10)
        else:
            pygame.draw.circle(sf, (180, 150, 0), (bx2, by2), 10)
        bs = self.t_small.render("Bonus +50", True, (255, 215, 0))
        sf.blit(bs, bs.get_rect(center=(bx2, by2 + 18)))

        # Labels
        sf.blit(self.t_small.render("Head", True, C["PRIMARY"]),
                (hx - 10, dr.bottom - 22))
        sf.blit(self.t_small.render("Body", True, C["ACCENT"]),
                (hx - 3 * cs - 10, dr.bottom - 22))

        y += 130
        y = self._head(sf, "Controls", lx, y)
        keys = [("W / ↑", "Up"), ("S / ↓", "Down"), ("A / ←", "Left"), ("D / →", "Right"), ("ESC", "Quit")]
        kx = lx
        for k, d in keys:
            kb = self._key(sf, k, kx, y)
            ds = self.t_small.render(d, True, C["BORDER"])
            sf.blit(ds, ds.get_rect(center=(kb.centerx, kb.bottom + 10)))
            kx += kb.width + 30
        y += 50

        y = self._head(sf, "Scoring", lx, y)
        for item, val, col in [
            ("Food pellet eaten",  "+10 pts",   C["ACCENT"]),
            ("Bonus star eaten",   "+50 pts",   (255, 215, 0)),
            ("Hit wall or self",   "Game Over", (220, 60, 60)),
        ]:
            sf.blit(self.t_body.render(f"  {item}", True, C["TEXT"]), (lx, y))
            sf.blit(self.t_body.render(val, True, col), (lx + 280, y))
            y += 24

    # ── ② Bug Hunter ─────────────────────────────────────────────────────────
    def _bug(self, sf, panel):
        lx = panel.left + 24
        y  = panel.top  + 16

        y = self._head(sf, "Objective", lx, y)
        y = self._line(sf, "Each level shows a BUGGY Python line. Collect the correct fix-tokens with your snake.", lx, y)
        y = self._line(sf, "3 wrong tokens = Game Over. Fixing a bug grows your snake and scores points!", lx, y)
        y += 8

        # ── fix flow diagram ──
        dr = pygame.Rect(lx, y, 700, 110)
        pygame.draw.rect(sf, (18, 18, 32), dr, border_radius=10)
        pygame.draw.rect(sf, C["BORDER"], dr, 2, border_radius=10)

        # Buggy code box
        bc = self._box(sf, 'print "Hello"',
                       dr.left + 10, dr.centery - 20, 160, 36,
                       (55, 18, 18), (200, 55, 55), (255, 170, 170))
        sf.blit(self.t_small.render("Buggy code", True, (200, 80, 80)),
                (bc.left, bc.bottom + 4))

        self._arrow(sf, bc.right + 4, dr.centery, bc.right + 40)

        # Tokens to collect
        tx = bc.right + 48
        for lbl, is_ok in [("(", True), (")", True), ("x", False)]:
            col = (70, 180, 255) if is_ok else (220, 60, 60)
            tr = pygame.Rect(tx, dr.centery - 17, 36, 34)
            pygame.draw.rect(sf, col, tr, border_radius=5)
            pygame.draw.rect(sf, (220, 220, 240), tr, 2, border_radius=5)
            sf.blit(self.t_code.render(lbl, True, (0, 0, 0)),
                    self.t_code.render(lbl, True, (0, 0, 0)).get_rect(center=tr.center))
            tx += 46
        sf.blit(self.t_small.render("Collect correct tokens", True, C["BORDER"]),
                (bc.right + 48, dr.centery + 22))
        sf.blit(self.t_small.render("(avoid red!)", True, (220, 80, 80)),
                (bc.right + 48, dr.centery + 36))

        self._arrow(sf, tx + 4, dr.centery, tx + 40)

        # Fixed code box
        fc = self._box(sf, 'print("Hello")',
                       tx + 48, dr.centery - 20, 160, 36,
                       (18, 55, 18), (55, 200, 55), (170, 255, 170))
        sf.blit(self.t_small.render("Fixed!", True, C["ACCENT"]),
                (fc.left + 40, fc.bottom + 4))

        y += 120
        y = self._head(sf, "Controls", lx, y)
        kx = lx
        for k, d in [("W/A/S/D", "Steer"), ("Arrow Keys", "Also steer"), ("ESC", "Quit to menu")]:
            kb = self._key(sf, k, kx, y)
            sf.blit(self.t_small.render(d, True, C["BORDER"]),
                    (kx, kb.bottom + 6))
            kx += kb.width + 40
        y += 50

        y = self._head(sf, "Rules", lx, y)
        for rule, eff, col in [
            ("Correct token collected",    "+20 pts — snake grows",             C["ACCENT"]),
            ("Wrong token collected",      "-10 pts — (3 strikes = Game Over)", (220, 80, 80)),
            ("All tokens for a bug fixed", f"+bonus pts — next bug appears",    C["SECONDARY"]),
            ("Hit wall or self",           "Game Over",                         (220, 60, 60)),
        ]:
            sf.blit(self.t_body.render(f"  {rule}", True, C["TEXT"]), (lx, y))
            sf.blit(self.t_body.render(eff, True, col), (lx + 320, y))
            y += 24

    # ── ③ Word Wizard ─────────────────────────────────────────────────────────
    def _word(self, sf, panel):
        lx = panel.left + 24
        y  = panel.top  + 16

        y = self._head(sf, "Objective", lx, y)
        y = self._line(sf, "Guide the snake through LETTER checkpoints to collect them, then unscramble the word.", lx, y)
        y = self._line(sf, "Complete 5 words per level — 4 levels total. Max 3 wrong attempts per word.", lx, y)
        y += 8

        # ── collect + unscramble diagram ──
        dr = pygame.Rect(lx, y, 700, 110)
        pygame.draw.rect(sf, (18, 18, 32), dr, border_radius=10)
        pygame.draw.rect(sf, C["BORDER"], dr, 2, border_radius=10)

        # Scrambled letter tiles on "grid"
        letters = list("FUNCTION")
        progress = min(len(letters), (self.tick // 25) % (len(letters) + 1))
        gx = dr.left + 10
        gy = dr.centery - 17
        for i, ltr in enumerate(letters):
            collected = (i < progress)
            bg  = C["ACCENT"] if collected else (50, 50, 70)
            tc  = (0, 0, 0)   if collected else (180, 180, 200)
            lr  = pygame.Rect(gx + i * 36, gy, 32, 32)
            pygame.draw.rect(sf, bg, lr, border_radius=5)
            pygame.draw.rect(sf, (150, 150, 200), lr, 2, border_radius=5)
            sf.blit(self.t_code.render(ltr, True, tc),
                    self.t_code.render(ltr, True, tc).get_rect(center=lr.center))
        sf.blit(self.t_small.render("Collect letters", True, C["BORDER"]),
                (gx, gy + 36))

        ax = gx + len(letters) * 36 + 8
        self._arrow(sf, ax, dr.centery, ax + 36)

        # Answer boxes — correct order
        answer = "FUNCTION"
        bx2 = ax + 44
        for i, c in enumerate(answer[:6]):
            ar = pygame.Rect(bx2 + i * 34, dr.top + 18, 30, 30)
            pygame.draw.rect(sf, (25, 55, 25), ar, border_radius=5)
            pygame.draw.rect(sf, C["ACCENT"], ar, 2, border_radius=5)
            sf.blit(self.t_code.render(c, True, (170, 255, 170)),
                    self.t_code.render(c, True, (170, 255, 170)).get_rect(center=ar.center))
        sf.blit(self.t_small.render("Unscramble!", True, C["ACCENT"]),
                (bx2, dr.top + 54))

        y += 120
        y = self._head(sf, "How the puzzle works", lx, y)
        y = self._line(sf, "After collecting all letters, buttons appear — click them in the correct order.", lx, y)
        y = self._line(sf, "Use the on-screen hint if stuck. 3 wrong presses = word failed, new word given.", lx, y)
        y += 4

        y = self._head(sf, "Scoring", lx, y)
        for rule, eff, col in [
            ("Word solved correctly",  "+pts (scales with level)",  C["ACCENT"]),
            ("Wrong letter pressed",   "-1 attempt (3 max)",        (220, 80, 80)),
            ("Level complete (5 words)","Bonus + advance to level",  C["SECONDARY"]),
            ("Hit wall or self",        "Game Over",                  (220, 60, 60)),
        ]:
            sf.blit(self.t_body.render(f"  {rule}", True, C["TEXT"]), (lx, y))
            sf.blit(self.t_body.render(eff, True, col), (lx + 300, y))
            y += 24

    # ── ④ Syntax Painter ─────────────────────────────────────────────────────
    def _syntax(self, sf, panel):
        lx = panel.left + 24
        y  = panel.top  + 16

        y = self._head(sf, "Objective", lx, y)
        y = self._line(sf, "Paint each token in a Python code line with the CORRECT syntax colour.", lx, y)
        y = self._line(sf, "Select a colour from the palette, click tokens to paint, then press CHECK.", lx, y)
        y += 8

        # ── colour reference palette diagram ──
        palette = [
            ("Keyword",  (65, 105, 225), "for if while print"),
            ("String",   (255, 215,   0), '"text" \'text\''),
            ("Number",   (255, 140,   0), "42  3.14"),
            ("Variable", (34,  139,  34), "name  score"),
            ("Function", (138,  43, 226), "len()  range()"),
            ("Operator", (220,  20,  60), "+ - * / ="),
        ]
        pw_each = (SCW - 72 - 48) // len(palette)
        px = lx
        pr_y = y
        for name, col, example in palette:
            pr = pygame.Rect(px, pr_y, pw_each - 4, 50)
            pygame.draw.rect(sf, col, pr, border_radius=8)
            pygame.draw.rect(sf, (200, 200, 220), pr, 1, border_radius=8)
            ns = self.t_small.render(name, True, (0, 0, 0))
            sf.blit(ns, ns.get_rect(center=(pr.centerx, pr.centery - 7)))
            # shrink example text to fit
            ef = pygame.font.SysFont("Consolas", 13)
            es = ef.render(example, True, (0, 0, 0))
            if es.get_width() > pr.width - 4:
                ef2 = pygame.font.SysFont("Consolas", 11)
                es = ef2.render(example, True, (0, 0, 0))
            sf.blit(es, es.get_rect(center=(pr.centerx, pr.centery + 10)))
            px += pw_each

        y += 62

        # ── example annotated line ──
        y = self._head(sf, "Example  —  score = 100 + bonus", lx, y)
        ex_tokens = [
            ("score",  (34, 139,  34), "Variable"),
            ("=",      (220,  20,  60), "Operator"),
            ("100",    (255, 140,   0), "Number"),
            ("+",      (220,  20,  60), "Operator"),
            ("bonus",  (34, 139,  34), "Variable"),
        ]
        tx = lx
        for tok_txt, col, lbl in ex_tokens:
            tw = self.t_code.size(tok_txt)[0] + 20
            tr = pygame.Rect(tx, y, tw, 36)
            pygame.draw.rect(sf, col, tr, border_radius=6)
            pygame.draw.rect(sf, (200, 200, 220), tr, 2, border_radius=6)
            sf.blit(self.t_code.render(tok_txt, True, (0, 0, 0)),
                    self.t_code.render(tok_txt, True, (0, 0, 0)).get_rect(center=tr.center))
            ls = self.t_small.render(lbl, True, col)
            sf.blit(ls, ls.get_rect(center=(tr.centerx, tr.bottom + 10)))
            tx += tw + 12
        y += 58

        y = self._head(sf, "Step-by-step", lx, y)
        steps = [
            "1.  Click a colour swatch in the palette at the bottom of the screen.",
            "2.  Click any code token to paint it. You can repaint freely.",
            "3.  Press CHECK PAINTING when all tokens are coloured.",
            "4.  Wrong tokens flash red — repaint them and CHECK again.",
            "5.  All correct? Level complete! Score = 100 x level + time bonus.",
        ]
        for step in steps:
            y = self._line(sf, step, lx, y)
