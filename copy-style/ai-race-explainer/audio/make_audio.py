"""Original music + sound effects for the AI race example, synthesized from scratch.

Matches the reference's sound: a dark cinematic hip-hop beat around 90 BPM with deep
sub-bass, plus whooshes, impacts, glitches and digital blips placed on the edit.
Everything is generated here (no samples), so there are no copyright issues.

Usage: python3 make_audio.py out.wav
"""
import sys, wave, json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(HERE, "timing.json")))
SC = T["S"]

SR = 48000
DUR = T["DURATION"]
N = int(SR * DUR)
rng = np.random.default_rng(7)
BPM = 90
BEAT = 60 / BPM          # 0.667 s
STEP = BEAT / 4          # 16th note
BAR = BEAT * 4

music = np.zeros((2, N))
sfx = np.zeros((2, N))


def t_axis(dur):
    return np.arange(int(dur * SR)) / SR


def add(bus, start, sig, gain=1.0, pan=0.0):
    """Add mono (or stereo) signal at time `start` with equal-power pan."""
    i = int(start * SR)
    if i >= N:
        return
    if sig.ndim == 1:
        l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        sig = np.vstack([sig * l * 1.414, sig * r * 1.414])
    n = min(sig.shape[1], N - i)
    bus[:, i:i + n] += sig[:, :n] * gain


def onepole(x, cutoff):
    """Time-varying one-pole lowpass. cutoff: scalar or array (Hz)."""
    c = np.broadcast_to(np.asarray(cutoff, float), x.shape)
    a = 1 - np.exp(-2 * np.pi * c / SR)
    y = np.empty_like(x)
    s = 0.0
    for i in range(len(x)):
        s += a[i] * (x[i] - s)
        y[i] = s
    return y


def hp(x, cutoff):
    return x - onepole(x, cutoff)


def midi(n):
    return 440 * 2 ** ((n - 69) / 12)


# ---------------------------------------------------------------- instruments
def kick():
    t = t_axis(0.45)
    f = 45 + 110 * np.exp(-t / 0.03)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t / 0.18)
    click = rng.standard_normal(len(t)) * np.exp(-t / 0.003) * 0.3
    return np.tanh(1.6 * (body + click))


def sub808(freq, dur):
    t = t_axis(dur)
    f = freq * (1 + 0.6 * np.exp(-t / 0.02))
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = np.minimum(1, t / 0.005) * np.exp(-t / 1.1) * np.minimum(1, (dur - t) / 0.03)
    return np.tanh(2.2 * np.sin(ph)) * env * 0.55


def clap():
    t = t_axis(0.35)
    n = rng.standard_normal(len(t))
    n = hp(onepole(n, 3200), 900)
    env = np.zeros_like(t)
    for d in (0, 0.011, 0.022):
        env += (t >= d) * np.exp(-np.clip(t - d, 0, None) / 0.008) * 0.5
    env += (t >= 0.03) * np.exp(-np.clip(t - 0.03, 0, None) / 0.09)
    return n * env * 2.2


def hat(open_=False):
    t = t_axis(0.25 if open_ else 0.06)
    n = hp(rng.standard_normal(len(t)), 7000)
    return n * np.exp(-t / (0.08 if open_ else 0.018)) * 0.9


def pad_chord(notes, dur, bright):
    """Band-limited detuned saws with harmonic roll-off (cheap 'filter')."""
    t = t_axis(dur)
    out = np.zeros(len(t))
    for n in notes:
        for det in (-0.07, 0.0, 0.07):
            f0 = midi(n + det)
            for h in range(1, 14):
                fh = f0 * h
                if fh > 9000:
                    break
                w = (1 / h) * np.exp(-fh / bright)
                out += w * np.sin(2 * np.pi * fh * t + h * 0.7 + det)
    env = np.minimum(1, t / 0.35) * np.minimum(1, (dur - t) / 0.4)
    return out * env * 0.05


def bell(note, dur=1.4):
    t = t_axis(dur)
    f = midi(note)
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / 0.15)
    return s * np.exp(-t / 0.45) * np.minimum(1, t / 0.003) * 0.22


# ------------------------------------------------------------------ effects
def whoosh(dur=0.6, up=True, gain=1.0):
    t = t_axis(dur)
    k = t / dur
    shape = np.sin(np.pi * k) ** 2 if not up else k ** 2 * (1 - k) * 6.75
    cut = 400 + 6000 * (k if up else (1 - k))
    n = onepole(rng.standard_normal(len(t)), cut)
    n = hp(n, 250)
    return n * shape * 1.6 * gain


