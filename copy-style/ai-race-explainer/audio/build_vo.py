"""Make the narration with Chatterbox (default) or Kokoro, both open-source TTS, and lay out the whole edit's timing around it.

Writes:
  audio/vo.wav          the voice track, full length
  audio/timing.json     every scene / line / word time (read by make_audio.py)
  example/timing.js     the same, for the video page

Chatterbox (Resemble AI, MIT), its built-in voice; needs chatterbox-tts installed:
  HF_HUB_DISABLE_XET=1 python build_vo.py chatterbox
Kokoro (am_michael); needs kokoro-onnx installed:
  python build_vo.py kokoro <kokoro-v1.0.onnx> <voices-v1.0.bin>
"""
import json, re, sys, os
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, SPEED, SR = "am_michael", 1.1, 24000

LINES = [
    "In San Francisco, two companies are racing to build smarter A.I.",
    "This is the A.I. race.",
    "OpenAI, led by Sam Altman.",
    "Anthropic, led by Dario Amodei.",
    "And both of them run on chips.",
    "To win, you need chips. Power. And trust.",
    "And the race is on.",
]
SYL_OVERRIDE = {"ai": 2, "openai": 4, "amodei": 4, "altman": 2, "anthropic": 3, "san": 1, "francisco": 3, "the": 1}


def syllables(w):
    k = re.sub(r"[^a-z]", "", w.lower())
    if k in SYL_OVERRIDE:
        return SYL_OVERRIDE[k]
    return max(1, len(re.findall(r"[aeiouy]+", k)) - (1 if k.endswith("e") and len(k) > 3 else 0))


def trim(a, rel=0.06):
    """Cut leading/trailing quiet using a 10 ms RMS envelope (robust to model noise floors)."""
    hop = int(0.01 * SR)
    env = np.array([np.sqrt((a[i:i + hop] ** 2).mean()) for i in range(0, len(a) - hop, hop)])
    on = np.where(env > env.max() * rel)[0]
    s = max(0, on[0] * hop - int(0.02 * SR))
    e = min(len(a), (on[-1] + 1) * hop + int(0.08 * SR))
    return a[s:e]


def whisper_onsets(text, a, model):
    """Real word start times from Whisper, nudged to where the voice actually starts. None if words don't line up."""
    import numpy as np
    x16 = np.interp(np.arange(0, len(a), SR / 16000), np.arange(len(a)), a).astype(np.float32)
    segs, _ = model.transcribe(x16, word_timestamps=True, language="en", beam_size=5)
    ws = [w for sg in segs for w in sg.words]
    if len(ws) != len(text.split()):
        return None, " ".join(w.word.strip() for w in ws)
    hop = int(0.01 * SR)
    env = np.array([np.sqrt((a[i:i + hop] ** 2).mean()) for i in range(0, len(a) - hop, hop)])
    thr = env.max() * 0.08
    on = []
    for w in ws:
        i0, i1 = int(w.start / 0.01), max(int(w.start / 0.01) + 1, int(w.end / 0.01))
        loud = np.where(env[i0:i1] > thr)[0]
        on.append(round((i0 + (loud[0] if len(loud) else 0)) * 0.01, 3))
    return on, " ".join(w.word.strip() for w in ws)


def gaps(a, min_gap=0.1):
    """(start, end) of quiet stretches inside the clip."""
    hop = int(0.01 * SR)
    env = np.array([np.sqrt((a[i:i + hop] ** 2).mean()) for i in range(0, len(a) - hop, hop)])
    quiet = env < max(0.008, env.max() * 0.05)
    out, i = [], 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]:
                j += 1
            if (j - i) * 0.01 >= min_gap and i > 0 and j < len(quiet):
                out.append((i * 0.01, j * 0.01))
            i = j
        else:
            i += 1
    return out


def word_onsets(text, a):
    """Split at punctuation into phrases, anchor phrase starts to real pauses, spread words by syllables."""
    words = text.split()
    dur = len(a) / SR
    phrases, cur = [], []
    for i, wd in enumerate(words):
        cur.append(i)
        if wd[-1] in ",." and i < len(words) - 1:
            phrases.append(cur); cur = []
    phrases.append(cur)
    syl = [syllables(w) for w in words]
    PAUSE = 1.6
    total = sum(syl) + PAUSE * (len(phrases) - 1)
    # estimated phrase starts / ends
    est, t = [], 0.0
    for ph in phrases:
        est.append(t / total * dur)
        t += sum(syl[i] for i in ph) + PAUSE
    g = gaps(a)
    starts, ends = [0.0], []
    for k in range(1, len(phrases)):
        cands = [x for x in g if x[1] > starts[-1] + 0.1]
        best = min(cands, key=lambda x: abs(x[1] - est[k]), default=None)
        if best and abs(best[1] - est[k]) < 0.45:
            ends.append(best[0]); starts.append(best[1])
        else:
            ends.append(est[k] - 0.08); starts.append(est[k])
    ends.append(dur - 0.05)
    on = [0.0] * len(words)
    for k, ph in enumerate(phrases):
        span = ends[k] - starts[k]
        tot = sum(syl[i] for i in ph)
        acc = 0
        for i in ph:
            on[i] = starts[k] + span * acc / tot
            acc += syl[i]
    return [round(x, 3) for x in on], round(dur, 3)


