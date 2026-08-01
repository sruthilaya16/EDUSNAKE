"""
AudioManager — procedural sound effects + background chiptune.
No audio files needed. Everything generated from math.
Usage:
    AudioManager.init()          # once, after pygame.init()
    AudioManager.start_music()   # start background music
    AudioManager.update_music()  # call every frame in main loop
    AudioManager.play("eat")     # play a one-shot SFX
    AudioManager.apply_settings(settings_dict)
"""

import pygame
import math
import struct
import array

RATE     = 22050
MAX_SAMP = 32767


# ── low-level sample builders ─────────────────────────────────────────────────

def _buf(samples):
    """Convert list of floats [-1,1] → pygame.mixer.Sound."""
    arr = array.array("h")
    for s in samples:
        arr.append(int(max(-1.0, min(1.0, s)) * MAX_SAMP))
    return pygame.mixer.Sound(buffer=arr)


def _sine(freq, dur, vol=0.55, atk=0.01, rel=0.06):
    n   = int(RATE * dur)
    a   = int(RATE * atk)
    r   = int(RATE * rel)
    out = []
    for i in range(n):
        env = (i / a) if i < a else (((n - i) / r) if i > n - r else 1.0)
        out.append(vol * env * math.sin(2 * math.pi * freq * i / RATE))
    return out


def _square(freq, dur, vol=0.35, rel=0.05):
    n   = int(RATE * dur)
    r   = int(RATE * rel)
    out = []
    for i in range(n):
        env = ((n - i) / r) if i > n - r else 1.0
        v   = 1.0 if math.sin(2 * math.pi * freq * i / RATE) >= 0 else -1.0
        out.append(vol * env * v)
    return out


def _noise(dur, vol=0.25, rel=0.08):
    import random
    n   = int(RATE * dur)
    r   = int(RATE * rel)
    out = []
    for i in range(n):
        env = ((n - i) / r) if i > n - r else 1.0
        out.append(vol * env * (random.random() * 2 - 1))
    return out


def _sweep(f0, f1, dur, vol=0.50, rel=0.05):
    n   = int(RATE * dur)
    r   = int(RATE * rel)
    phase = 0.0
    out   = []
    for i in range(n):
        env   = ((n - i) / r) if i > n - r else 1.0
        freq  = f0 + (f1 - f0) * (i / n)
        phase += 2 * math.pi * freq / RATE
        out.append(vol * env * math.sin(phase))
    return out


def _mix(*tracks):
    length = max(len(t) for t in tracks)
    out    = [0.0] * length
    for t in tracks:
        for i, s in enumerate(t):
            out[i] += s
    peak = max(abs(s) for s in out) or 1.0
    return [s / peak * 0.9 for s in out]


# ── AudioManager ─────────────────────────────────────────────────────────────

