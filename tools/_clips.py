"""Ayuda común: lista, en orden, las escenas (clase Sxx...) y dónde queda su .mp4 tras renderizar."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def escenas(calidad="1080p60"):
    """[(id '1.1', clase, ruta del mp4)] ordenado por escena. Sirve para act1..act5.py o video_completo.py."""
    archivos = [ROOT / f"act{n}.py" for n in range(1, 6)]
    if not all(a.exists() for a in archivos):
        archivos = [ROOT / "video_completo.py"]
    res = []
    for a in archivos:
        for m in re.finditer(r"^class (S(\d)(\d)\w*)\(Scene\)", a.read_text(encoding="utf-8"), re.M):
            res.append((f"{m.group(2)}.{m.group(3)}", m.group(1),
                        ROOT / "media" / "videos" / a.stem / calidad / f"{m.group(1)}.mp4"))
    return sorted(res, key=lambda r: [int(x) for x in r[0].split(".")])
