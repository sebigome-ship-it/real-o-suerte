"""
config.py - Settings shared by the whole video "Is it real or luck?"
Innova Aula 2.0 - Statistical inference in multiple linear regression
(Wooldridge, ch. 4).  Manim Community >= 0.18.

Everything you may want to tweak lives here: language, palette, simulation
parameters, scene durations and the timing (cues) of each animation.
"""
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

from manim import config as manim_config

HERE = Path(__file__).resolve().parent

# ----------------------------------------------------------------------
# General settings
# ----------------------------------------------------------------------
LANG = os.environ.get("VIDEO_LANG", "EN").upper()   # "EN" or "ES"  (set VIDEO_LANG=ES for Spanish)
USE_LATEX = os.environ.get("USE_LATEX", "1") == "1"   # USE_LATEX=0 -> no LaTeX needed
SEED = 7                     # fixed seed: every render is identical

# ----------------------------------------------------------------------
# Palette A "forest night": each colour has ONE meaning in the whole video
# ----------------------------------------------------------------------
BG      = "#0F2B22"   # background (dark green)
C_TEXT  = "#FFF4DC"   # main text (cream)
C_SOFT  = "#BFD6C8"   # secondary text, labels
C_AXIS  = "#7FA392"   # axes, number lines
C_DOT   = "#CFE3D6"   # data points
C_TRUE  = "#3DDC84"   # GREEN  = what is real: true effect, crops, zero line
C_LUCK  = "#FFD23F"   # YELLOW = luck: the bell, random samples, 5 % line
C_OBS   = "#FF5A5F"   # RED    = what we observed / what is rare: your slope, tails
C_EST   = "#4CC9F0"   # BLUE   = what we estimate: slopes, intervals
C_SE    = "#FF9F43"   # ORANGE = how much luck fits: standard error, bell width
C_A     = "#2EC4B6"   # farmer A (teal)
C_B     = "#C77DFF"   # farmer B (violet)
C_SOIL  = "#6B4A2B"   # brown for soil
C_SKIN  = "#F2C9A0"
manim_config.background_color = BG

# ----------------------------------------------------------------------
# Simulated data: sugarcane plots near Cali
#   x = fertilizer (kg per plot), y = yield (t/ha).
#   The true effect is "t/ha per kg of fertilizer".
# ----------------------------------------------------------------------
INTERCEPT = 60.0     # t/ha with 0 kg of fertilizer
SIGMA = 12.0         # noise of each plot (sd of the error)
X_MAX = 10.0         # fertilizer from 0 to 10 kg
N_SAMPLE = 20        # plots per sample (a "farmer")
SD_X = X_MAX / 3 ** 0.5 / 2   # sd of Uniform(0, 10) = 10/sqrt(12)
BETA_ACT1 = 1.5      # true effect used in scenes 1.1, 1.2 and 3.x
YOUR_SLOPE = 2.3     # the slope of "your" sample (Act 1 end -> Act 2)
SLOPE_A, SLOPE_B = 2.9, 0.3   # farmers A and B

# ----------------------------------------------------------------------
# Scene durations (seconds) and cue points
# ----------------------------------------------------------------------
COLA = 2.0       # silence after the last word of each scene
FADE = 1.2       # fade-out at the end of every scene

# Target durations of the VOICE of each scene (used until you record).
TARGET = {
    "1.1": 35, "1.2": 30, "1.3": 55, "1.4": 30, "1.5": 34,       # Act 1  ~ 3:10
    "2.1": 45, "2.2": 60, "2.3": 50, "2.4": 25, "2.5": 20,       # Act 2  ~ 3:20
    "3.1": 30, "3.2": 45, "3.3": 20, "3.4": 15,                  # Act 3  ~ 1:50
    "4.1": 20, "4.2": 35, "4.3": 55, "4.4": 40, "4.5": 20,       # Act 4  ~ 2:50
    "5.1": 40, "5.2": 40, "5.3": 30, "5.4": 20, "5.5": 30,       # Act 5  ~ 2:40
}

# Your measurements go in cues_en.json / cues_es.json (optional, see README):
#   {"durations": {"2.2": 61.3}, "cues": {"2.2": {"shade": 12.5}}}
_OVR = {"durations": {}, "cues": {}}
_f = HERE / f"cues_{LANG.lower()}.json"
if _f.exists():
    _OVR.update(json.loads(_f.read_text(encoding="utf-8")))