def riser(dur=0.8):
    t = t_axis(dur)
    k = t / dur
    n = onepole(rng.standard_normal(len(t)), 300 + 7000 * k ** 2)
    tone = np.sin(2 * np.pi * np.cumsum(200 + 900 * k ** 2) / SR) * 0.25
    return (n + tone) * k ** 2.5 * 1.1


def impact(gain=1.0):
    t = t_axis(1.8)
    f = 38 + 70 * np.exp(-t / 0.05)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.55)
    crack = onepole(rng.standard_normal(len(t)), 2500) * np.exp(-t / 0.05) * 0.7
    return np.tanh(1.8 * (boom + crack)) * gain


def glitch(dur=0.12):
    t = t_axis(dur)
    held = np.repeat(rng.uniform(-1, 1, int(len(t) / 240) + 1), 240)[:len(t)]
    sq = np.sign(np.sin(2 * np.pi * np.repeat(rng.uniform(200, 1800, int(len(t) / 600) + 1), 600)[:len(t)] * t))
    crushed = np.round((held * 0.6 + sq * 0.4) * 6) / 6
    return crushed * 0.5


def blip(freq=1400, dur=0.05, gain=0.25):
    t = t_axis(dur)
    return np.sin(2 * np.pi * freq * t) * np.exp(-t / (dur / 4)) * gain


def tick(gain=0.18):
    t = t_axis(0.02)
    n = hp(onepole(rng.standard_normal(len(t)), 4000), 1500)
    return n * np.exp(-t / 0.003) * gain


def reverb(x, secs=1.6, mix=0.25, seed=0):
    r = np.random.default_rng(seed)
    t = t_axis(secs)
    ir = r.standard_normal(len(t)) * np.exp(-t / (secs / 5))
    ir = onepole(ir, 5000)
    ir /= np.sqrt((ir ** 2).sum())
    L = len(x) + len(ir)
    nfft = 1 << (L - 1).bit_length()
    wet = np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(ir, nfft), nfft)[:len(x)]
    return x * (1 - mix) + wet * mix * 3


# ------------------------------------------------------------------- music
# Dark minor progression (A minor with a harmonic-minor E): Am | F | Dm | E
CHORDS = [[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]]
ROOTS = [33, 29, 26, 28]          # A1 F1 D1 E1 (MIDI)
MOTIF = [76, 72, 69, 71, 72, 69, 64, 67]   # quiet bell line, 8ths


def section(start, end, drums=True, bright=1800, bells=True, chord_offset=0):
    bars = int(np.ceil((end - start) / BAR))
    for b in range(bars):
        t0 = start + b * BAR
        ci = (b + chord_offset) % 4
        dur = min(BAR, end - t0)
        if dur <= 0.05:
            break
        add(music, t0, pad_chord(CHORDS[ci], dur + 0.4, bright), 1.0)
        if drums:
            for s in range(16):
                ts = t0 + s * STEP
                if ts >= end:
                    break
                if s in (0, 7, 10):
                    add(music, ts, kick(), 0.9)
                    nxt = min([x for x in (0, 7, 10, 16) if x > s]) * STEP + t0
                    add(music, ts, sub808(midi(ROOTS[ci]), max(0.12, min(nxt, end) - ts)), 1.0)
                if s in (4, 12):
                    add(music, ts, clap(), 0.45, pan=0.05)
                if s % 2 == 0:
                    add(music, ts, hat(open_=(s == 14)), 0.22 if s % 4 else 0.3, pan=0.3)
                elif s in (13, 15):
                    add(music, ts, hat(), 0.12, pan=0.3)
        if bells:
            for k, n in enumerate(MOTIF):
                tb = t0 + k * BEAT / 2
                if tb < end and (k % 2 == 0 or b % 2 == 1):
                    add(music, tb, bell(n), 0.55, pan=-0.35 + 0.1 * (k % 3))


s1, s2, s3, s4, s5 = (SC[k][0] for k in ("s1", "s2", "s3", "s4", "s5"))
SLAM = T["slam"]
# intro: filtered pad, no drums (under the first half of the opening line)
section(0.0, SLAM, drums=False, bright=500, bells=False)
# drop on the slam word
section(SLAM, s2, drums=True, bright=1500, bells=False)
# chapter breakdown: drums out, low pad + sub drone
section(s2, s3, drums=False, bright=700, bells=False, chord_offset=1)
add(music, s2, sub808(midi(29), s3 - s2), 0.7)
# cards: full groove
section(s3, s4, drums=True, bright=1900, bells=True)
# closing words: full, brighter
section(s4, s5, drums=True, bright=2400, bells=True, chord_offset=2)
# outro: pad tail + last bell
section(s5, DUR, drums=False, bright=900, bells=False)
add(music, s5, bell(69, 2.0), 0.7)

