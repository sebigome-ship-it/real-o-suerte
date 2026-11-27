"""
test_timing.py - Dry run WITHOUT rendering: runs every scene's construct()
with a tiny Manim stand-in and reports (a) crashes and (b) cues that arrive
late because the animations before them last longer than the voice allows.
Usage:  python test_timing.py            (needs only numpy + scipy)
"""
import importlib, sys, types
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "tools" / "stub"))
sys.path.insert(1, str(HERE))
import common

ACTS = {"act1": "1", "act2": "2", "act3": "3", "act4": "4", "act5": "5"}
bad = 0
for mod_name in ACTS:
    mod = importlib.import_module(mod_name)
    for name, cls in vars(mod).items():
        if isinstance(cls, type) and name.startswith("S") and name[1:3].isdigit() and cls.__module__ == mod_name:
            common.Beat.LATE.clear()
            sc = cls()
            try:
                sc.construct()
            except Exception as e:
                print(f"CRASH {name}: {type(e).__name__}: {e}"); bad += 1; continue
            sid = f"{name[1]}.{name[2]}"
            total = common.scene_seconds(sid)
            late = list(common.Beat.LATE)
            flag = "" if not late else f"  LATE: {late}"
            print(f"{name:16s} scene={sc.time:6.1f}s  planned={total:6.1f}s{flag}")
            if sc.time > total + 0.5:
                print(f"   !! {name} runs {sc.time - total:.1f}s over its planned length"); bad += 1
print("OK" if not bad else f"{bad} problem(s)")