def audio_path(sid):
    """audio/EN/scene22.mp3 for scene 2.2"""
    return HERE / "audio" / LANG / f"scene{sid.replace('.', '')}.mp3"


def _probe(path):
    if shutil.which("ffprobe") is None:
        return None
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", str(path)],
            capture_output=True, text=True, check=True).stdout
        return float(out.strip())
    except Exception:
        return None


def voice_seconds(sid):
    """Length of the voice: real audio > cues_en.json > target."""
    p = audio_path(sid)
    if p.exists():
        d = _probe(p)
        if d:
            return d
    return float(_OVR["durations"].get(sid, TARGET[sid]))


def scene_seconds(sid):
    return voice_seconds(sid) + COLA


def cue_seconds(sid, name, fraction):
    """Second at which animation `name` starts.
    Default = `fraction` of the voice length; cues_en.json overrides it."""
    over = _OVR["cues"].get(sid, {}).get(name)
    return float(over) if over is not None else fraction * voice_seconds(sid)


# ----------------------------------------------------------------------
# On-screen texts (voice-over is recorded separately)
# ----------------------------------------------------------------------
TXT_EN = {
    "stall_a": "Farmer A", "stall_b": "Farmer B",
    "unit": "t/ha per kg",
    "fert": "Fertilizer (kg)", "yield": "Cane yield (t/ha)",
    "true_q": "True effect = ?", "true0": "True effect = 0",
    "true": "True effect",
    "you_see": "what you see", "whole_farm": "the whole farm",
    "slope": "slope", "slope_axis": "slope found in each sample (t/ha per kg)",
    "samples": "samples", "luck_map": "the map of luck",
    "plots": "plots measured", "luck_up_to": "luck reaches up to ±",
    "less_unc": "Data doesn't hand you the truth.\nIt hands you less uncertainty.",
    "formula_expl": "what you see = true effect + luck (bell-shaped)",
    "note_mlr6": "Wooldridge §4.1 · assumption MLR.6 · see ch. 5",
    "your_slope": "your slope", "q_luck_real": "luck… or real?",
    "q_real_luck": "real… or luck?",
}



TXT_ES = {
    "stall_a": "Agricultor A", "stall_b": "Agricultor B",
    "unit": "t/ha por kg",
    "fert": "Fertilizante (kg)", "yield": "Rendimiento de caña (t/ha)",
    "true_q": "Efecto verdadero = ?", "true0": "Efecto verdadero = 0",
    "true": "Efecto verdadero",
    "you_see": "lo que tú ves", "whole_farm": "la finca completa",
    "slope": "pendiente", "slope_axis": "pendiente que sale en cada muestra (t/ha por kg)",
    "samples": "muestras", "luck_map": "el mapa de la suerte",
    "plots": "parcelas medidas", "luck_up_to": "la suerte llega hasta ±",
    "less_unc": "Los datos no te regalan la verdad.\nTe regalan menos incertidumbre.",
    "formula_expl": "lo que ves = efecto verdadero + suerte (en forma de campana)",
    "note_mlr6": "Wooldridge §4.1 · supuesto RLM.6 · ver cap. 5",
    "your_slope": "tu pendiente", "q_luck_real": "¿suerte… o real?",
    "q_real_luck": "¿real… o suerte?",
}
TXT = TXT_ES if LANG == "ES" else TXT_EN


def tx(key):
    return TXT[key]