for ch in range(2):
    music[ch] = reverb(music[ch], 1.4, 0.18, seed=ch + 1)

# ---------------------------------------------------------------- effects map
# Scene 1: caption words pop in on the voice, riser into the slam
for i, tw in enumerate(T["cap1"]):
    add(sfx, tw, tick(), 0.6, pan=-0.6 + i * 0.15)
add(sfx, SLAM - 0.8, riser(0.8), 0.5)
add(sfx, SLAM, glitch(0.08), 0.7)                  # pixel mosaic frames
add(sfx, SLAM, impact(), 0.9)                      # slam
# Scene 2: cut whoosh, dot blip, bar swish, decode chatter, chip lands
add(sfx, s2 - 0.08, whoosh(0.35, up=False), 0.7)
add(sfx, s2 + 0.08, blip(1800, 0.06, 0.35))
add(sfx, s2 + 0.1, whoosh(0.3, up=True, gain=0.6), 0.6, pan=0.2)
for k in range(26):
    add(sfx, s2 + 0.55 + k * 0.025, blip(900 + (k * 377) % 1500, 0.02, 0.12), 0.8, pan=-0.4 + 0.03 * k)
add(sfx, s2 + 1.05, blip(1320, 0.12, 0.3))
add(sfx, s3 - 0.8, riser(0.8), 0.4)
# Scene 3: cards rise (whoosh), titles type (ticks), caption pops
for t_card, title in ((s3 + 0.1, "ChatGPT"), (s3 + T["B2"], "Claude"), (s3 + T["B3"], "GPUs")):
    add(sfx, t_card - 0.05, whoosh(0.5, up=True), 0.75)
    add(sfx, t_card + 0.1, impact(0.35), 0.5)        # lands before the voice line starts
    for j in range(len(title)):
        add(sfx, t_card + 0.45 + j * 0.06, tick(0.22), 0.8, pan=-0.3 + 0.1 * j)
for key in ("bot1", "bot2", "bot3"):
    for i, tw in enumerate(T[key]):
        add(sfx, s3 + tw, tick(), 0.5, pan=-0.6 + 0.4 * i)
# Scene 4: cut impact, caption pops, glowing words land with hits
add(sfx, s4 - 0.08, whoosh(0.3, up=False), 0.7)
add(sfx, s4, impact(0.6), 0.8)
for i, tw in enumerate(T["cap4"]):
    add(sfx, s4 + tw, tick(), 0.5, pan=-0.6 + 0.4 * i)
for i, tw in enumerate(T["glow"]):
    add(sfx, s4 + tw, impact(0.55 + 0.15 * i), 0.7)
    add(sfx, s4 + tw, glitch(0.05), 0.3)
for tw in T["cap5"]:
    add(sfx, s4 + tw, tick(), 0.4)
# Scene 5: credits
add(sfx, s5 - 0.05, whoosh(0.5, up=False), 0.5)

for ch in range(2):
    sfx[ch] = reverb(sfx[ch], 0.9, 0.12, seed=ch + 11)

# ------------------------------------------------------------------- mix
# voice: resample 24k -> 48k, light compression, and duck the music under it
with wave.open(os.path.join(HERE, "vo.wav")) as w:
    raw = w.readframes(w.getnframes()); vsr = w.getframerate(); sw = w.getsampwidth()
vo = np.frombuffer(raw, dtype="<i2").astype(float) / 32768 if sw == 2 else np.frombuffer(raw, dtype="<f4").astype(float)
vo = np.interp(np.arange(N) / SR, np.arange(len(vo)) / vsr, vo, right=0)
vo = hp(vo, 80)
vo = np.tanh(vo / (np.abs(vo).max() + 1e-9) * 1.8) / np.tanh(1.8)
env = onepole(np.abs(vo), 6)                    # slow envelope of the voice
duck = 1 - 0.55 * np.clip(env / (env.max() * 0.35), 0, 1)
mix = music * 0.55 * duck + sfx * 0.7 * (0.5 + 0.5 * duck) + vo * 0.9
fade = np.ones(N)
fn = int(1.2 * SR)
fade[-fn:] = np.linspace(1, 0, fn) ** 1.5
mix *= fade
mix = np.tanh(mix * 1.2) / np.tanh(1.2)   # gentle glue/limit
mix /= np.abs(mix).max() / 0.89

out = sys.argv[1] if len(sys.argv) > 1 else "music_sfx.wav"
pcm = (mix.T * 32767).astype("<i2")
with wave.open(out, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("wrote", out)