def make_synth(engine, *args):
    if engine == "kokoro":
        from kokoro_onnx import Kokoro
        k = Kokoro(*args)
        return lambda text: k.create(text, voice=VOICE, speed=SPEED, lang="en-us")
    import torch
    from chatterbox.tts import ChatterboxTTS
    m = ChatterboxTTS.from_pretrained(device="cuda" if torch.cuda.is_available() else "cpu")
    def synth(text):
        torch.manual_seed(11)                       # repeatable takes
        w = m.generate(text, exaggeration=0.6, cfg_weight=0.45)
        return w.squeeze(0).cpu().numpy(), m.sr
    return synth


def main(engine, *args):
    synth = make_synth(engine, *args)
    try:
        from faster_whisper import WhisperModel
        wmodel = WhisperModel("small.en", device="cpu", compute_type="int8")
    except ImportError:
        wmodel = None
    clips, info = [], []
    for text in LINES:
        a, sr = synth(text)
        assert sr == SR
        a = trim(a)
        on, dur = word_onsets(text, a)
        if wmodel is not None:
            won, heard = whisper_onsets(text, a, wmodel)
            print("heard:", heard)
            if won:
                on = won
        clips.append(a)
        info.append({"text": text, "dur": dur, "on": on})

    T = {}
    L = [None] * len(LINES)
    def place(i, start):
        L[i] = start
        return start + info[i]["dur"]

    # scene 1
    e0 = place(0, 0.25)
    s2 = round(e0 + 0.3, 3)
    e1 = place(1, s2 + 0.45)
    s3 = round(max(e1 + 0.35, s2 + 2.0), 3)
    e2 = place(2, s3 + 0.3)
    B2 = round(e2 - s3 + 0.25, 3)
    e3 = place(3, s3 + B2 + 0.2)
    B3 = round(e3 - s3 + 0.25, 3)
    e4 = place(4, s3 + B3 + 0.2)
    s4 = round(e4 + 0.45, 3)
    e5 = place(5, s4 + 0.25)
    e6 = place(6, e5 + 0.3)
    s5 = round(e6 + 0.6, 3)
    end = round(s5 + 2.2, 3)

    def wt(i, idx, rel):   # absolute time of word idx of line i, relative to `rel`
        return round(L[i] + info[i]["on"][idx] - rel, 3)

    T["S"] = {"s1": [0, s2], "s2": [s2, s3], "s3": [s3, s4], "s4": [s4, s5], "s5": [s5, end]}
    T["DURATION"] = end
    T["cap1"] = [wt(0, j, 0) for j in range(9)]
    T["slam"] = wt(0, 9, 0)
    T["B2"], T["B3"] = B2, B3
    T["bot1"] = [wt(2, j, s3) for j in (0, 1, 2, 3)]
    T["bot2"] = [wt(3, j, s3) for j in (0, 1, 2, 3)]
    T["bot3"] = [wt(4, j, s3) for j in (1, 4, 5, 6)]
    T["cap4"] = [wt(5, j, s4) for j in (0, 1, 2, 3)]
    T["glow"] = [wt(5, j, s4) for j in (4, 5, 7)]
    T["cap5"] = [wt(6, j, s4) for j in range(5)]
    T["lines"] = [{"start": round(L[i], 3), **info[i]} for i in range(len(LINES))]

    track = np.zeros(int(end * SR) + SR)
    for i, a in enumerate(clips):
        s = int(L[i] * SR)
        track[s:s + len(a)] += a
    track = track[:int(end * SR)]
    sf.write(os.path.join(HERE, "vo.wav"), track, SR)
    json.dump(T, open(os.path.join(HERE, "timing.json"), "w"), indent=1)
    with open(os.path.join(HERE, "..", "example", "timing.js"), "w") as f:
        f.write("window.TIMING = " + json.dumps(T) + ";\n")
    print(json.dumps({k: v for k, v in T.items() if k != "lines"}, indent=None))
    for l in T["lines"]:
        print(l["start"], l["dur"], l["text"], l["on"])


if __name__ == "__main__":
    main(*sys.argv[1:])
