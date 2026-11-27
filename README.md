# ¿Es real o es suerte? — inferencia en regresión lineal múltiple (Wooldridge, cap. 4)

Video educativo de ~11 minutos (24 escenas, 5 actos) hecho con Python y [Manim Community](https://www.manim.community).
Versiones en español e inglés. Reto Innova Aula 2.0 · Econometría Aplicada (PUJ Cali).
Todos los números que se ven en pantalla se calculan en el código (MCO con numpy, valores críticos con scipy), con semilla fija: cada render sale igual.

## Requisitos
- Python 3.10 o superior (probado con 3.12)
- `pip install -r requirements.txt` (Manim 0.22.1, numpy, scipy)
- ffmpeg en el PATH (Manim lo necesita para escribir video; aquí también mide audios, une clips y pone subtítulos)
- LaTeX (MiKTeX en Windows) **solo** para la fórmula de la escena 1.5. Sin LaTeX: `$env:USE_LATEX="0"` (PowerShell) o `set USE_LATEX=0` (cmd).

## Reproducir el video (sin tu voz)
Sin archivos de audio, cada escena dura lo que dice `cues_<idioma>.json` (o la duración objetivo de `config.py`).
```
python test_timing.py                        # prueba rápida sin renderizar: errores y animaciones tardías
python -m manim -qh act1.py -a               # un acto completo, calidad final (1080p60). Repite con act2.py ... act5.py
python -m manim -pql act2.py S22PValue       # una sola escena en baja calidad (para probar)
python tools/unir_video.py                   # une los 24 clips -> final_ES.mp4
```
Idioma: inglés por defecto. Español: `$env:VIDEO_LANG="ES"` antes de renderizar.
Archivo único alternativo: `python tools/build_single.py` genera `video_completo.py`, que se renderiza con `python -m manim -qh video_completo.py -a`.

## Con tu propia voz
1. Graba cada escena y guárdala como `audio/ES/scene11.mp3`, `scene12.mp3`, … `scene55.mp3` (EN: `audio/EN/`).
2. `$env:VIDEO_LANG="ES"; python tools/measure_audio.py` guarda las duraciones en `cues_es.json`.
3. `python test_timing.py` avisa si alguna animación llega tarde a su momento. Si pasa, baja `self.speed` en esa escena o escribe el segundo exacto en `cues_<idioma>.json`: `{"cues": {"2.2": {"shade": 12.5}}}`.
4. Renderiza y une. Cada escena dura la voz + 2 s de silencio.
5. Subtítulos (opcional): `python tools/hacer_subs.py` crea `ES.srt` a partir de `docs/guion_ES.txt`; luego `python tools/unir_video.py --srt ES.srt` crea `final_ES_sub.mp4`.

## Archivos
| Archivo | Para qué sirve |
| --- | --- |
| `config.py` | Paleta, parámetros de la simulación (caña, t/ha por kg), duraciones, textos en pantalla ES/EN |
| `common.py` | Simulación (numpy), dibujos (agricultores, caña, íconos), ajuste de texto y sincronía con la voz (`Beat`) |
| `act1.py` … `act5.py` | Las 24 escenas, una clase por escena (`S11Hook` … `S55Close`); cada `# VO:` dice qué dice la voz en ese punto |
| `test_timing.py`, `tools/stub/` | Prueba sin renderizar (usa un Manim simulado; no mide el diseño) |
| `tools/check_layout.py` | Con Manim real, avisa de textos fuera del cuadro o encimados (`layout_report.txt`) |
| `tools/measure_audio.py` | Mide `audio/<IDIOMA>/*.mp3` y guarda `cues_<idioma>.json` |
| `tools/unir_video.py`, `tools/hacer_subs.py` | Unir clips y generar/quemar subtítulos |
| `tools/build_single.py` | Genera `video_completo.py` (todo el video en un solo archivo) |
| `docs/guion_ES.txt` | Guion de voz en español (base de los subtítulos) |

## Notas de reproducibilidad
- Las pendientes, errores estándar, t, valor-p, F y valores críticos salen de la simulación; los datos de las fincas son sintéticos.
- El mismo código con las mismas versiones de numpy/scipy da las mismas cifras (p. ej. acto 4: t = 1,41 y 0,97, F = 22,6, r = 0,94).
- La tipografía depende de las fuentes del sistema; el diseño se probó en Windows.

## Uso de IA
Ver el documento técnico (sección «Declaración de uso de IA»).

## Autores y licencia
Sebastian Gomez Barbosa y Valeria Torijano. Código bajo licencia MIT (archivo `LICENSE`). La voz grabada no se distribuye con el repositorio.