# ----------------------------------------------------------------------
# Spanish translation of the texts written inside the scenes.
# tr() is applied automatically by label(), card(), bubble() and tick_x().
# Exact strings first; then fragments (for texts that contain numbers).
# ----------------------------------------------------------------------
ES_EXACT = {
    "luck?": "¿suerte?",
    "p < 0.001  ✔\nsignificant": "p < 0.001  ✔\nsignificativo",
    "Book example (401(k) plans): t = −3.25,\nbut +10,000 employees → only −1.3 points":
        "Ejemplo del libro (planes 401(k)): t = −3.25,\npero +10 000 empleados → solo −1.3 puntos",
    "zero fits inside →\n'not significant'": "el cero cabe adentro →\n«no significativo»",
    "zero falls outside →\nreject H₀": "el cero queda afuera →\nse rechaza H₀",
    "The tilt: both estimates\nmove together": "La inclinación: ambas estimaciones\nse mueven juntas",
    "remove\nthe group": "quitar\nel grupo",
    "rich soil": "suelo rico", "poor soil": "suelo pobre",
    "Within each soil,\nthe slope is ≈ 0": "Dentro de cada suelo,\nla pendiente es ≈ 0",
    "MLR.4 broken:\na missing variable (soil)": "RLM.4 se rompe:\nfalta una variable (el suelo)",
    "MLR.5: unequal variance\nalso fools it": "RLM.5: la varianza desigual\ntambién lo engaña",
    "P(at least one false alarm)\n= 1 − 0.95²⁰ ≈ 64 %": "P(al menos una falsa alarma)\n= 1 − 0.95²⁰ ≈ 64 %",
    "I found something!": "¡Encontré algo!",
    "One valley. Two farmers.": "Un valle. Dos agricultores.",
    "+3 t/ha per kg": "+3 t/ha por kg", "almost nothing": "casi nada",
    "real…": "¿real…", "or luck?": "o suerte?",
    "A farm where fertilizer does nothing": "Una finca donde el fertilizante no hace nada",
    "little data → a slope can be pure noise": "pocos datos → una pendiente puede ser puro ruido",
    "lots of data → even a small slope stands out": "muchos datos → hasta una pendiente pequeña se nota",
    "no effect (0)": "sin efecto (0)", "Where did the red mark end up?": "¿Dónde quedó la marca roja?",
    "1 step of luck = 1 standard error": "1 paso de suerte = 1 error estándar",
    "t = estimate ÷ standard error": "t = estimación ÷ error estándar",
    "A world with no effect": "Un mundo sin efecto",
    "Reject: luck is an unlikely story": "Se rechaza: la suerte es una explicación poco probable",
    "Can't reject: luck explains it": "No se rechaza: la suerte lo explica",
    "5 %: tolerate 1 false alarm in 20": "5 %: tolerar 1 falsa alarma de cada 20",
    "Did you know the sign beforehand?": "¿Sabías el signo de antemano?",
    "t (steps of luck)": "t (pasos de suerte)",
    "What a p-value is NOT": "Lo que el valor-p NO es", "What a p-value IS": "Lo que el valor-p SÍ es",
    "✗  \"97 % chance it's real\"": "✗  «97 % de que sea real»",
    "p = 0.03 is not the\nprobability the effect exists": "p = 0.03 no es la\nprobabilidad de que el efecto exista",
    "✗  \"big p → no effect\"": "✗  «p grande → no hay efecto»",
    "Not rejecting is not accepting:\nsilence, not innocence": "No rechazar no es aceptar:\nes silencio, no inocencia",
    "✓  how odd the data are": "✓  qué tan raros son los datos",
    "if only luck were at work,\nhow often would we see this?": "si solo actuara la suerte,\n¿qué tan seguido veríamos esto?",
    "✓  a number to read with a size": "✓  un número que se lee con el tamaño",
    "always together with the\nestimate and its interval": "siempre junto a la\nestimación y su intervalo",
    "A big p-value is silence, not proof of innocence.": "Un valor-p grande es silencio, no prueba de inocencia.",
    "A range, not a single number": "Un rango, no un solo número", "both can be right": "ambos pueden tener razón",
    "100 farms, 100 intervals": "100 fincas, 100 intervalos",
    "95 % is a property of the recipe,\nnot of one finished interval": "El 95 % es una propiedad de la receta,\nno de un intervalo ya calculado",
    "0 = no effect": "0 = sin efecto", "zero outside → reject at 5 %": "cero afuera → se rechaza al 5 %",
    "zero inside → can't reject": "cero adentro → no se rechaza",
    "Same story. The interval adds the size of the effect.": "Misma historia. El intervalo agrega el tamaño del efecto.",
    "Capsule · one hypothesis about two coefficients": "Cápsula · una hipótesis sobre dos coeficientes",
    "yield  =  β₀ + β₁·Nitrogen + β₂·Phosphorus + u": "rendimiento  =  β₀ + β₁·Nitrógeno + β₂·Fósforo + u",
    "Is a kg of nitrogen worth the same as a kg of phosphorus?   H₀: β₁ = β₂": "¿Un kilo de nitrógeno vale lo mismo que uno de fósforo?   H₀: β₁ = β₂",
    "Define  θ = β₁ − β₂    →    β₁ = θ + β₂": "Definimos  θ = β₁ − β₂    →    β₁ = θ + β₂",
    "yield  =  β₀ + θ·Nitrogen + β₂·(Nitrogen + Phosphorus) + u": "rendimiento  =  β₀ + θ·Nitrógeno + β₂·(Nitrógeno + Fósforo) + u",
    "Now H₀ is just  θ = 0:  a single t test": "Ahora H₀ es solo  θ = 0:  una sola prueba t",
    "Irrigation": "Riego", "Rainfall": "Lluvia", "std. err.": "err. est.",
    "Neither is 'significant'": "Ninguna es «significativa»", "So… do they not matter?": "Entonces… ¿no importan?",
    "β irrigation": "β riego", "β rainfall": "β lluvia", "both = 0": "ambos = 0",
    "one by one: the rectangle": "una por una: el rectángulo",
    "zero fits inside → 'not significant'": "el cero cabe adentro → «no significativo»",
    "together: the ellipse": "juntas: la elipse", "zero falls outside → reject H₀": "el cero queda afuera → se rechaza H₀",
    "The tilt: both estimates move together": "La inclinación: ambas estimaciones se mueven juntas",
    "Full model": "Modelo completo", "Without irrigation + rainfall": "Sin riego + lluvia",
    "One coefficient": "Un coeficiente", "→  t test\n(Act 2)": "→  prueba t\n(Acto 2)",
    "A group of coefficients": "Un grupo de coeficientes", "→  F test\n(this act)": "→  prueba F\n(este acto)",
    "With a single restriction: F = t²": "Con una sola restricción: F = t²",
    "Never add the t's of a group by eye": "Nunca sumes a ojo las t de un grupo",
    "an effect that would matter": "un efecto que sí importaría",
    "not significant": "no significativo", "p < 0.001  ✔ significant": "p < 0.001  ✔ significativo",
    "Significant ≠ important": "Significativo ≠ importante",
    "Book example (401(k) plans): t = −3.25, but +10,000 employees → only −1.3 points":
        "Ejemplo del libro (planes 401(k)): t = −3.25, pero +10 000 empleados → solo −1.3 puntos",
    "● rich soil": "● suelo rico", "● poor soil": "● suelo pobre",
    "Within each soil, the slope is ≈ 0": "Dentro de cada suelo, la pendiente es ≈ 0",
    "MLR.4 broken: a missing variable (soil)": "RLM.4 se rompe: falta una variable (el suelo)",
    "MLR.5: unequal variance also fools it": "RLM.5: la varianza desigual también lo engaña",
    "20 variables unrelated to yield": "20 variables sin relación con el rendimiento",
    "Light = “significant” at 5 %": "Luz = «significativa» al 5 %",
    "P(at least one false alarm) = 1 − 0.95²⁰ ≈ 64 %": "P(al menos una falsa alarma) = 1 − 0.95²⁰ ≈ 64 %",
    "Test enough things and luck will “discover” something": "Prueba suficientes cosas y la suerte «descubrirá» algo",
    "How much changes?": "¿Cuánto cambia?", "coefficient, with units": "coeficiente, con unidades",
    "How precisely?": "¿Con qué precisión?", "standard error · interval": "error estándar · intervalo",
    "How odd if it were luck?": "¿Qué tan raro si fuera suerte?", "t statistic · p-value": "estadístico t · valor-p",
    "Does it matter in practice?": "¿Importa en la práctica?", "size, not only significance": "tamaño, no solo significancia",
    "What must hold?": "¿Qué supuestos lo sostienen?", "assumptions · what is missing": "supuestos · qué falta",
    "Five questions for any regression": "Cinco preguntas para leer cualquier regresión",
    "What you see in a sample\nis a clue, not a verdict.": "Lo que ves en una muestra\nes una pista, no un veredicto.",
}
ES_FRAGMENTS = [
    (" steps", " pasos"), ("critical value", "valor crítico"), ("one tail:", "una cola:"),
    ("df = ∞ (normal)", "gl = ∞ (normal)"), ("df =", "gl ="), (" of 10,000", " de 10,000"),
    ("catch the truth", "atrapan la verdad"), ("miss it", "fallan"), ("width ±", "ancho ±"),
    ("they move together", "se mueven juntas"), ("bar to reach", "valla por superar"),
    ("SSR", "SRC"), ("bar (5 %)", "valla (5 %)"), ("the group matters", "el grupo importa"), ("slope =", "pendiente ="),
]


def tr(s):
    """Translate an on-screen text when LANG == 'ES' (identity for English)."""
    if LANG != "ES":
        return s
    if s in ES_EXACT:
        s = ES_EXACT[s]
    else:
        for a, b in ES_FRAGMENTS:
            s = s.replace(a, b)
    return re.sub(r"(?<=\d),(?=\d{3})", " ", s)     # 10,000 -> 10 000