class AudioManager:
    _ready         = False
    _sounds        = {}
    _music_notes   = []
    _note_idx      = 0
    _note_deadline = 0
    _music_playing = False
    _music_ch      = None
    _muted         = False
    _mv            = 0.50   # music volume
    _sv            = 0.70   # sfx volume

    # ── init ──────────────────────────────────────────────────────────────────
    @classmethod
    def init(cls):
        try:
            pygame.mixer.pre_init(RATE, -16, 1, 512)
            pygame.mixer.init()
            pygame.mixer.set_num_channels(16)
            cls._build_sfx()
            cls._build_music()
            cls._music_ch = pygame.mixer.Channel(15)
            cls._ready    = True
            print("[Audio] Ready")
        except Exception as e:
            print(f"[Audio] Init failed — {e}")
            cls._ready = False

    # ── build SFX ─────────────────────────────────────────────────────────────
    @classmethod
    def _build_sfx(cls):
        S = lambda samples: _buf(samples)

        # ── snake / classic ──
        cls._sounds["eat"]      = S(_sweep(280, 560, 0.10, 0.50))
        cls._sounds["bonus"]    = S(_mix(_sweep(400, 900, 0.14, 0.40),
                                         _sine(1200, 0.10, 0.20)))
        cls._sounds["die"]      = S(_mix(_sweep(440, 60, 0.38, 0.45),
                                         _noise(0.38, 0.20)))
        cls._sounds["grow"]     = S(_sweep(200, 400, 0.07, 0.35))

        # ── bug hunter ──
        cls._sounds["correct"]  = S(_mix(_sine(660, 0.07, 0.45),
                                         _sine(880, 0.07, 0.25)))
        cls._sounds["wrong"]    = S(_mix(_square(180, 0.14, 0.32),
                                         _noise(0.10, 0.12)))
        cls._sounds["bug_fixed"]= S(_mix(_sine(523, 0.10, 0.35),
                                         _sine(659, 0.10, 0.28),
                                         _sine(784, 0.16, 0.40)))

        # ── word wizard ──
        cls._sounds["letter"]   = S(_sine(520, 0.06, 0.40))
        cls._sounds["word_ok"]  = S(_mix(_sine(523, 0.09, 0.35),
                                         _sine(784, 0.12, 0.30),
                                         _sine(1047, 0.16, 0.38)))
        cls._sounds["word_bad"] = S(_mix(_square(200, 0.10, 0.28),
                                         _noise(0.08, 0.10)))

        # ── syntax painter ──
        cls._sounds["paint"]    = S(_sweep(440, 660, 0.06, 0.38))
        cls._sounds["check_ok"] = S(_mix(_sine(659, 0.09, 0.35),
                                         _sine(880, 0.12, 0.28),
                                         _sine(1046, 0.16, 0.40)))
        cls._sounds["check_bad"]= S(_mix(_square(220, 0.12, 0.30),
                                         _noise(0.10, 0.12)))

        # ── UI ──
        cls._sounds["click"]    = S(_sine(480, 0.04, 0.28, atk=0.003, rel=0.015))
        cls._sounds["start"]    = S(_mix(_sine(392, 0.09, 0.35),
                                         _sine(523, 0.09, 0.28),
                                         _sine(659, 0.14, 0.38)))
        cls._sounds["save"]     = S(_mix(_sine(660, 0.07, 0.28),
                                         _sine(880, 0.09, 0.22),
                                         _sine(1100, 0.12, 0.28)))
        cls._sounds["level_up"] = S(_mix(_sine(523, 0.10, 0.38),
                                         _sine(659, 0.10, 0.30),
                                         _sine(784, 0.10, 0.24),
                                         _sine(1047, 0.18, 0.40)))

    # ── build music sequence ───────────────────────────────────────────────────
    @classmethod
    def _build_music(cls):
        melody = [
            # (freq, seconds)
            (392, 0.18), (440, 0.18), (494, 0.18), (523, 0.36),
            (494, 0.18), (440, 0.18), (392, 0.36),
            (330, 0.18), (370, 0.18), (392, 0.18), (440, 0.36),
            (392, 0.18), (370, 0.18), (330, 0.36),
            (294, 0.18), (330, 0.18), (370, 0.18), (392, 0.36),
            (370, 0.18), (330, 0.18), (294, 0.54),
            (262, 0.18), (294, 0.18), (330, 0.18), (392, 0.54),
        ]
        cls._music_notes = []
        for freq, dur in melody:
            s = _buf(_mix(
                _sine(freq,     dur * 0.92, 0.18),
                _sine(freq * 2, dur * 0.80, 0.07),
            ))
            s.set_volume(cls._mv * 0.50)
            cls._music_notes.append((s, int(dur * 1000)))
        cls._note_idx      = 0
        cls._note_deadline = 0

    # ── public API ────────────────────────────────────────────────────────────

    @classmethod
    def play(cls, name: str):
        """Play a named SFX. Silently ignored if audio not ready or muted."""
        if not cls._ready or cls._muted:
            return
        snd = cls._sounds.get(name)
        if snd is None:
            return
        snd.set_volume(cls._sv)
        # find a free channel (avoid channel 15 = music)
        ch = pygame.mixer.find_channel()
        if ch and ch != cls._music_ch:
            ch.play(snd)
        else:
            snd.play()

    @classmethod
    def update_music(cls):
        """Advance the chiptune — call once per frame."""
        if not cls._ready or cls._muted or not cls._music_playing:
            return
        now = pygame.time.get_ticks()
        if now >= cls._note_deadline:
            snd, dur_ms = cls._music_notes[cls._note_idx]
            snd.set_volume(cls._mv * 0.50)
            if cls._music_ch:
                cls._music_ch.play(snd)
            cls._note_deadline = now + dur_ms
            cls._note_idx = (cls._note_idx + 1) % len(cls._music_notes)

    @classmethod
    def start_music(cls):
        if cls._ready:
            cls._music_playing  = True
            cls._note_deadline  = 0

    @classmethod
    def stop_music(cls):
        cls._music_playing = False
        if cls._ready and cls._music_ch:
            cls._music_ch.stop()

    @classmethod
    def set_music_volume(cls, v: float):
        cls._mv = max(0.0, min(1.0, v))

    @classmethod
    def set_sfx_volume(cls, v: float):
        cls._sv = max(0.0, min(1.0, v))

    @classmethod
    def set_mute(cls, m: bool):
        cls._muted = m
        if m:
            cls.stop_music()
        elif cls._ready:
            cls.start_music()

    @classmethod
    def apply_settings(cls, s: dict):
        cls.set_music_volume(s.get("music_volume", 0.5))
        cls.set_sfx_volume(s.get("sound_effects_volume", 0.7))
        muted = s.get("mute", False)
        cls.set_mute(muted)
        if not muted and not cls._music_playing and cls._ready:
            cls.start_music()
