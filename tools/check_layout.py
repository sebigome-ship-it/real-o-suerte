"""
check_layout.py - Revisa, SIN generar video, textos que se salen del cuadro
o que se pisan entre sí. Corre cada escena en baja calidad y, tras cada
animación, mide la caja de cada Text visible.

Uso (desde la carpeta video):
    python tools/check_layout.py            # todas las escenas
    python tools/check_layout.py act2.py    # solo un archivo
    python tools/check_layout.py S22PValue  # solo una escena
Idioma: $env:VIDEO_LANG="ES"  (o EN)
Guarda el reporte en layout_report.txt: pégamelo y lo corrijo.
"""
import importlib, itertools, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from manim import Scene, Text, config, tempconfig

OUT, SEEN = [], set()
MARGIN = 0.05           # tolerancia al borde (unidades de Manim)
MIN_OVERLAP = 0.03      # área mínima de solape para avisar


def visible_texts(scene):
    res = []
    for top in scene.mobjects:
        for m in top.get_family():
            if isinstance(m, Text) and m.submobjects:
                try:
                    if m.submobjects[0].get_fill_opacity() < 0.15:
                        continue
                except Exception:
                    pass
                res.append(m)
    return res


def box(m):
    return m.get_left()[0], m.get_right()[0], m.get_bottom()[1], m.get_top()[1]


def check(scene, name):
    hw, hh = config.frame_width / 2, config.frame_height / 2
    ts = visible_texts(scene)
    for m in ts:
        l, r, b, t = box(m)
        if l < -hw - MARGIN or r > hw + MARGIN or b < -hh - MARGIN or t > hh + MARGIN:
            key = (name, "out", m.text)
            if key not in SEEN:
                SEEN.add(key)
                OUT.append(f"[{name} @ {scene.time:5.1f}s] FUERA DEL CUADRO: «{m.text[:50]}»  "
                           f"(x {l:.1f}..{r:.1f}, y {b:.1f}..{t:.1f})")
    for a, c in itertools.combinations(ts, 2):
        la, ra, ba, ta = box(a); lc, rc, bc, tc = box(c)
        w = min(ra, rc) - max(la, lc); h = min(ta, tc) - max(ba, bc)
        if w > 0 and h > 0 and w * h > MIN_OVERLAP:
            key = (name, "ov", frozenset([a.text, c.text]))
            if key not in SEEN:
                SEEN.add(key)
                OUT.append(f"[{name} @ {scene.time:5.1f}s] SE PISAN: «{a.text[:35]}»  ×  «{c.text[:35]}»")


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    files = [arg[:-3]] if arg.endswith(".py") else [f"act{i}" for i in range(1, 6)]
    orig_play = Scene.play
    for f in files:
        mod = importlib.import_module(f)
        for name, cls in vars(mod).items():
            if not (isinstance(cls, type) and re.match(r"S\d\d", name) and cls.__module__ == f):
                continue
            if arg and not arg.endswith(".py") and arg != name:
                continue

            def play(self, *a, _n=name, **k):
                orig_play(self, *a, **k)
                check(self, _n)
            Scene.play = play
            print("revisando", name, flush=True)
            with tempconfig({"quality": "low_quality", "write_to_movie": False, "preview": False,
                             "disable_caching": True, "progress_bar": "none", "verbosity": "ERROR"}):
                cls().render()
            Scene.play = orig_play
    rep = "\n".join(OUT) if OUT else "Sin problemas detectados."
    Path("layout_report.txt").write_text(rep, encoding="utf-8")
    print("\n" + rep)


if __name__ == "__main__":
    main()
