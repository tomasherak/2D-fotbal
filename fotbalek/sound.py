import math
from pathlib import Path
import pygame

try:
    pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
    SOUND_ENABLED = True
except pygame.error:
    SOUND_ENABLED = False

BASE_DIR = Path(__file__).resolve().parent

GOAL_CLIP_START_SEC = 0.0     # od kolikáté sekundy začít úsek znělky
GOAL_CLIP_DURATION_SEC = 4.0  # jak dlouho má úsek hrát (v sekundách)

GOAL_SOUND_FILES = [
    BASE_DIR / "y que fue.mp3",
    BASE_DIR / "y que fue.wav",
    BASE_DIR / "y que fue.ogg",
    BASE_DIR / "y que fue",
    BASE_DIR / "goal.mp3",
    BASE_DIR / "goal.wav",
    BASE_DIR / "goal.ogg",
]


def _make_soft_note(freq_start, freq_end, duration, volume=0.14, attack=0.02, release=0.06, vibrato=0.0):
    """Jemný tón složený ze základního tónu a tiché harmonické, bez ostrého praskání."""
    if not SOUND_ENABLED:
        return None

    sample_rate = 22050
    n_samples = max(1, int(sample_rate * duration))
    buf = bytearray(n_samples * 2)
    phase = 0.0
    harm_phase = 0.0

    attack_samples = max(1, int(sample_rate * attack))
    release_samples = max(1, int(sample_rate * release))

    for i in range(n_samples):
        t = i / max(1, n_samples - 1)
        base_freq = freq_start + (freq_end - freq_start) * (t ** 0.75)
        if vibrato > 0.0:
            base_freq += math.sin(2.0 * math.pi * 5.5 * (i / sample_rate)) * vibrato

        phase += 2.0 * math.pi * base_freq / sample_rate
        harm_phase += 2.0 * math.pi * (base_freq * 2.0) / sample_rate

        val = 0.85 * math.sin(phase) + 0.15 * math.sin(harm_phase)

        env_in = min(1.0, i / attack_samples)
        env_out = min(1.0, (n_samples - i) / release_samples)
        env = env_in * env_out

        sample = int(max(-32767, min(32767, val * volume * env * 32767)))
        buf[2 * i : 2 * i + 2] = sample.to_bytes(2, byteorder="little", signed=True)

    return pygame.mixer.Sound(buffer=bytes(buf))


def _combine_notes(notes):
    if not SOUND_ENABLED:
        return None

    combined = bytearray()
    for snd in notes:
        if snd is not None:
            combined.extend(snd.get_raw())

    if not combined:
        return None
    return pygame.mixer.Sound(buffer=bytes(combined))


def _build_goal_song():
    """Záložní jemná gólová melodie, pokud není nalezen vlastní soubor."""
    melody = [
        (523.25, 0.14, 0.15),
        (659.25, 0.14, 0.15),
        (783.99, 0.14, 0.16),
        (1046.50, 0.28, 0.18),
        (880.00, 0.14, 0.15),
        (987.77, 0.14, 0.15),
        (1046.50, 0.36, 0.18),
        (783.99, 0.14, 0.15),
        (880.00, 0.14, 0.15),
        (987.77, 0.14, 0.15),
        (1174.66, 0.22, 0.17),
        (1046.50, 0.45, 0.19),
    ]
    parts = [
        _make_soft_note(f, f * 1.01, dur, vol, attack=0.015, release=0.05, vibrato=2.0)
        for f, dur, vol in melody
    ]
    return _combine_notes(parts)


class SoundFX:
    def __init__(self):
        self.muted = False

        self.select = _make_soft_note(440, 554, 0.06, 0.09, attack=0.008, release=0.03)
        self.start = _combine_notes([
            _make_soft_note(440, 440, 0.11, 0.12, attack=0.015, release=0.04),
            _make_soft_note(554.37, 554.37, 0.11, 0.12, attack=0.015, release=0.04),
            _make_soft_note(659.25, 783.99, 0.22, 0.14, attack=0.015, release=0.08),
        ])
        self.kick = _make_soft_note(190, 85, 0.11, 0.16, attack=0.006, release=0.05)
        self.powershot = _combine_notes([
            _make_soft_note(150, 65, 0.14, 0.20, attack=0.006, release=0.06),
            _make_soft_note(440, 660, 0.14, 0.12, attack=0.01, release=0.06),
        ])
        self.post = _make_soft_note(740, 620, 0.12, 0.14, attack=0.005, release=0.07)
        self.goal = self._load_custom_goal() or _build_goal_song()
        self.game_over = _combine_notes([
            _make_soft_note(659.25, 659.25, 0.18, 0.13, attack=0.02, release=0.06),
            _make_soft_note(587.33, 587.33, 0.18, 0.13, attack=0.02, release=0.06),
            _make_soft_note(523.25, 493.88, 0.38, 0.14, attack=0.02, release=0.14),
        ])

    def _clip_sound(self, sound, start_sec, duration_sec):
        if not SOUND_ENABLED or sound is None:
            return sound

        raw = sound.get_raw()
        if not raw:
            return sound

        mixer_info = pygame.mixer.get_init()
        if not mixer_info:
            return sound

        freq, size, channels = mixer_info
        bytes_per_sample = max(1, abs(size) // 8)
        frame_size = max(1, bytes_per_sample * max(1, channels))

        start_frame = max(0, int(start_sec * freq))
        clip_frames = max(1, int(duration_sec * freq))
        total_frames = len(raw) // frame_size

        if start_frame >= total_frames:
            return sound

        end_frame = min(total_frames, start_frame + clip_frames)
        actual_frames = max(1, end_frame - start_frame)

        start_byte = start_frame * frame_size
        end_byte = end_frame * frame_size
        clipped = bytearray(raw[start_byte:end_byte])

        if abs(size) == 16 and bytes_per_sample == 2:
            fade_in_frames = min(actual_frames, max(1, int(0.05 * freq)))
            fade_out_frames = min(actual_frames, max(1, int(0.30 * freq)))
            total_samples = len(clipped) // 2

            for s_idx in range(total_samples):
                frame_idx = s_idx // max(1, channels)
                factor = 1.0
                if frame_idx < fade_in_frames:
                    factor *= frame_idx / fade_in_frames
                if frame_idx > actual_frames - fade_out_frames:
                    rem = max(0, actual_frames - frame_idx)
                    factor *= rem / fade_out_frames

                val = int.from_bytes(clipped[2 * s_idx : 2 * s_idx + 2], byteorder="little", signed=True)
                new_val = int(max(-32767, min(32767, val * factor)))
                clipped[2 * s_idx : 2 * s_idx + 2] = new_val.to_bytes(2, byteorder="little", signed=True)

        return pygame.mixer.Sound(buffer=bytes(clipped))

    def _load_custom_goal(self):
        if not SOUND_ENABLED:
            return None
        for path in GOAL_SOUND_FILES:
            if path.exists():
                try:
                    snd = pygame.mixer.Sound(str(path))
                    return self._clip_sound(snd, GOAL_CLIP_START_SEC, GOAL_CLIP_DURATION_SEC)
                except pygame.error:
                    continue
        return None

    def toggle_mute(self):
        self.muted = not self.muted
        if self.muted and SOUND_ENABLED:
            pygame.mixer.stop()

    def stop_goal_song(self):
        if SOUND_ENABLED and self.goal is not None:
            self.goal.stop()

    def play(self, name):
        if self.muted or not SOUND_ENABLED:
            return
        snd = getattr(self, name, None)
        if snd is not None:
            if name == "goal":
                pygame.mixer.stop()
            snd.play()


SFX = SoundFX()