"""Une config.py, common.py y act1..act5.py en UN solo archivo: video_completo.py
Uso (desde la carpeta video):  python tools/build_single.py
Render:  python -m manim -qh video_completo.py -a      (o una escena: ... video_completo.py S22PValue)
El archivo se genera; para editar el video se edita la versión por módulos y se vuelve a generar."""
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
parts = ["config", "common", "act1", "act2", "act3", "act4", "act5"]
out = ['"""¿Es real o es suerte? — video completo en un solo archivo (generado por tools/build_single.py).\n'
       'Secciones: 1 config · 2 common · 3 a 7 actos 1 a 5."""\n']
for i, name in enumerate(parts, 1):
    src = (root / f"{name}.py").read_text(encoding="utf-8")
    src = re.sub(r"^from (common|config) import \*\n", "", src, flags=re.M)
    out.append(f"\n\n# {'=' * 70}\n# SECCIÓN {i}: {name}.py\n# {'=' * 70}\n{src}")
(root / "video_completo.py").write_text("".join(out), encoding="utf-8")
print("escrito video_completo.py")
