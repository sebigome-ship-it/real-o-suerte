"""Une los 24 clips renderizados en orden -> final_ES.mp4 (y opcionalmente con subtítulos).
Desde la carpeta del proyecto:
  python tools/unir_video.py                         # 1080p60, sin subtítulos
  python tools/unir_video.py --srt ES.srt            # además crea final_ES_sub.mp4 (subtítulos pequeños, caja translúcida)
  python tools/unir_video.py --calidad 720p30 --nombre final_EN
Requiere ffmpeg en el PATH."""
import subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _clips import ROOT, escenas

a = sys.argv[1:]
opt = lambda n, d: a[a.index(n) + 1] if n in a else d
calidad, srt, nombre = opt("--calidad", "1080p60"), opt("--srt", None), opt("--nombre", "final_ES")

lineas = []
for sid, cls, mp4 in escenas(calidad):
    if not mp4.exists():
        sys.exit(f"Falta {mp4}  (¿terminó de renderizar la escena {sid}?)")
    lineas.append(f"file '{mp4.as_posix()}'")
lista = ROOT / "lista.txt"
lista.write_text("\n".join(lineas), encoding="utf-8")
out = ROOT / f"{nombre}.mp4"
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lista), "-c", "copy", str(out)], check=True)
print("Listo:", out, f"({len(lineas)} clips)")
if srt:
    s = Path(srt).resolve().as_posix().replace(":", "\\:")
    sub = ROOT / f"{nombre}_sub.mp4"
    subprocess.run(["ffmpeg", "-y", "-i", str(out), "-vf",
                    f"subtitles='{s}':force_style='FontSize=9,BorderStyle=3,Outline=2,Shadow=0,BackColour=&H99000000,MarginV=6'",
                    "-c:a", "copy", str(sub)], check=True)
    print("Con subtítulos:", sub)
