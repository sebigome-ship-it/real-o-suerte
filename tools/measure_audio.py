"""Lee audio/<IDIOMA>/sceneXX.mp3 y escribe las duraciones reales en cues_<idioma>.json.
Uso: python tools/measure_audio.py     (requiere ffprobe, viene con ffmpeg)"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config

out = config.HERE / f"cues_{config.LANG.lower()}.json"
data = json.loads(out.read_text()) if out.exists() else {"durations": {}, "cues": {}}
for sid in config.TARGET:
    p = config.audio_path(sid)
    if p.exists():
        d = config._probe(p)
        if d:
            data["durations"][sid] = round(d, 2)
            print(sid, round(d, 2), "s")
out.write_text(json.dumps(data, indent=2))
print("escrito", out)
