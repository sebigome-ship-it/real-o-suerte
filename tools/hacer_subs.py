"""Genera ES.srt (subtítulos) con los tiempos reales de tu voz.
Desde la carpeta del proyecto, con los clips ya renderizados y audio/ES/sceneXX.mp3:
  python tools/hacer_subs.py                 # escribe ES.srt
  python tools/hacer_subs.py --delay 0.3     # retrasa todo 0.3 s (negativo = adelanta)
Usa docs/guion_ES.txt como texto. Reparte cada escena por longitud de frase dentro del tramo en que hay voz."""
import re, subprocess, sys, textwrap
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _clips import ROOT, escenas

a = sys.argv[1:]
opt = lambda n, d: a[a.index(n) + 1] if n in a else d
delay, calidad = float(opt("--delay", 0)), opt("--calidad", "1080p60")


def dur(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def voz(f):
    """(inicio, fin) de la voz sin el silencio inicial y final."""
    total = dur(f)
    r = subprocess.run(["ffmpeg", "-i", str(f), "-af", "silencedetect=noise=-38dB:d=0.25", "-f", "null", "-"],
                       capture_output=True, text=True)
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    ini, fin = 0.0, total
    if st and st[0] < 0.05 and en: ini = en[0]
    if st and (len(st) > len(en) or (en and en[-1] >= total - 0.05)): fin = st[-1]
    return (ini, fin) if fin - ini > 1 else (0.0, total)


guion, cur = {}, None
for l in (ROOT / "docs" / "guion_ES.txt").read_text(encoding="utf-8").split("\n"):
    m = re.match(r"### (\d\.\d) ·", l)
    if m: cur = m.group(1); guion[cur] = []; continue
    if l.startswith("#"): cur = None; continue
    if cur and l.strip(): guion[cur].append(l.strip())


def frases(p, mx=70):
    out = []
    for s in re.split(r"(?<=[.!?…:;])\s+", p):
        while len(s) > mx:
            k = s.rfind(",", 0, mx); k = k if k > 25 else s.rfind(" ", 0, mx)
            out.append(s[:k + 1].strip()); s = s[k + 1:].strip()
        out.append(s)
    m = []
    for s in out:
        if m and (len(m[-1]) < 28 or len(s) < 14) and len(m[-1]) + len(s) + 1 <= mx: m[-1] += " " + s
        else: m.append(s)
    return m


def ts(t):
    t = max(t, 0)
    return f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round((t % 1) * 1000)) % 1000:03d}"


res, n, t0 = [], 0, 0.0
for sid, cls, mp4 in escenas(calidad):
    if not mp4.exists(): sys.exit(f"Falta {mp4}")
    aud = ROOT / "audio" / "ES" / f"scene{sid.replace('.', '')}.mp3"
    ini, fin = voz(aud) if aud.exists() else (0.0, dur(mp4) - 2)
    fr = [c for p in guion[sid] for c in frases(p)]
    tot, t = sum(len(c) for c in fr), t0 + ini + delay
    for c in fr:
        d = (fin - ini) * len(c) / tot; n += 1
        res.append(f"{n}\n{ts(t)} --> {ts(t + d - 0.05)}\n" + "\n".join(textwrap.wrap(c, 48)) + "\n"); t += d
    print(f"{sid}: voz {ini:.2f}-{fin:.2f}s, clip {dur(mp4):.2f}s")
    t0 += dur(mp4)
(ROOT / "ES.srt").write_text("\n".join(res), encoding="utf-8-sig")
print("Listo: ES.srt", f"({n} subtítulos)")
