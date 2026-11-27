"""¿Es real o es suerte? — video completo en un solo archivo (generado por tools/build_single.py).
Secciones: 1 config · 2 common · 3 a 7 actos 1 a 5."""


# ======================================================================
# SECCIÓN 1: config.py
# ======================================================================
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


# ======================================================================
# SECCIÓN 2: common.py
# ======================================================================
"""
common.py - Reusable pieces: simulation (numpy/scipy, no Manim), drawings
(farmers, farms, sugarcane) and the sync helpers used by every scene.
"""
import numpy as np
from manim import *
from scipy import stats



# ======================================================================
# 1. Simulation (pure numpy: easy to test without rendering)
# ======================================================================
def make_farm(rng, n=3000, beta=0.0):
    """Population of plots: x = kg of fertilizer, y = t/ha of cane."""
    x = rng.uniform(0, X_MAX, n)
    y = INTERCEPT + beta * x + rng.normal(0, SIGMA, n)
    ok = y > 15                      # drop the few absurdly low plots
    return x[ok], y[ok]


def fit(x, y):
    """OLS with one regressor -> (intercept, slope)."""
    b, a = np.polyfit(x, y, 1)
    return a, b


def sample_with_slope(pool, rng, lo, hi, n=N_SAMPLE, tries=200000):
    """Draw samples until the slope falls in [lo, hi] so each scene tells
    the story of its script regardless of render luck."""
    x, y = pool
    for _ in range(tries):
        idx = rng.choice(len(x), n, replace=False)
        a, b = fit(x[idx], y[idx])
        if lo <= b <= hi:
            return x[idx], y[idx], a, b
    raise RuntimeError(f"No sample with slope in [{lo}, {hi}]")


def sim_slopes(rng, reps, n, beta=0.0):
    """OLS slope of `reps` samples of size n (vectorised)."""
    x = rng.uniform(0, X_MAX, (reps, n))
    y = INTERCEPT + beta * x + rng.normal(0, SIGMA, (reps, n))
    xc = x - x.mean(axis=1, keepdims=True)
    yc = y - y.mean(axis=1, keepdims=True)
    return (xc * yc).sum(axis=1) / (xc ** 2).sum(axis=1)


def sim_slopes_se(rng, reps, n, beta=0.0):
    """Slope and its estimated standard error for each sample."""
    x = rng.uniform(0, X_MAX, (reps, n))
    y = INTERCEPT + beta * x + rng.normal(0, SIGMA, (reps, n))
    xc = x - x.mean(axis=1, keepdims=True)
    yc = y - y.mean(axis=1, keepdims=True)
    sxx = (xc ** 2).sum(axis=1)
    b = (xc * yc).sum(axis=1) / sxx
    res = yc - b[:, None] * xc
    se = np.sqrt((res ** 2).sum(axis=1) / (n - 2) / sxx)
    return b, se


def se_theory(n):
    """Standard error of the slope: sigma / (sqrt(n-2) * sd(x)).
    (With random x, n-2 matches the simulation better than n.)"""
    return SIGMA / (np.sqrt(n - 2) * SD_X)


def t_crit(df, level=0.95):
    return float(stats.t.ppf(0.5 + level / 2, df))


def pdf_normal(x, se):
    return np.exp(-(x ** 2) / (2 * se ** 2)) / (se * np.sqrt(2 * np.pi))


# ======================================================================
# 2. Drawings: sugarcane, farms, farmers
# ======================================================================
def stalk(x, y0, h, leaves=3, color=C_TRUE, w=3):
    """One cane stalk (a stem with joints) and `leaves` leaves at the top.
    Returns VGroup(stem, leaves) so the leaves can be animated apart."""
    stem = Line([x, y0, 0], [x, y0 + h, 0], color=color, stroke_width=w)
    joints = VGroup(*[Line([x - .05, y0 + h * k / 5, 0], [x + .05, y0 + h * k / 5, 0],
                           color=color, stroke_width=w) for k in (2, 4)])
    lv = VGroup()
    for k in range(leaves):
        side = -1 if k % 2 == 0 else 1
        base_h = y0 + h * (0.95 - 0.12 * (k // 2))
        lv.add(Line([x, base_h, 0], [x + side * h * 0.45, base_h + h * 0.18, 0],
                    color=color, stroke_width=w))
    return VGroup(VGroup(stem, joints), lv)


def cane_field(width, height, n_stalks, color=C_TRUE, leaves=3, seed=3):
    """A row of cane drawn as a patch of stalks over brown soil.
    .soil, .stalks (list of stalk groups) are exposed as attributes."""
    rng = np.random.default_rng(seed)
    soil = Rectangle(width=width, height=height * 0.28, stroke_width=0,
                     fill_color=C_SOIL, fill_opacity=1)
    soil.move_to([0, -height * 0.36, 0])
    stalks = VGroup()
    h0 = height * 0.62
    cols = max(int(np.ceil(np.sqrt(n_stalks * width / height))), 1)
    rows = int(np.ceil(n_stalks / cols))
    k = 0
    for r in range(rows):
        for c in range(cols):
            if k >= n_stalks:
                break
            x = -width / 2 + (c + 0.5 + rng.uniform(-.2, .2)) * width / cols
            y = -height * 0.5 + height * 0.2 + (rows - 1 - r) * (height * 0.10 / max(rows, 1))
            h = h0 * rng.uniform(0.75, 1.0) * (0.75 + 0.25 * (r + 1) / rows)
            stalks.add(stalk(x, y, h, leaves=leaves, color=color, w=2.5))
            k += 1
    g = VGroup(soil, stalks)
    g.soil, g.stalks = soil, stalks
    return g


def barn(color=C_OBS, scale=1.0):
    """Small red barn with a roof and a door."""
    body = Rectangle(width=1.0, height=0.7, stroke_width=0, fill_color=color, fill_opacity=1)
    roof = Polygon([-0.62, 0.35, 0], [0.62, 0.35, 0], [0, 0.85, 0],
                   stroke_width=0, fill_color="#8B2E31", fill_opacity=1)
    door = Rectangle(width=0.3, height=0.45, stroke_width=0, fill_color=BG, fill_opacity=1)
    door.move_to([0, -0.125, 0])
    return VGroup(body, roof, door).scale(scale)


def sun(radius=0.35):
    disc = Circle(radius=radius, stroke_width=0, fill_color=C_LUCK, fill_opacity=1)
    rays = VGroup(*[Line(UP * (radius + .1), UP * (radius + .28), color=C_LUCK, stroke_width=4)
                    .rotate(k * PI / 4, about_point=ORIGIN) for k in range(8)])
    return VGroup(disc, rays)


def farm(width=4.6, height=2.0, n_stalks=36, color=C_TRUE, leaves=3, seed=3):
    """A farm: cane field + barn + sun. Exposes .field, .barn, .sun."""
    field = cane_field(width, height, n_stalks, color, leaves, seed)
    b = barn(scale=0.9).move_to([width / 2 - 0.55, -height * 0.2, 0])
    s = sun(0.22).move_to([-width / 2 + 0.4, height * 0.45, 0])
    g = VGroup(field, b, s)
    g.field, g.barn, g.sun = field, b, s
    return g


def farmer(color=C_A, scale=1.0):
    """Cartoon farmer made of simple shapes (hat, head, body, arms, legs).
    Exposes .arm (right arm, for waving), .shoulder and .legs."""
    skin = C_SKIN
    head = Circle(radius=0.17, stroke_width=0, fill_color=skin, fill_opacity=1).move_to([0, 0.78, 0])
    brim = Ellipse(width=0.62, height=0.14, stroke_width=0, fill_color=C_LUCK,
                   fill_opacity=1).move_to([0, 0.92, 0])
    crown = Rectangle(width=0.3, height=0.16, stroke_width=0, fill_color=C_LUCK,
                      fill_opacity=1).move_to([0, 1.0, 0])
    body = RoundedRectangle(corner_radius=0.08, width=0.42, height=0.55, stroke_width=0,
                            fill_color=color, fill_opacity=1).move_to([0, 0.38, 0])
    shoulder = np.array([0.2, 0.58, 0])
    arm = Line(shoulder, shoulder + np.array([0.3, -0.25, 0]), color=skin, stroke_width=5)
    arm_l = Line([-0.2, 0.58, 0], [-0.32, 0.3, 0], color=skin, stroke_width=5)
    legs = VGroup(Line([-0.1, 0.1, 0], [-0.12, -0.2, 0], color="#3B2F2F", stroke_width=6),
                  Line([0.1, 0.1, 0], [0.12, -0.2, 0], color="#3B2F2F", stroke_width=6))
    g = VGroup(legs, body, arm_l, head, brim, crown, arm).scale(scale)
    g.arm, g.shoulder, g.legs = arm, shoulder * scale, legs
    return g


def wave(scene, f, times=2, dur=0.35):
    """The farmer waves with the right arm."""
    pivot = f.arm.get_start()
    for _ in range(times):
        scene.play(Rotate(f.arm, 0.9, about_point=pivot), run_time=dur)
        scene.play(Rotate(f.arm, -0.9, about_point=pivot), run_time=dur)


def bubble(text, color, width=2.4, size=26):
    """Speech bubble: rounded box + text (no LaTeX)."""
    txt = Text(tr(text), font_size=size, color=BG, weight=BOLD)
    box = RoundedRectangle(corner_radius=0.18, width=max(width, txt.width + 0.4),
                           height=txt.height + 0.4, stroke_width=0,
                           fill_color=color, fill_opacity=1)
    txt.move_to(box)
    tail = Polygon([-0.12, -box.height / 2, 0], [0.12, -box.height / 2, 0],
                   [-0.25, -box.height / 2 - 0.3, 0], stroke_width=0,
                   fill_color=color, fill_opacity=1)
    return VGroup(box, tail, txt)


# ======================================================================
# 3. Graph pieces
# ======================================================================
def make_axes(width=5.2, height=3.4, y_max=120, y_step=40):
    """Fertilizer vs yield axes (no numbers: no LaTeX needed)."""
    ax = Axes(x_range=[0, X_MAX, 2], y_range=[0, y_max, y_step], x_length=width,
              y_length=height, tips=False,
              axis_config={"color": C_AXIS, "stroke_width": 3, "include_ticks": False})
    xl = Text(tx("fert"), font_size=20, color=C_SOFT).next_to(ax.x_axis, DOWN, buff=0.12)
    yl = Text(tx("yield"), font_size=20, color=C_SOFT).rotate(PI / 2).next_to(ax.y_axis, LEFT, buff=0.12)
    return ax, VGroup(xl, yl)


def cloud(ax, x, y, color, radius=0.07):
    return VGroup(*[Dot(ax.c2p(float(a), float(b)), radius=radius, color=color)
                    for a, b in zip(x, y)])


def line_on(ax, a, b, color, w=5):
    return ax.plot(lambda xx: a + b * xx, x_range=[0, X_MAX], color=color, stroke_width=w)


def slope_line(lo=-3.5, hi=3.5, step=1, length=11.5, y=-2.6, labels=True, color=C_AXIS, size=22):
    """Number line of possible slopes, with hand-made labels."""
    nl = NumberLine(x_range=[lo, hi, step], length=length, include_ticks=False,
                    include_tip=False, color=color, stroke_width=3).move_to(DOWN * abs(y))
    marks = VGroup()
    if labels:
        v = np.arange(np.ceil(lo / step) * step, hi + 1e-9, step)
        marks = VGroup(*[Text(f"{int(a) if float(a).is_integer() else a}", font_size=size, color=C_SOFT)
                         .next_to(nl.n2p(float(a)), DOWN, buff=0.12) for a in v])
    return nl, VGroup(nl, marks)


def bell(nl, se, color=C_LUCK, fill=0.35, peak=2.6, lo=-3.5, hi=3.5, pts=200, pdf=None):
    """Bell drawn on a number line. Its height is normalised to `peak`
    on screen, so a narrow bell (large n) is still visible: what changes is
    its WIDTH, which is the point."""
    xs = np.linspace(lo, hi, pts)
    ys = pdf(xs) if pdf else pdf_normal(xs, se)
    ys = ys / ys.max() * peak
    pts_ = [nl.n2p(float(a)) + UP * float(h) for a, h in zip(xs, ys)]
    return Polygon(nl.n2p(lo), *pts_, nl.n2p(hi), stroke_color=color, stroke_width=5,
                   fill_color=color, fill_opacity=fill)


def hist_bars(nl, vals, lo=-3.5, hi=3.5, bin_=0.25, color=C_LUCK, peak=2.6, ref_se=None):
    """Histogram of slopes. Heights are scaled so a normal bell with sd
    `ref_se` would have height `peak` (all histograms share one scale)."""
    edges = np.arange(lo, hi + 1e-9, bin_)
    dens, _ = np.histogram(vals, bins=edges, density=True)
    ref = pdf_normal(0, ref_se) if ref_se else dens.max()
    unit = nl.get_unit_size()
    bars = VGroup()
    for i, d in enumerate(dens):
        h = max(float(d) / ref * peak, 0.005)
        r = Rectangle(width=bin_ * unit, height=h, stroke_width=1, stroke_color=BG,
                      fill_color=color, fill_opacity=0.85)
        r.move_to(nl.n2p(float(edges[i] + bin_ / 2)) + UP * (h / 2 + 0.02))
        bars.add(r)
    return bars


def tex(latex, plain, size=44, color=C_TEXT):
    """MathTex if LaTeX is installed; otherwise unicode Text."""
    if USE_LATEX:
        return MathTex(latex, color=color).scale(size / 44 * 1.3)
    return Text(plain, font_size=size, color=color)


def label(text, size=26, color=C_TEXT, bold=False, max_w=13.2):
    """Text that never exceeds max_w (Spanish is longer than English)."""
    t = Text(tr(text), font_size=size, color=color, weight=BOLD if bold else NORMAL)
    if t.width > max_w:
        t.scale(max_w / t.width)
    return t


def col(m, x0, x1, y):
    """Fit mobject m inside the column [x0, x1] (shrinking it if needed) and
    centre it there at height y. Use it for any text that sits beside a plot."""
    w = x1 - x0
    if m.width > w:
        m.scale(w / m.width)
    return m.move_to([(x0 + x1) / 2, y, 0])


def card(title, body, color, w=3.6, h=2.0, size=24, pad_r=0.0):
    """Rounded card with a coloured edge: title in bold + body text.
    Title and body are shrunk to fit; pad_r leaves room on the right for an icon."""
    box = RoundedRectangle(corner_radius=0.15, width=w, height=h, stroke_color=color,
                           stroke_width=4, fill_color=BG, fill_opacity=1)
    t1 = Text(tr(title), font_size=size, color=color, weight=BOLD)
    lim = w - 0.4 - pad_r
    if t1.width > lim:
        t1.scale(lim / t1.width)
    t1.move_to(box.get_top() + DOWN * 0.45 + LEFT * pad_r / 2)
    t2 = Text(tr(body), font_size=size - 4, color=C_TEXT, line_spacing=0.9)
    if t2.width > w - 0.4:
        t2.scale((w - 0.4) / t2.width)
    t2.next_to(t1, DOWN, buff=0.25)
    return VGroup(box, t1, t2)


def tick_x(x_pos, color, text, nl, size=22, up=0.0):
    """Vertical marker over a number line, with a label above it."""
    top = nl.n2p(x_pos) + UP * 3.3
    ln = DashedLine(nl.n2p(x_pos), top, color=color, stroke_width=4)
    lb = Text(tr(text), font_size=size, color=color).next_to(top, UP, buff=0.08)
    return VGroup(ln, lb)


# ======================================================================
# 3b. Extra drawings (icons) used from Act 2 on
# ======================================================================
def die(size=0.7, color=C_LUCK, n=5):
    """A die = luck."""
    box = RoundedRectangle(corner_radius=size * 0.18, width=size, height=size, stroke_width=0,
                           fill_color=color, fill_opacity=1)
    d = size * 0.25
    spots = {1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)],
             4: [(-1, 1), (1, 1), (-1, -1), (1, -1)], 5: [(-1, 1), (1, 1), (0, 0), (-1, -1), (1, -1)],
             6: [(-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1)]}[n]
    pips = VGroup(*[Dot([a * d, b * d, 0], radius=size * 0.07, color=BG) for a, b in spots])
    return VGroup(box, pips)


def bulb(on=False, r=0.3, color=C_OBS):
    """Light bulb: lit (rays + fill) = a 'significant' result."""
    glass = Circle(radius=r, stroke_color=color if on else C_AXIS, stroke_width=4,
                   fill_color=color if on else BG, fill_opacity=1 if on else 0.4)
    base = RoundedRectangle(corner_radius=0.03, width=r * 0.9, height=r * 0.5, stroke_width=0,
                            fill_color=C_AXIS, fill_opacity=1).move_to([0, -r * 1.05, 0])
    parts = [glass, base]
    if on:
        for k in range(7):
            a = PI * (0.1 + 0.8 * k / 6)
            u = np.array([np.cos(a), np.sin(a), 0])
            parts.append(Line(u * (r + 0.08), u * (r + 0.22), color=color, stroke_width=4))
    g = VGroup(*parts)
    g.glass = glass
    return g


def raindrop(size=0.4, color=C_EST):
    body = Circle(radius=size * 0.5, stroke_width=0, fill_color=color, fill_opacity=1).move_to([0, -size * 0.15, 0])
    tip = Polygon([0, size * 0.75, 0], [-size * 0.433, size * 0.1, 0], [size * 0.433, size * 0.1, 0],
                  stroke_width=0, fill_color=color, fill_opacity=1)
    return VGroup(body, tip)


def rain_cloud(size=1.0, color=C_SOFT):
    s = size
    puffs = VGroup(Circle(radius=0.28 * s).move_to([-0.3 * s, 0, 0]),
                   Circle(radius=0.36 * s).move_to([0, 0.1 * s, 0]),
                   Circle(radius=0.28 * s).move_to([0.32 * s, 0, 0]),
                   Rectangle(width=0.9 * s, height=0.28 * s).move_to([0.01 * s, -0.1 * s, 0]))
    for p in puffs:
        p.set_fill(color, 1).set_stroke(width=0)
    drops = VGroup(*[Line([x * s, -0.32 * s, 0], [x * s - 0.06 * s, -0.55 * s, 0], color=C_EST, stroke_width=4)
                     for x in (-0.25, 0.0, 0.25)])
    return VGroup(puffs, drops)


def sack(letter="N", color=C_EST, size=1.0):
    """Fertilizer bag with a letter (N, P, ...)."""
    s = size
    body = RoundedRectangle(corner_radius=0.1 * s, width=0.7 * s, height=0.8 * s, stroke_width=0,
                            fill_color=color, fill_opacity=1)
    neck = Polygon([-0.2 * s, 0.4 * s, 0], [0.2 * s, 0.4 * s, 0], [0.28 * s, 0.58 * s, 0], [-0.28 * s, 0.58 * s, 0],
                   stroke_width=0, fill_color=color, fill_opacity=1)
    tie = Line([-0.2 * s, 0.4 * s, 0], [0.2 * s, 0.4 * s, 0], color=BG, stroke_width=3)
    t = Text(letter, font_size=int(30 * s), color=BG, weight=BOLD).move_to([0, -0.05 * s, 0])
    return VGroup(body, neck, tie, t)


def magnifier(r=0.35, color=C_EST):
    ring = Circle(radius=r, stroke_color=color, stroke_width=6, fill_color=color, fill_opacity=0.12)
    d = np.array([np.cos(-PI / 4), np.sin(-PI / 4), 0])
    return VGroup(ring, Line(d * r, d * r * 2.0, color=color, stroke_width=9))


def balance(size=1.0, color=C_AXIS):
    """Balance scale (are two things worth the same?)."""
    s = size
    post = Line([0, -0.6 * s, 0], [0, 0.55 * s, 0], color=color, stroke_width=5)
    base = Polygon([-0.4 * s, -0.62 * s, 0], [0.4 * s, -0.62 * s, 0], [0, -0.45 * s, 0],
                   stroke_width=0, fill_color=color, fill_opacity=1)
    beam = Line([-1.0 * s, 0.55 * s, 0], [1.0 * s, 0.55 * s, 0], color=color, stroke_width=6)
    pans = VGroup()
    for sx in (-1, 1):
        x = sx * s
        pans.add(Line([x, 0.55 * s, 0], [x - 0.3 * s, 0.0, 0], color=color, stroke_width=3),
                 Line([x, 0.55 * s, 0], [x + 0.3 * s, 0.0, 0], color=color, stroke_width=3),
                 Line([x - 0.35 * s, 0.0, 0], [x + 0.35 * s, 0.0, 0], color=color, stroke_width=6))
    return VGroup(post, base, beam, pans)


def badge(ok=True, r=0.2):
    """Round check (green) or cross (red)."""
    c = C_TRUE if ok else C_OBS
    disc = Circle(radius=r, stroke_width=0, fill_color=c, fill_opacity=1)
    if ok:
        mark = VGroup(Line([-0.45 * r, 0, 0], [-0.1 * r, -0.4 * r, 0], color=BG, stroke_width=5),
                      Line([-0.1 * r, -0.4 * r, 0], [0.5 * r, 0.4 * r, 0], color=BG, stroke_width=5))
    else:
        mark = VGroup(Line([-0.4 * r, -0.4 * r, 0], [0.4 * r, 0.4 * r, 0], color=BG, stroke_width=5),
                      Line([-0.4 * r, 0.4 * r, 0], [0.4 * r, -0.4 * r, 0], color=BG, stroke_width=5))
    return VGroup(disc, mark)


def warn(size=0.5, color=C_LUCK):
    tri = Polygon([0, 0.5 * size, 0], [-0.55 * size, -0.4 * size, 0], [0.55 * size, -0.4 * size, 0],
                  stroke_width=0, fill_color=color, fill_opacity=1)
    return VGroup(tri, Text("!", font_size=int(34 * size), color=BG, weight=BOLD).move_to([0, -0.08 * size, 0]))


def plot_tiles(n, w=3.0, h=1.5, color=C_TRUE):
    """A patch of n small squares = n plots measured (symbolic when n is huge)."""
    cols = int(np.ceil(np.sqrt(n * w / h)))
    rows = int(np.ceil(n / cols))
    cell = min(w / cols, h / rows)
    sq = [Square(cell * 0.82, stroke_width=0, fill_color=color, fill_opacity=0.85) for _ in range(n)]
    return VGroup(*sq).arrange_in_grid(rows, cols, buff=cell * 0.18)


def mini_field(width=1.3, height=0.8, color=C_TRUE, n=10, seed=3):
    """Small sugarcane patch used as an icon."""
    return cane_field(width, height, n, color, 2, seed)


# ======================================================================
# Safety net: any Text that is about to appear outside the frame is
# shrunk / pushed back inside (layout was designed by hand; this is the
# last line of defence against a longer Spanish string).
# ======================================================================
def _keep_texts_in_frame(mob, margin=0.25):
    hw = config.frame_width / 2 - margin
    for t in mob.get_family():
        if isinstance(t, Text) and t.submobjects:
            if t.width > 2 * hw:
                t.scale(2 * hw / t.width)
            if t.get_right()[0] > hw:
                t.shift(LEFT * (t.get_right()[0] - hw))
            if t.get_left()[0] < -hw:
                t.shift(RIGHT * (-hw - t.get_left()[0]))


_play_orig = Scene.play


def _safe_play(self, *anims, **kw):
    if "run_time" in kw and getattr(self, "speed", 1.0) != 1.0:
        kw["run_time"] = max(0.15, kw["run_time"] * self.speed)   # self.speed < 1 = snappier animations
    try:
        for a in anims:
            m = getattr(a, "mobject", None)
            if m is not None:
                _keep_texts_in_frame(m)
    except Exception:
        pass
    return _play_orig(self, *anims, **kw)


Scene.play = _safe_play


# ======================================================================
# 4. Sync with your voice
# ======================================================================
def add_voice(scene, sid):
    p = audio_path(sid)
    if p.exists():
        scene.add_sound(str(p))


def wait_until(scene, seconds):
    """Wait until the scene clock reaches `seconds`; if already past, go on
    (the animation is a bit late, never cut)."""
    gap = seconds - scene.time
    if gap > 0:
        scene.wait(gap)


def fade_out(scene, total):
    wait_until(scene, total - FADE)
    for m in scene.mobjects:
        m.clear_updaters()
    if scene.mobjects:
        scene.play(FadeOut(Group(*scene.mobjects)), run_time=FADE)


class Beat:
    """Timeline of one scene.
        b = Beat(self, "2.2")
        b.at("shade", 0.25)    # wait until 25 % of the voice (or your cue)
        ...
        b.end()                # fade-out at voice + COLA
    """
    LATE = []   # (scene, cue, wanted, got) log, used by test_timing.py

    def __init__(self, scene, sid):
        self.s, self.sid = scene, sid
        self.total = scene_seconds(sid)
        add_voice(scene, sid)

    def at(self, name, fraction):
        sec = cue_seconds(self.sid, name, fraction)
        if self.s.time > sec + 0.05:
            Beat.LATE.append((self.sid, name, round(sec, 2), round(self.s.time, 2)))
        wait_until(self.s, sec)

    def end(self):
        fade_out(self.s, self.total)


# ======================================================================
# SECCIÓN 3: act1.py
# ======================================================================
"""
ACT 1 (v2) - Is it real or luck?   ~3:10
Scenes: 1.1 Hook · 1.2 The question · 1.3 Playing God · 1.4 The knob · 1.5 The rigor

Render one scene (low quality, opens the video):   manim -pql act1.py S13PlayGod
Render the whole act in final quality:             manim -qh act1.py -a

Each "VO:" comment says what the voice says at that cue; the animation
starts when the voice reaches that moment (see config.py / README).
"""


class S11Hook(Scene):
    """1.1  Two farmers, one farm, two different answers."""

    def construct(self):
        b = Beat(self, "1.1")
        self.speed = 0.85      # animations a bit faster: your recording is shorter than planned
        rng = np.random.default_rng(SEED)
        pool = make_farm(rng, beta=BETA_ACT1)
        xa, ya, aa, ba = sample_with_slope(pool, rng, 2.7, 3.1)   # "+3 t/ha per kg"
        xb, yb, ab, bb = sample_with_slope(pool, rng, 0.0, 0.4)   # "almost nothing"

        title = label("One valley. Two farmers.", 40, C_TEXT, True).to_edge(UP, buff=0.3)
        farms, axes, farmers = [], [], []
        for sgn, name, col in ((-1, "stall_a", C_A), (1, "stall_b", C_B)):
            fm = farm(width=4.2, height=1.9, n_stalks=30, seed=3 if sgn < 0 else 5)
            fm.move_to([sgn * 3.5, -2.55, 0])
            ax, lab = make_axes(4.4, 2.6)
            g = VGroup(ax, lab).move_to([sgn * 3.5, 0.75, 0])
            nm = label(tx(name), 34, col, True).next_to(g, UP, buff=0.2)
            fr = farmer(col, 0.95).move_to([sgn * 6.35, -3.15, 0])
            farms.append(fm); axes.append((ax, g, nm)); farmers.append(fr)
        (ax_a, g_a, nm_a), (ax_b, g_b, nm_b) = axes
        fm_a, fm_b = farms
        fr_a, fr_b = farmers

        # VO: "Two farmers. The same valley."
        self.play(FadeIn(title, shift=DOWN * 0.2), run_time=1.0)
        self.play(*[LaggedStart(*[GrowFromEdge(s, DOWN) for s in f.field.stalks],
                                lag_ratio=0.03) for f in farms],
                  *[FadeIn(VGroup(f.field.soil, f.barn, f.sun)) for f in farms], run_time=2.2)
        b.at("walk", 0.12)
        fr_a.shift(LEFT * 3), fr_b.shift(RIGHT * 3)
        self.add(fr_a, fr_b)
        self.play(fr_a.animate.shift(RIGHT * 3), fr_b.animate.shift(LEFT * 3), run_time=1.6)
        wave(self, fr_a, 1, 0.3)

        # VO: "Each one measures 20 plots: fertilizer in, tonnes of cane out."
        b.at("points", 0.19)
        na, nb = cloud(ax_a, xa, ya, C_A), cloud(ax_b, xb, yb, C_B)
        self.play(FadeIn(g_a), FadeIn(g_b), FadeIn(nm_a), FadeIn(nm_b), run_time=1.0)
        self.play(LaggedStart(*[FadeIn(d, scale=0.4) for d in list(na) + list(nb)],
                              lag_ratio=0.03), run_time=2.0)

        # VO: "Farmer A runs the numbers..." / "...every kilo adds three tonnes"
        b.at("line_a", 0.30)
        la = line_on(ax_a, aa, ba, C_EST)
        self.play(Create(la), run_time=1.2)
        b.at("claim_a", 0.38)
        bub_a = bubble("+3 t/ha per kg", C_EST).next_to(fr_a, UP, buff=0.1).shift(RIGHT * 0.7)
        self.play(FadeIn(bub_a, scale=0.7), run_time=0.6)
        # VO: "Farmer B runs his..." / "...and says: it hardly does anything"
        b.at("line_b", 0.46)
        lb = line_on(ax_b, ab, bb, C_EST)
        self.play(Create(lb), run_time=1.2)
        b.at("claim_b", 0.55)
        bub_b = bubble("almost nothing", C_EST).next_to(fr_b, UP, buff=0.1).shift(LEFT * 0.7)
        self.play(FadeIn(bub_b, scale=0.7), run_time=0.6)

        # VO: "So how can two honest farmers..."
        b.at("question", 0.69)
        q = label("?", 120, C_OBS, True).move_to([0, 0.5, 0])
        self.play(FadeIn(q, scale=0.3), run_time=0.7)
        b.at("pulse", 0.76)
        self.play(Indicate(q, scale_factor=1.3, color=C_OBS), run_time=1.0)
        # VO: "...maybe it's just an illusion"
        b.at("pulse2", 0.94)
        self.play(Indicate(q, scale_factor=1.4, color=C_OBS), run_time=1.0)
        b.end()


class S12Question(Scene):
    """1.2  Each saw a small piece; the whole farm has a true effect we can't see."""

    def construct(self):
        b = Beat(self, "1.2")
        self.speed = 0.9      # animations a bit faster: your recording is shorter than planned
        rng = np.random.default_rng(SEED + 1)
        pool = make_farm(rng, beta=BETA_ACT1)
        xs, ys, a, bs = sample_with_slope(pool, rng, 2.0, 2.8)

        ax, lab = make_axes(5.8, 3.6)
        g = VGroup(ax, lab).move_to([-2.9, 0.4, 0])
        field = farm(width=5.0, height=2.6, n_stalks=60, seed=9).move_to([4.0, 0.4, 0])
        pop = cloud(ax, pool[0][:350], pool[1][:350], C_DOT, 0.045).set_opacity(0.35)
        samp = cloud(ax, xs, ys, C_LUCK, 0.09)

        # VO: "The answer is uncomfortable: we never see the whole farm."
        b.at("points", 0.04)
        self.play(FadeIn(g), FadeIn(field), run_time=1.0)
        # VO: "Each farmer saw a small piece"
        b.at("sample", 0.18)
        marks = VGroup(*[Circle(radius=0.11, color=C_LUCK, stroke_width=4)
                         .move_to(field.field.stalks[i].get_center() + UP * 0.1)
                         for i in rng.choice(len(field.field.stalks), 20, replace=False)])
        self.play(LaggedStart(*[FadeIn(d, scale=0.4) for d in samp], lag_ratio=0.04),
                  LaggedStart(*[Create(m) for m in marks], lag_ratio=0.04), run_time=2.0)
        self.play(Create(line_on(ax, a, bs, C_EST)), run_time=1.0)
        # VO: "The real farm has thousands of plots"
        b.at("legend", 0.30)
        t1 = label(tx("you_see"), 24, C_LUCK).next_to(ax, UP, buff=0.15).align_to(ax, LEFT)
        t2 = label(tx("whole_farm"), 24, C_SOFT).next_to(field, UP, buff=0.15)
        self.play(FadeIn(t1), FadeIn(t2), LaggedStart(*[FadeIn(d) for d in pop], lag_ratio=0.005),
                  run_time=2.0)
        # VO: "...and somewhere, a true effect exists"
        b.at("truth", 0.38)
        tl = line_on(ax, INTERCEPT, BETA_ACT1, C_TRUE, 6)
        tq = label(tx("true_q"), 28, C_TRUE, True).next_to(ax, DOWN, buff=0.85)
        self.play(Create(tl), FadeIn(tq), run_time=1.4)
        # VO: "A single exact number."
        b.at("pulse_truth", 0.43)
        self.play(Indicate(tl, color=C_TRUE), run_time=1.0)
        # VO: "All we have are samples. Pieces. And pieces fluctuate."
        b.at("pulse_sample", 0.55)
        self.play(Indicate(samp, color=C_LUCK), run_time=1.0)
        # VO: "...is it real... or did luck invent it?"
        b.at("final", 0.88)
        q = VGroup(label("real…", 52, C_TRUE, True), label("or luck?", 52, C_LUCK, True)
                   ).arrange(RIGHT, buff=0.35).to_edge(DOWN, buff=0.35)
        self.play(FadeIn(q, shift=UP * 0.2), run_time=1.0)
        b.end()


class S13PlayGod(Scene):
    """1.3  We build a farm where fertilizer does NOTHING and sample it again and again."""

    def construct(self):
        b = Beat(self, "1.3")
        self.speed = 0.5      # animations a bit faster: your recording is shorter than planned
        rng = np.random.default_rng(SEED + 2)
        pool = make_farm(rng, beta=0.0)
        se = se_theory(N_SAMPLE)
        nl, nl_g = slope_line(y=-2.7)
        cap = label(tx("slope_axis"), 22, C_SOFT).next_to(nl_g, DOWN, buff=0.12)

        field = cane_field(3.4, 1.9, 36, seed=11).move_to([-5.0, 1.7, 0])
        ax, lab = make_axes(5.6, 2.3)
        g = VGroup(ax, lab).move_to([1.0, 1.5, 0])

        # VO: "Let's cheat. We play God."
        b.at("god", 0.01)
        title = label("A farm where fertilizer does nothing", 34, C_TRUE, True).to_edge(UP, buff=0.3)
        self.play(FadeIn(field), FadeIn(title, shift=DOWN * 0.2), run_time=1.2)
        # VO: "In this farm, fertilizer is useless"
        b.at("title", 0.07)
        flat = line_on(ax, INTERCEPT, 0.0, C_TRUE, 6)
        zero = label(tx("true0"), 24, C_TRUE, True).next_to(ax, DOWN, buff=0.75)
        self.play(FadeIn(g), Create(flat), FadeIn(zero), run_time=1.2)
        # VO: "Now let's take a sample of 20 plots"
        b.at("axes", 0.20)
        self.play(FadeIn(nl_g), FadeIn(cap), run_time=0.8)

        balls = VGroup()

        def take(x, y, a, bb, color=C_LUCK):
            pts = cloud(ax, x, y, C_DOT, 0.08)
            ln = line_on(ax, a, bb, C_EST)
            self.play(Indicate(field.stalks, scale_factor=1.04, color=C_LUCK),
                      LaggedStart(*[FadeIn(d, scale=0.4) for d in pts], lag_ratio=0.03), run_time=1.1)
            self.play(Create(ln), run_time=0.6)
            ball = Dot(ax.c2p(5, a + 5 * bb), radius=0.13, color=C_OBS)
            self.play(FadeIn(ball, scale=0.5), run_time=0.2)
            self.play(ball.animate.move_to(nl.n2p(float(bb)) + UP * 0.14).set_color(color),
                      FadeOut(pts), FadeOut(ln), run_time=0.9)
            balls.add(ball)

        # VO: "Look: it comes out positive." / "Another: negative." / "near zero" / "big"
        for name, frac, lo, hi in (("m1", 0.24, 0.7, 1.4), ("m2", 0.35, -1.4, -0.7),
                                   ("m3", 0.40, -0.15, 0.15), ("m4", 0.47, 1.9, 2.5)):
            b.at(name, frac)
            take(*sample_with_slope(pool, rng, lo, hi))
        # VO: "By luck. Only by luck."
        b.at("extra", 0.53)
        extra = sim_slopes(rng, 14, N_SAMPLE)
        dots = VGroup(*[Dot(nl.n2p(float(np.clip(v, -3.3, 3.3))) + UP * 0.14, radius=0.1, color=C_LUCK)
                        for v in extra])
        self.play(LaggedStart(*[FadeIn(d, shift=DOWN * 0.8) for d in dots], lag_ratio=0.12), run_time=2.0)
        # VO: "A hundred samples... a thousand... ten thousand"
        allv = sim_slopes(rng, 10000, N_SAMPLE)
        h100 = hist_bars(nl, allv[:100], ref_se=se)
        h1k = hist_bars(nl, allv[:1000], ref_se=se)
        h10k = hist_bars(nl, allv, ref_se=se)
        b.at("h100", 0.60)
        self.play(FadeOut(g), FadeOut(zero), FadeOut(flat), FadeOut(field), FadeOut(balls), FadeOut(dots),
                  FadeOut(title), run_time=0.7)
        cnt = label(f"100 {tx('samples')}", 34, C_LUCK, True).move_to([0, 2.7, 0])
        self.play(FadeIn(h100), FadeIn(cnt), run_time=1.0)
        b.at("h1000", 0.65)
        cnt2 = label(f"1,000 {tx('samples')}", 34, C_LUCK, True).move_to(cnt)
        self.play(ReplacementTransform(h100, h1k), ReplacementTransform(cnt, cnt2), run_time=0.9)
        b.at("h10000", 0.67)
        cnt3 = label(f"10,000 {tx('samples')}", 34, C_LUCK, True).move_to(cnt)
        self.play(ReplacementTransform(h1k, h10k), ReplacementTransform(cnt2, cnt3), run_time=0.9)
        # VO: "most pile up in the middle" / "fewer and fewer toward the sides"
        b.at("center", 0.75)
        self.play(Indicate(h10k[NBINS_MID - 2:NBINS_MID + 2], color=C_TRUE), run_time=1.2)
        b.at("tails", 0.78)
        self.play(Indicate(VGroup(h10k[:6], h10k[-6:]), color=C_OBS), run_time=1.2)
        # VO: "That bell is the map of luck"
        b.at("bell", 0.83)
        bl = bell(nl, se, C_LUCK, 0.18)
        bl_t = label(tx("luck_map"), 36, C_LUCK, True).move_to([0, 3.0, 0])
        self.play(Create(bl), FadeOut(cnt3), FadeIn(bl_t), run_time=1.6)
        b.end()


NBINS_MID = 14   # middle bin of the histogram (-3.5..3.5 in steps of 0.25)


class S14Knob(Scene):
    """1.4  The knob: more plots -> narrower luck. The farm itself fills with cane."""

    def construct(self):
        b = Beat(self, "1.4")
        self.speed = 0.9      # animations a bit faster: your recording is shorter than planned
        nl, nl_g = slope_line(y=-2.7)
        cap = label(tx("slope_axis"), 22, C_SOFT).next_to(nl_g, DOWN, buff=0.12)
        backdrop = RoundedRectangle(corner_radius=0.2, width=6.0, height=2.9, stroke_width=0,
                                    fill_color="#2E3B24", fill_opacity=1).move_to([-3.6, 1.9, 0])
        fields = {n: cane_field(5.4, 2.5, m, leaves=lv, seed=4).move_to(backdrop)
                  for n, m, lv in ((10, 8, 1), (50, 36, 2), (500, 100, 3))}
        n_lbl = lambda n: label(f"n = {n} {tx('plots')}", 32, C_SE, True).move_to([3.4, 2.7, 0])
        se_lbl = lambda n: label(f"{tx('luck_up_to')}{1.96 * se_theory(n):.1f}", 28, C_SE
                                 ).move_to([3.4, 1.9, 0])
        bells = {n: bell(nl, se_theory(n), C_LUCK, 0.35) for n in (10, 50, 500)}

        def switch(frm, to, cur, color):
            self.play(
                FadeOut(fields[frm].stalks), ReplacementTransform(bells[frm], bells[to]),
                backdrop.animate.set_fill(color), run_time=0.5)
            self.play(LaggedStart(*[GrowFromEdge(s, DOWN) for s in fields[to].stalks],
                                  lag_ratio=0.01), run_time=1.3)

        # VO: "But there's a knob that changes everything"
        b.at("bell", 0.06)
        self.add(nl_g, cap)
        cur_n, cur_s = n_lbl(10), se_lbl(10)       # one copy only (it used to be created twice)
        self.play(FadeIn(backdrop), FadeIn(fields[10]), Create(bells[10]),
                  FadeIn(cur_n), FadeIn(cur_s), run_time=1.5)
        # VO: "Let's go up to 50: it tightens"
        b.at("up50", 0.34)
        n2, s2 = n_lbl(50), se_lbl(50)
        switch(10, 50, 10, "#245A33")
        self.play(ReplacementTransform(cur_n, n2), ReplacementTransform(cur_s, s2), run_time=0.5)
        # VO: "Up to 500... almost a thread"
        b.at("up500", 0.45)
        n3, s3 = n_lbl(500), se_lbl(500)
        switch(50, 500, 50, "#1B7A3E")
        self.play(ReplacementTransform(n2, n3), ReplacementTransform(s2, s3), run_time=0.5)
        # VO: "See what it means? With little data... pure noise"
        b.at("back10", 0.56)
        txt = label("little data → a slope can be pure noise", 28, C_OBS, True).move_to([0, 0.3, 0])
        self.play(FadeIn(txt, shift=UP * 0.2), Indicate(bells[500], color=C_OBS), run_time=1.2)
        # VO: "With lots of data, even a small slope stands out"
        b.at("back500", 0.66)
        txt2 = label("lots of data → even a small slope stands out", 28, C_TRUE, True).move_to(txt)
        self.play(ReplacementTransform(txt, txt2), run_time=0.8)
        # VO: "Data doesn't hand you the truth. It hands you less uncertainty."
        b.at("phrase", 0.75)
        self.play(FadeOut(VGroup(backdrop, fields[500].stalks, fields[10].soil, n3, s3, txt2)),
                  FadeOut(bells[500]), FadeOut(nl_g), FadeOut(cap), run_time=0.8)
        ph = label(tx("less_unc"), 42, C_TEXT, True).move_to(ORIGIN)
        self.play(Write(ph), run_time=2.4)
        b.end()


class S15Rigor(Scene):
    """1.5  The formula in one line + the bridge back to 'your' slope."""

    def construct(self):
        b = Beat(self, "1.5")
        self.speed = 0.7      # animations a bit faster: your recording is shorter than planned
        se = se_theory(N_SAMPLE)
        if USE_LATEX:
            f = MathTex(r"\hat{\beta}_j", r"\sim", r"\mathrm{Normal}\big(", r"\beta_j", r",\;",
                        r"\mathrm{Var}(\hat{\beta}_j)", r"\big)").scale(1.5)
            f.set_color(C_TEXT)
            f[0].set_color(C_EST); f[3].set_color(C_TRUE); f[5].set_color(C_SE)
        else:
            f = Text("β̂ⱼ ~ Normal(βⱼ, Var(β̂ⱼ))", font_size=48, color=C_TEXT)
        f.move_to([0, 0.8, 0])
        expl = label(tx("formula_expl"), 30, C_SOFT).next_to(f, DOWN, buff=0.7)
        note = label(tx("note_mlr6"), 22, C_SOFT).to_edge(DOWN, buff=0.4)

        # VO: "Economists wrote this in a single line"
        b.at("formula", 0.04)
        self.play(Write(f), run_time=2.0)
        # VO: "the slope you see is..."
        b.at("expl", 0.10)
        self.play(FadeIn(expl), run_time=0.8)
        b.at("pulse_beta", 0.13)
        self.play(Indicate(f[0], color=C_EST) if USE_LATEX else Indicate(f), run_time=0.8)
        b.at("pulse_true", 0.16)
        if USE_LATEX:
            self.play(Indicate(f[3], color=C_TRUE), run_time=0.8)
        b.at("pulse_se", 0.20)
        if USE_LATEX:
            self.play(Indicate(f[5], color=C_SE), run_time=0.8)
        # VO: "...as long as the model's errors behave"
        b.at("note", 0.34)
        self.play(FadeIn(note), run_time=0.8)
        # VO (bridge): "Now go back to your sample"
        b.at("leave", 0.65)
        self.play(FadeOut(VGroup(f, expl, note)), run_time=0.8)
        nl, nl_g = slope_line(y=-2.7)
        bl = bell(nl, se, C_LUCK, 0.3)
        self.play(FadeIn(nl_g), Create(bl), run_time=1.2)
        b.at("your", 0.71)
        mk = tick_x(YOUR_SLOPE, C_OBS, tx("your_slope"), nl, 28)
        dot = Dot(nl.n2p(YOUR_SLOPE), radius=0.15, color=C_OBS)
        self.play(Create(mk), FadeIn(dot, scale=0.5), run_time=1.2)
        # VO: "Is it one of those luck produces… or is it real?"
        b.at("question", 0.82)
        q = label(tx("q_luck_real"), 54, C_TEXT, True).move_to([0, 3.4, 0])
        self.play(FadeIn(q, shift=DOWN * 0.2), run_time=0.8)
        b.at("pulse_dot", 0.89)
        self.play(Indicate(dot, scale_factor=2, color=C_OBS), run_time=1.0)
        b.end()


# ======================================================================
# SECCIÓN 4: act2.py
# ======================================================================
"""
ACT 2 - How rare is what I saw?   ~3:20   (Wooldridge §4.2)
Scenes: 2.1 steps of luck (t) · 2.2 the p-value as an area · 2.3 the 5 % rule
        2.4 degrees of freedom · 2.5 what the p-value does NOT say

Setup: n = 20 plots, 1 regressor -> 18 degrees of freedom.
Your slope (2.3 t/ha per kg) is 2.35 standard errors from zero; p ≈ 0.03.

Render: manim -pql act2.py S22PValue      |      manim -qh act2.py -a
"""

N, DF = N_SAMPLE, N_SAMPLE - 2
SE = se_theory(N)                        # ≈ 0.98 t/ha per kg
T_OBS = YOUR_SLOPE / SE                  # ≈ 2.35
P_OBS = 2 * stats.t.sf(T_OBS, DF)        # ≈ 0.03
T_CRIT = t_crit(DF)                      # 2.10


def t_pdf(se, df):
    return lambda xs: stats.t.pdf(np.asarray(xs) / se, df)


def region(nl, se, a, b, df, color, peak=2.6, opacity=0.65):
    """Area under the t density between slopes a and b (on number line nl)."""
    xs = np.linspace(a, b, 60)
    scale = peak / stats.t.pdf(0, df)
    pts = [nl.n2p(float(x)) + UP * float(stats.t.pdf(x / se, df) * scale) for x in xs]
    return Polygon(nl.n2p(a), *pts, nl.n2p(b), stroke_width=0, fill_color=color,
                   fill_opacity=opacity)


class S21Steps(Scene):
    """2.1  Measure the distance to zero in 'steps of luck' (standard errors)."""

    def construct(self):
        b = Beat(self, "2.1")
        nl, nl_g = slope_line(-5, 5, 1, y=-2.7)
        cap = label(tx("slope_axis"), 22, C_SOFT).next_to(nl_g, DOWN, buff=0.12)
        bl = bell(nl, SE, C_LUCK, 0.3, lo=-5, hi=5, pdf=t_pdf(SE, DF))
        zero = DashedLine(nl.n2p(0), nl.n2p(0) + UP * 3.4, color=C_TRUE, stroke_width=4)
        zl = label("no effect (0)", 24, C_TRUE).next_to(zero, UP, buff=0.08)

        # VO: "My slope was +2.3 t/ha per kg. Did luck make it?"
        b.at("bell", 0.02)
        head = label("Where did the red mark end up?", 36, C_TEXT, True).to_edge(UP, buff=0.3)
        fm = farmer(C_EST, 0.8).move_to([-6.2, -1.5, 0])
        bq = bubble("luck?", C_LUCK, 1.4, 24).move_to([-5.6, -0.35, 0])
        self.play(FadeIn(nl_g), FadeIn(cap), Create(bl), Create(zero), FadeIn(zl),
                  FadeIn(head), FadeIn(fm), FadeIn(bq), run_time=1.8)
        # VO: "We need a ruler: the standard error is the size of one step of luck"
        b.at("ruler", 0.20)
        ticks = VGroup(); nums = VGroup()
        for k in range(-4, 5):
            if k == 0:
                continue
            ticks.add(Line(nl.n2p(k * SE), nl.n2p(k * SE) + UP * 0.35, color=C_SE, stroke_width=5))
            nums.add(label(str(abs(k)), 22, C_SE, True).next_to(nl.n2p(k * SE) + UP * 0.35, UP, buff=0.05))
        brace_t = label("1 step of luck = 1 standard error", 26, C_SE, True, max_w=8.0).move_to([0.5, 3.0, 0])
        dice = die(0.5, C_LUCK, 5).next_to(brace_t, LEFT, buff=0.3)
        self.play(LaggedStart(*[Create(t) for t in ticks], lag_ratio=0.08), FadeIn(nums),
                  FadeIn(brace_t), FadeIn(dice), FadeOut(bq), run_time=2.0)
        # VO: "Now slide your slope in: how many steps from zero?"
        b.at("slide", 0.42)
        v = ValueTracker(0.0)
        mark = always_redraw(lambda: VGroup(
            DashedLine(nl.n2p(v.get_value()), nl.n2p(v.get_value()) + UP * 2.2, color=C_OBS, stroke_width=5),
            Dot(nl.n2p(v.get_value()) + UP * 2.2, radius=0.13, color=C_OBS)))
        counter = always_redraw(lambda: label(f"{v.get_value() / SE:.2f} steps", 40, C_OBS, True
                                              ).move_to([4.6, 1.8, 0]))
        self.add(mark, counter)
        self.play(v.animate.set_value(YOUR_SLOPE), run_time=4.0, rate_func=smooth)
        # VO: "2.35 steps. That number is the t statistic."
        b.at("t", 0.70)
        tt = col(label(f"t = {T_OBS:.2f}", 56, C_OBS, True), -6.7, -2.2, 1.95)
        self.play(FadeIn(tt, scale=0.6), Indicate(counter, color=C_OBS), run_time=1.2)
        b.at("explain", 0.85)
        ex = col(label("t = estimate ÷ standard error", 30, C_TEXT), -6.7, -2.2, 1.0)
        self.play(FadeIn(ex), run_time=0.8)
        b.end()


class S22PValue(Scene):
    """2.2  The p-value is the area of the tails: how often luck reaches this far."""

    def construct(self):
        b = Beat(self, "2.2")
        rng = np.random.default_rng(SEED + 4)
        nl, nl_g = slope_line(-5, 5, 1, length=7.4, y=-2.7)
        nl_g.shift(LEFT * 2.9)
        bl = bell(nl, SE, C_LUCK, 0.25, lo=-5, hi=5, pdf=t_pdf(SE, DF))
        mk = tick_x(YOUR_SLOPE, C_OBS, tx("your_slope"), nl, 24)
        tail_r = region(nl, SE, YOUR_SLOPE, 5, DF, C_OBS)
        tail_l = region(nl, SE, -5, -YOUR_SLOPE, DF, C_OBS)

        # VO: "If there were no effect, how often would luck reach this far?"
        b.at("setup", 0.02)
        mk_l = DashedLine(nl.n2p(-YOUR_SLOPE), nl.n2p(-YOUR_SLOPE) + UP * 3.3, color=C_OBS, stroke_width=3)
        self.play(FadeIn(nl_g), Create(bl), Create(mk), Create(mk_l), run_time=1.6)
        # VO: "Shade both tails: as far or farther than 2.35 steps, either way"
        b.at("shade", 0.12)
        self.play(FadeIn(tail_r), FadeIn(tail_l), run_time=1.4)
        plab = label(f"p ≈ {P_OBS:.2f}", 52, C_OBS, True).move_to([-2.9, 3.3, 0])
        # VO: "Let's count: 10,000 samples from a world with no effect"
        b.at("world", 0.30)
        side = col(label("A world with no effect", 28, C_TRUE, True), 1.6, 6.8, 3.3)
        world = mini_field(1.8, 0.8, C_TRUE, 14).move_to([4.2, 2.45, 0])
        cells = VGroup(*[Square(0.27, stroke_width=1, stroke_color=BG, fill_color=C_LUCK, fill_opacity=0.5)
                         for _ in range(100)]).arrange_in_grid(10, 10, buff=0.04).move_to([4.2, 0.0, 0])
        self.play(FadeIn(side), FadeIn(world), LaggedStart(*[FadeIn(c) for c in cells], lag_ratio=0.01), run_time=2.0)
        # simulation: share of samples at least as extreme
        bb, se_hat = sim_slopes_se(rng, 10000, N, 0.0)
        k = int(np.sum(np.abs(bb / se_hat) >= T_OBS))
        # VO: "...about 3 in every 100 get as far as yours"
        b.at("count", 0.50)
        n_red = int(round(k / 100))
        reds = [cells[i] for i in range(n_red)]
        self.play(*[c.animate.set_fill(C_OBS, 1) for c in reds], run_time=1.2)
        cn = col(label(f"{k:,} of 10,000", 34, C_OBS, True), 1.6, 6.8, -1.95)
        self.play(FadeIn(cn, shift=UP * 0.2), run_time=0.8)
        # VO: "That fraction is the p-value"
        b.at("p", 0.70)
        self.play(FadeIn(plab, scale=0.6), run_time=1.0)
        b.at("pulse", 0.88)
        self.play(Indicate(VGroup(tail_r, tail_l), color=C_OBS), Indicate(plab, color=C_OBS), run_time=1.2)
        b.end()


class S23Rule(Scene):
    """2.3  The 5 % rule is a decision, not a law of nature (and one vs two tails)."""

    def construct(self):
        b = Beat(self, "2.3")
        nl, nl_g = slope_line(-5, 5, 1, y=-2.7)
        bl = bell(nl, SE, C_LUCK, 0.25, lo=-5, hi=5, pdf=t_pdf(SE, DF))
        crit = T_CRIT * SE
        lines = VGroup(*[DashedLine(nl.n2p(s * crit), nl.n2p(s * crit) + UP * 3.1, color=C_LUCK, stroke_width=5)
                         for s in (-1, 1)])
        ll = label(f"t = ±{T_CRIT:.2f}", 28, C_LUCK, True).move_to(nl.n2p(crit) + UP * 3.5 + RIGHT * 0.2)
        v = ValueTracker(1.2)
        mk = always_redraw(lambda: VGroup(
            DashedLine(nl.n2p(v.get_value()), nl.n2p(v.get_value()) + UP * 2.2, color=C_OBS, stroke_width=5),
            Dot(nl.n2p(v.get_value()) + UP * 2.2, radius=0.13, color=C_OBS)))

        def verdict():
            rej = abs(v.get_value()) / SE > T_CRIT
            return label("Reject: luck is an unlikely story" if rej else "Can't reject: luck explains it",
                         32, C_OBS if rej else C_SOFT, True, max_w=11.0).move_to([0.4, 3.45, 0])

        light = always_redraw(lambda: bulb(abs(v.get_value()) / SE > T_CRIT, 0.25, C_OBS).move_to([-6.3, 3.35, 0]))

        vd = always_redraw(verdict)

        # VO: "Scientists agree on a limit: tolerate 1 false alarm in 20"
        b.at("lines", 0.04)
        five = col(label("5 %: tolerate 1 false alarm in 20", 28, C_LUCK), -6.7, -0.9, 1.95)
        twenty = VGroup(*[Dot(radius=0.12, color=C_OBS if k == 0 else C_AXIS) for k in range(20)]
                        ).arrange(RIGHT, buff=0.1)
        twenty = col(twenty, -6.7, -0.9, 1.35)
        self.play(FadeIn(nl_g), Create(bl), Create(lines), FadeIn(ll), FadeIn(five), FadeIn(twenty), run_time=1.8)
        # VO: "Drag the mark: the verdict flips when it crosses the line"
        b.at("drag", 0.25)
        self.add(mk, vd, light)
        self.play(v.animate.set_value(YOUR_SLOPE + 0.7), run_time=3.5, rate_func=linear)
        self.play(v.animate.set_value(YOUR_SLOPE), run_time=1.0)
        # VO: "Your slope: 2.35 > 2.10 -> reject"
        b.at("yours", 0.45)
        self.play(Indicate(vd, color=C_OBS), run_time=1.0)
        # VO: "Careful: if fertilizer could never lower the yield, the test has one tail"
        b.at("onetail", 0.62)
        self.play(FadeOut(five), FadeOut(twenty), run_time=0.4)
        cover = Rectangle(width=nl.n2p(0)[0] - nl.n2p(-5)[0], height=3.4, stroke_width=0,
                          fill_color=BG, fill_opacity=0.88)
        cover.move_to([(nl.n2p(-5)[0] + nl.n2p(0)[0]) / 2, nl.n2p(0)[1] + 1.7, 0])
        tail = region(nl, SE, YOUR_SLOPE, 5, DF, C_OBS)
        p1 = col(label(f"one tail: p = {P_OBS:.2f} ÷ 2 = {P_OBS / 2:.3f}", 32, C_OBS, True), -6.7, -0.5, 1.95)
        self.play(FadeIn(cover), FadeIn(tail), FadeIn(p1), run_time=1.4)
        b.at("sign", 0.82)
        q = col(label("Did you know the sign beforehand?", 30, C_TEXT), -6.7, -0.5, 1.2)
        self.play(FadeIn(q), run_time=0.8)
        b.end()


class S24DF(Scene):
    """2.4  Degrees of freedom: with few data the 'ruler' is also uncertain."""

    def construct(self):
        b = Beat(self, "2.4")
        nl, nl_g = slope_line(-5, 5, 1, y=-2.7)
        cap = label("t (steps of luck)", 22, C_SOFT).next_to(nl_g, DOWN, buff=0.12)
        scale = 2.6 / stats.norm.pdf(0)

        def curve(df, color=C_LUCK, fill=0.25, w=5):
            xs = np.linspace(-5, 5, 200)
            ys = (stats.norm.pdf(xs) if df is None else stats.t.pdf(xs, df)) * scale
            pts = [nl.n2p(float(x)) + UP * float(y) for x, y in zip(xs, ys)]
            return Polygon(nl.n2p(-5), *pts, nl.n2p(5), stroke_color=color, stroke_width=w,
                           fill_color=color, fill_opacity=fill)

        def crit_lines(df):
            c = stats.norm.ppf(0.975) if df is None else t_crit(df)
            return VGroup(*[DashedLine(nl.n2p(s * c), nl.n2p(s * c) + UP * 2.4, color=C_OBS, stroke_width=4)
                            for s in (-1, 1)])

        def head(df):
            c = stats.norm.ppf(0.975) if df is None else t_crit(df)
            name = "df = ∞ (normal)" if df is None else f"df = {df}"
            return VGroup(label(name, 40, C_SE, True), label(f"critical value = {c:.2f}", 30, C_OBS, True)
                          ).arrange(DOWN, buff=0.15).move_to([-3.7, 2.8, 0])

        def plots_for(df):
            n_ = df + 2
            tl = plot_tiles(min(n_, 60), 2.6, 1.0, C_TRUE).move_to([4.8, 3.0, 0])
            tx_ = label(f"n = {n_}", 26, C_TRUE, True).next_to(tl, DOWN, buff=0.15)
            return VGroup(tl, tx_)

        # VO: "The standard error is also an estimate: it carries uncertainty"
        b.at("slider", 0.04)
        ref = curve(None, C_SOFT, 0.0, 3)
        cur, cl, hd = curve(2), crit_lines(2), head(2)
        pl = plots_for(2)
        self.play(FadeIn(nl_g), FadeIn(cap), Create(ref), Create(cur), Create(cl), FadeIn(hd), FadeIn(pl), run_time=1.8)
        # VO: "With little data the tails are heavy and the bar is higher"
        b.at("df5", 0.30)
        for df, frac in ((5, 0.30), (18, 0.55), (100, 0.80)):
            b.at(f"df{df}", frac)
            nc, ncl, nh, npl = curve(df), crit_lines(df), head(df), plots_for(df)
            self.play(ReplacementTransform(cur, nc), ReplacementTransform(cl, ncl),
                      ReplacementTransform(hd, nh), ReplacementTransform(pl, npl), run_time=1.2)
            cur, cl, hd, pl = nc, ncl, nh, npl
        # VO: "With lots of data it's practically the normal"
        b.at("normal", 0.90)
        self.play(Indicate(ref, color=C_TEXT), run_time=1.2)
        b.end()


class S25NotSaid(Scene):
    """2.5  What the p-value does NOT say."""

    def construct(self):
        b = Beat(self, "2.5")

        def cross(box):
            c = box.get_corner(UR) + DL * 0.45 + LEFT * 0.0
            return VGroup(Line(c + UL * .25, c + DR * .25, color=C_OBS, stroke_width=9),
                          Line(c + DL * .25, c + UR * .25, color=C_OBS, stroke_width=9))

        def check(box):
            c = box.get_corner(UR) + DL * 0.45
            return VGroup(Line(c + LEFT * .22, c + DOWN * .12 + LEFT * .08, color=C_TRUE, stroke_width=9),
                          Line(c + DOWN * .12 + LEFT * .08, c + UR * .24, color=C_TRUE, stroke_width=9))

        head1 = col(label("What a p-value is NOT", 36, C_OBS, True), -6.7, -0.5, 3.4)
        head2 = col(label("What a p-value IS", 36, C_TRUE, True), 0.5, 6.7, 3.4)
        c1 = card("✗  \"97 % chance it's real\"", "p = 0.03 is not the\nprobability the effect exists", C_OBS, 6.1, 2.1, 26, 0.7).move_to([-3.6, 1.5, 0])
        c2 = card("✗  \"big p → no effect\"", "Not rejecting is not accepting:\nsilence, not innocence", C_OBS, 6.1, 2.1, 26, 0.7).move_to([-3.6, -0.9, 0])
        c3 = card("✓  how odd the data are", "if only luck were at work,\nhow often would we see this?", C_TRUE, 6.1, 2.1, 26, 0.7).move_to([3.6, 1.5, 0])
        c4 = card("✓  a number to read with a size", "always together with the\nestimate and its interval", C_TRUE, 6.1, 2.1, 26, 0.7).move_to([3.6, -0.9, 0])


        # VO: "What does 'p = 0.03' not say?"
        b.at("h1", 0.04)
        self.play(FadeIn(head1), run_time=0.6)
        b.at("c1", 0.12)
        self.play(FadeIn(c1, shift=UP * 0.2), run_time=0.8)
        self.play(Create(cross(c1[0])), run_time=0.5)
        b.at("c2", 0.40)
        self.play(FadeIn(c2, shift=UP * 0.2), run_time=0.8)
        self.play(Create(cross(c2[0])), run_time=0.5)
        # VO: "What it does say: how odd would this be if it were only luck"
        b.at("h2", 0.62)
        self.play(FadeIn(head2), FadeIn(c3, shift=UP * 0.2), run_time=1.0)
        self.play(Create(check(c3[0])), run_time=0.5)
        b.at("c4", 0.78)
        self.play(FadeIn(c4, shift=UP * 0.2), run_time=0.8)
        self.play(Create(check(c4[0])), run_time=0.5)
        b.at("last", 0.90)
        last = label("A big p-value is silence, not proof of innocence.", 32, C_TEXT, True, max_w=11.5).move_to([0, -3.05, 0])
        fm1 = farmer(C_EST, 0.55).move_to([-6.3, -3.1, 0]); fm2 = farmer(C_B, 0.55).move_to([6.3, -3.1, 0])
        self.play(Write(last), FadeIn(fm1), FadeIn(fm2), run_time=1.5)
        b.end()


# ======================================================================
# SECCIÓN 5: act3.py
# ======================================================================
"""
ACT 3 - Between which values can the truth be?   ~1:50   (Wooldridge §4.3)
Scenes: 3.1 two intervals · 3.2 the 95 % of the recipe · 3.3 confidence vs precision
        3.4 the interval and the test tell the same story

Render: manim -pql act3.py S32Hundred      |      manim -qh act3.py -a
"""

N, DF = N_SAMPLE, N_SAMPLE - 2
SE = se_theory(N)
T95 = t_crit(DF)


def interval(nl, lo, hi, y, color, cap=0.12, w=7):
    """Horizontal interval with end caps, at height y above number line nl."""
    a, b = nl.n2p(lo) + UP * y, nl.n2p(hi) + UP * y
    return VGroup(Line(a, b, color=color, stroke_width=w),
                  Line(a + DOWN * cap, a + UP * cap, color=color, stroke_width=w),
                  Line(b + DOWN * cap, b + UP * cap, color=color, stroke_width=w))


def true_line(nl, x, height=4.6, text=None):
    ln = DashedLine(nl.n2p(x), nl.n2p(x) + UP * height, color=C_TRUE, stroke_width=5)
    if text:
        return VGroup(ln, label(text, 24, C_TRUE, True).next_to(ln, UP, buff=0.08))
    return VGroup(ln)


class S31Two(Scene):
    """3.1  Farmers A and B come back, each with an interval instead of a number."""

    def construct(self):
        b = Beat(self, "3.1")
        nl, nl_g = slope_line(-4, 6, 1, y=-3.0)
        YA, YB = 4.3, 2.5                                   # heights above the number line (y = -3.0)
        fa = farmer(C_A, 0.8).move_to([-6.3, -3.0 + YA, 0]); fb = farmer(C_B, 0.8).move_to([-6.3, -3.0 + YB, 0])
        fld_a = mini_field(1.2, 0.8, C_A, 9, 4).move_to([-5.0, -3.0 + YA - 0.05, 0])
        fld_b = mini_field(1.2, 0.8, C_B, 9, 5).move_to([-5.0, -3.0 + YB - 0.05, 0])
        ia = (SLOPE_A - T95 * SE, SLOPE_A + T95 * SE); ib = (SLOPE_B - T95 * SE, SLOPE_B + T95 * SE)
        iva = interval(nl, *ia, YA, C_A); ivb = interval(nl, *ib, YB, C_B)
        da = Dot(nl.n2p(SLOPE_A) + UP * YA, radius=0.13, color=C_A)
        db = Dot(nl.n2p(SLOPE_B) + UP * YB, radius=0.13, color=C_B)
        ta = label(f"[{ia[0]:.1f}; {ia[1]:.1f}]", 26, C_A, True).next_to(iva, UP, buff=0.12)
        tb = label(f"[{ib[0]:.1f}; {ib[1]:.1f}]", 26, C_B, True).next_to(ivb, UP, buff=0.12)

        # VO: "Instead of one number, a range."
        b.at("a", 0.03)
        head = label("A range, not a single number", 38, C_TEXT, True).to_edge(UP, buff=0.3)
        self.play(FadeIn(head), FadeIn(nl_g), FadeIn(fa), FadeIn(fb), run_time=1.2)
        self.play(FadeIn(fld_a), FadeIn(da), Create(iva), FadeIn(ta), run_time=1.6)
        b.at("b", 0.30)
        self.play(FadeIn(fld_b), FadeIn(db), Create(ivb), FadeIn(tb), run_time=1.6)
        # VO: "They overlap: their samples don't contradict each other"
        b.at("overlap", 0.55)
        lo, hi = max(ia[0], ib[0]), min(ia[1], ib[1])
        zone = Rectangle(width=nl.n2p(hi)[0] - nl.n2p(lo)[0], height=5.1, stroke_width=0,
                         fill_color=C_LUCK, fill_opacity=0.18)
        zone.move_to([(nl.n2p(lo)[0] + nl.n2p(hi)[0]) / 2, nl.n2p(0)[1] + 2.55, 0])
        zt = col(label("both can be right", 28, C_LUCK, True), -3.2, 5.0, 2.8)
        zt.move_to([zone.get_center()[0] if abs(zone.get_center()[0]) < 3 else 0, 2.8, 0])
        self.play(FadeIn(zone), FadeIn(zt), run_time=1.4)
        b.end()


class S32Hundred(Scene):
    """3.2  The 95 % belongs to the recipe: 100 farms, about 95 catch the truth."""

    def construct(self):
        b = Beat(self, "3.2")
        rng = np.random.default_rng(SEED + 7)
        est, se_hat = sim_slopes_se(rng, 100, N, BETA_ACT1)
        lo, hi = est - T95 * se_hat, est + T95 * se_hat
        ok = (lo <= BETA_ACT1) & (BETA_ACT1 <= hi)
        nl, nl_g = slope_line(-6, 9, 3, length=11.5, y=-3.4, size=20)
        # small vertical spacing: 100 intervals between y = 0.2 and 3.3 above the line
        order = np.argsort(est)

        def y_of(i):
            return 0.25 + 3.9 * i / 99

        ivs = VGroup(*[interval(nl, float(lo[j]), float(hi[j]), y_of(k),
                                C_EST if ok[j] else C_OBS, cap=0.03, w=3)
                       for k, j in enumerate(order)])
        truth = true_line(nl, BETA_ACT1, 4.5, tx("true"))
        counter = label("", 30)

        # VO: "A hundred farms measure and draw their interval"
        b.at("farms", 0.03)
        head = label("100 farms, 100 intervals", 36, C_TEXT, True).to_edge(UP, buff=0.3)
        self.play(FadeIn(head), FadeIn(nl_g), Create(truth), run_time=1.5)
        self.play(LaggedStart(*[Create(iv) for iv in ivs], lag_ratio=0.03), run_time=5.0)
        # VO: "About 95 catch the green line; about 5, in red, miss"
        b.at("catch", 0.45)
        hit = col(label(f"{int(ok.sum())} catch the truth", 30, C_EST, True), -6.0, -1.0, 2.9)
        miss = col(label(f"{int((~ok).sum())} miss it", 30, C_OBS, True), -6.0, -1.0, 2.25)
        bh = badge(True, 0.22).move_to([-6.45, 2.9, 0]); bm = badge(False, 0.22).move_to([-6.45, 2.25, 0])
        self.play(FadeIn(hit), FadeIn(miss), FadeIn(bh), FadeIn(bm), run_time=1.0)
        self.play(Indicate(VGroup(*[ivs[k] for k, j in enumerate(order) if not ok[j]]), color=C_OBS), run_time=1.5)
        # VO: "The 95 % describes the method, not one particular interval"
        b.at("method", 0.72)
        note = col(label("95 % is a property of the recipe,\nnot of one finished interval", 28, C_TEXT, True),
                   0.4, 6.8, 2.5)
        self.play(FadeIn(note), run_time=1.2)
        b.end()


class S33Confidence(Scene):
    """3.3  More confidence costs precision; more plots give it back."""

    def construct(self):
        b = Beat(self, "3.3")
        nl, nl_g = slope_line(-4, 8, 2, y=-2.8)
        truth = true_line(nl, BETA_ACT1, 3.6, tx("true"))

        def iv_for(level, n=N):
            se = se_theory(n)
            c = t_crit(n - 2, level)
            return interval(nl, SLOPE_A - c * se, SLOPE_A + c * se, 1.6, C_EST, 0.18, 9), c * se

        def head(level, half, n=N):
            return label(f"{int(level * 100)} %  ·  n = {n}  ·  width ±{half:.1f}", 34, C_EST, True,
                         max_w=9.0).move_to([-1.2, 3.4, 0])

        def tiles(n):
            t = plot_tiles(n, 3.0, 1.5, C_TRUE).move_to([4.6, 1.6, 0])
            return VGroup(t, label(f"n = {n}", 24, C_TRUE, True).next_to(t, DOWN, buff=0.12))

        # VO: "How sure do you want to be? 90 %…"
        b.at("lvl90", 0.04)
        iv, hw = iv_for(0.90); hd = head(0.90, hw)
        dot = Dot(nl.n2p(SLOPE_A) + UP * 1.6, radius=0.14, color=C_EST)
        tl_ = tiles(N)
        self.play(FadeIn(nl_g), Create(truth), Create(iv), FadeIn(dot), FadeIn(hd), FadeIn(tl_), run_time=1.6)
        for lvl, frac in ((0.95, 0.30), (0.99, 0.50)):
            b.at(f"lvl{int(lvl * 100)}", frac)
            niv, hw = iv_for(lvl); nh = head(lvl, hw)
            self.play(ReplacementTransform(iv, niv), ReplacementTransform(hd, nh), run_time=1.2)
            iv, hd = niv, nh
        # VO: "More confidence costs precision. Measuring more plots tightens it back"
        b.at("more_n", 0.72)
        niv, hw = iv_for(0.95, 200); nh = head(0.95, hw, 200)
        self.play(ReplacementTransform(iv, niv), ReplacementTransform(hd, nh),
                  ReplacementTransform(tl_, tiles(200)), run_time=1.8)
        b.end()


class S34Zero(Scene):
    """3.4  Zero outside the interval = the Act 2 test rejects at 5 %."""

    def construct(self):
        b = Beat(self, "3.4")
        nl, nl_g = slope_line(-4, 8, 2, y=-3.0)
        zero = DashedLine(nl.n2p(0), nl.n2p(0) + UP * 5.0, color=C_TRUE, stroke_width=5)
        zl = label("0 = no effect", 26, C_TRUE, True).next_to(zero, UP, buff=0.08)
        ia = (SLOPE_A - T95 * SE, SLOPE_A + T95 * SE); ib = (SLOPE_B - T95 * SE, SLOPE_B + T95 * SE)
        iva = interval(nl, *ia, 4.0, C_A, 0.15, 8); ivb = interval(nl, *ib, 2.2, C_B, 0.15, 8)
        ta = label("zero outside → reject at 5 %", 26, C_OBS, True, max_w=6.2).next_to(iva, UP, buff=0.15)
        tb = label("zero inside → can't reject", 26, C_SOFT, True, max_w=6.2).next_to(ivb, DOWN, buff=0.15)
        fa = farmer(C_A, 0.7).move_to([-6.4, -3.0 + 4.0, 0]); fb = farmer(C_B, 0.7).move_to([-6.4, -3.0 + 2.2, 0])
        la = bulb(True, 0.24, C_OBS).move_to([-5.0, -3.0 + 4.0, 0])      # lit = significant
        lb = bulb(False, 0.24).move_to([-5.0, -3.0 + 2.2, 0])

        # VO: "Mark the zero on the axis"
        b.at("zero", 0.04)
        self.play(FadeIn(nl_g), Create(zero), FadeIn(zl), Create(iva), Create(ivb), FadeIn(fa), FadeIn(fb), run_time=2.0)
        # VO: "If zero is outside, the Act 2 test rejects"
        b.at("a", 0.30)
        self.play(FadeIn(ta), FadeIn(la), run_time=0.8)
        b.at("b", 0.50)
        self.play(FadeIn(tb), FadeIn(lb), run_time=0.8)
        # VO: "Test and interval tell the same story; the interval adds the size"
        b.at("same", 0.75)
        s = label("Same story. The interval adds the size of the effect.", 30, C_TEXT, True,
                  max_w=12.4).move_to([0, 3.35, 0])
        self.play(Write(s), run_time=1.6)
        b.end()


# ======================================================================
# SECCIÓN 6: act4.py
# ======================================================================
"""
ACT 4 - What if there are several variables at once?   ~2:50   (Wooldridge §4.4-4.5)
Scenes: 4.1 capsule: one t for two coefficients · 4.2 two inputs that move together
        4.3 rectangle vs ellipse · 4.4 what F measures · 4.5 which tool for which case

One data set (n = 20) is simulated once, by searching a fixed seed, so that:
  - irrigation and rainfall move together (r ~ 0.9),
  - each one's t is below the 5 % bar (not "significant" alone),
  - but together they are (F above the critical value).
Scenes 4.2, 4.3 and 4.4 all use these SAME numbers (no invented figures).

Render: manim -pql act4.py S43Ellipse      |      manim -qh act4.py -a
"""

# ----------------------------------------------------------------------
# The data set for scenes 4.2 - 4.4 (numpy only)
# ----------------------------------------------------------------------
N4, K4 = 20, 2


def ols(X, y):
    """OLS with a constant. Returns b, cov(b), fitted, SSR."""
    Xc = np.column_stack([np.ones(len(y)), X])
    b, *_ = np.linalg.lstsq(Xc, y, rcond=None)
    res = y - Xc @ b
    ssr = float(res @ res)
    s2 = ssr / (len(y) - Xc.shape[1])
    cov = s2 * np.linalg.inv(Xc.T @ Xc)
    return b, cov, Xc @ b, ssr


def joint_data():
    """Search seeds until t1, t2 are 'not significant' but F is."""
    f_crit = float(stats.f.ppf(0.95, K4, N4 - K4 - 1))
    for seed in range(5000):
        r = np.random.default_rng(seed)
        irr = r.uniform(0, 10, N4)                          # irrigation
        rain = np.clip(0.9 * irr + r.normal(0, 1.1, N4), 0, 12)   # rainfall, tied to irrigation
        y = INTERCEPT + 1.6 * irr + 1.6 * rain + r.normal(0, SIGMA, N4)
        b, cov, fit_, ssr = ols(np.column_stack([irr, rain]), y)
        se = np.sqrt(np.diag(cov))
        t = b / se
        ssr_r = float(((y - y.mean()) ** 2).sum())
        F = ((ssr_r - ssr) / K4) / (ssr / (N4 - K4 - 1))
        if abs(t[1]) < 1.9 and abs(t[2]) < 1.9 and min(abs(t[1]), abs(t[2])) > 0.9 \
                and F > 1.35 * f_crit and b[1] > 0 and b[2] > 0:
            return dict(seed=seed, irr=irr, rain=rain, y=y, b=b, cov=cov, se=se, t=t, fit=fit_,
                        ssr=ssr, ssr_r=ssr_r, F=F, f_crit=f_crit,
                        r=float(np.corrcoef(irr, rain)[0, 1]))
    raise RuntimeError("no suitable seed")


D = joint_data()
T_CRIT4 = t_crit(N4 - K4 - 1)


class S41Capsule(Scene):
    """4.1  (optional capsule) Is a kg of nitrogen worth a kg of phosphorus?  H0: β1 = β2."""

    def construct(self):
        b = Beat(self, "4.1")
        rows = [
            ("yield  =  β₀ + β₁·Nitrogen + β₂·Phosphorus + u", C_TEXT),
            ("Is a kg of nitrogen worth the same as a kg of phosphorus?   H₀: β₁ = β₂", C_LUCK),
            ("Define  θ = β₁ − β₂    →    β₁ = θ + β₂", C_EST),
            ("yield  =  β₀ + θ·Nitrogen + β₂·(Nitrogen + Phosphorus) + u", C_TEXT),
            ("Now H₀ is just  θ = 0:  a single t test", C_TRUE),
        ]
        lines = VGroup(*[label(t_, 30, c, True) for t_, c in rows]).arrange(DOWN, buff=0.42)
        lines.scale(min(1.0, 12.4 / max(l.width for l in lines))).move_to([0, -0.55, 0])
        head = label("Capsule · one hypothesis about two coefficients", 30, C_SOFT).to_edge(UP, buff=0.35)
        sn = sack("N", C_EST, 0.95).move_to([-2.3, 2.45, 0]); sp = sack("P", C_LUCK, 0.95).move_to([2.3, 2.45, 0])
        bal = balance(0.9).move_to([0, 2.45, 0])
        self.play(FadeIn(head), run_time=0.8)
        # VO: model / question / define θ / rewrite / one t
        for i, frac in enumerate((0.04, 0.20, 0.40, 0.62, 0.82)):
            b.at(f"l{i}", frac)
            extra = [FadeIn(sn), FadeIn(sp), FadeIn(bal)] if i == 1 else []
            self.play(FadeIn(lines[i], shift=UP * 0.2), *extra, run_time=1.0)
        b.at("box", 0.92)
        self.play(Create(SurroundingRectangle(lines[4], color=C_TRUE, buff=0.15)), run_time=0.8)
        b.end()


class S42Together(Scene):
    """4.2  Two inputs that move together: both t's low, neither 'significant'."""

    def construct(self):
        b = Beat(self, "4.2")
        ax = Axes(x_range=[0, 10, 2], y_range=[0, 12, 4], x_length=4.6, y_length=3.6, tips=False,
                  axis_config={"color": C_AXIS, "stroke_width": 3, "include_ticks": False}
                  ).move_to([-4.0, 0.2, 0])
        xl = label("Irrigation", 22, C_SOFT).next_to(ax, DOWN, buff=0.15)
        yl = label("Rainfall", 22, C_SOFT).rotate(PI / 2).next_to(ax, LEFT, buff=0.15)
        pts = cloud(ax, D["irr"], D["rain"], C_DOT, 0.08)

        names = ["", "coef.", "std. err.", "t"]
        data = [["Irrigation", f"{D['b'][1]:.2f}", f"{D['se'][1]:.2f}", f"{D['t'][1]:.2f}"],
                ["Rainfall", f"{D['b'][2]:.2f}", f"{D['se'][2]:.2f}", f"{D['t'][2]:.2f}"]]
        xs = [2.0, 3.85, 5.05, 6.2]           # column centres: everything stays inside x < 6.8
        tbl = VGroup()
        for j, h in enumerate(names):
            tbl.add(label(h, 22, C_SOFT, True, max_w=1.3).move_to([xs[j], 2.2, 0]))
        for i, row in enumerate(data):
            for j, cell in enumerate(row):
                colr = C_OBS if j == 3 else (C_TEXT if j else (C_A if i == 0 else C_B))
                tbl.add(label(cell, 26, colr, True, max_w=2.1 if j == 0 else 1.1).move_to([xs[j], 1.4 - 0.8 * i, 0]))
        tbl.add(raindrop(0.45, C_EST).move_to([0.55, 1.4, 0]), rain_cloud(0.7, C_SOFT).move_to([0.55, 0.6, 0]))

        # VO: "Irrigation and rainfall almost always go together"
        b.at("scatter", 0.04)
        self.play(FadeIn(ax), FadeIn(xl), FadeIn(yl), run_time=0.8)
        self.play(LaggedStart(*[FadeIn(p, scale=0.4) for p in pts], lag_ratio=0.05), run_time=1.5)
        rr = label(f"they move together (r = {D['r']:.2f})", 24, C_LUCK, True).next_to(ax, UP, buff=0.2)
        self.play(FadeIn(rr), run_time=0.6)
        # VO: "If they move together the model can't tell whom to credit; each error grows"
        b.at("table", 0.38)
        self.play(FadeIn(tbl), run_time=1.5)
        b.at("low", 0.58)
        bar = col(label(f"bar to reach: |t| > {T_CRIT4:.2f}", 26, C_LUCK, True), 0.5, 6.8, -0.5)
        verdict = col(label("Neither is 'significant'", 32, C_OBS, True), 0.5, 6.8, -1.4)
        shrug = farmer(C_A, 0.7).move_to([6.2, -2.4, 0])
        self.play(FadeIn(bar), FadeIn(verdict), FadeIn(shrug), run_time=1.2)
        # VO: "So… do they not matter?"
        b.at("q", 0.84)
        q = label("So… do they not matter?", 44, C_TEXT, True, max_w=10.5).move_to([-0.6, -3.1, 0])
        self.play(Write(q), run_time=1.4)
        b.end()


class S43Ellipse(Scene):
    """4.3  Variable by variable = rectangle. Together = ellipse. Zero fits one, not the other."""

    def construct(self):
        b = Beat(self, "4.3")
        b1, b2 = D["b"][1], D["b"][2]
        se1, se2 = D["se"][1], D["se"][2]
        V = D["cov"][1:, 1:]
        L = float(np.ceil(max(abs(b1) + T_CRIT4 * se1, abs(b2) + T_CRIT4 * se2))) + 1
        ax = Axes(x_range=[-L, L, 1], y_range=[-L, L, 1], x_length=6.6, y_length=6.6, tips=False,
                  axis_config={"color": C_AXIS, "stroke_width": 3, "include_ticks": False}
                  ).move_to([-2.9, -0.15, 0])
        xl = label("β irrigation", 22, C_SOFT).next_to(ax, DOWN, buff=0.1)
        yl = label("β rainfall", 22, C_SOFT).rotate(PI / 2).next_to(ax, LEFT, buff=0.1)

        est = Dot(ax.c2p(b1, b2), radius=0.12, color=C_EST)
        rect = Polygon(ax.c2p(b1 - T_CRIT4 * se1, b2 - T_CRIT4 * se2), ax.c2p(b1 + T_CRIT4 * se1, b2 - T_CRIT4 * se2),
                       ax.c2p(b1 + T_CRIT4 * se1, b2 + T_CRIT4 * se2), ax.c2p(b1 - T_CRIT4 * se1, b2 + T_CRIT4 * se2),
                       stroke_color=C_EST, stroke_width=5, fill_color=C_EST, fill_opacity=0.12)
        # exact joint 95 % region: (b - β)' V^-1 (b - β) <= q * F_crit
        lam, U = np.linalg.eigh(V)
        th = np.linspace(0, 2 * np.pi, 150)
        circ = np.vstack([np.cos(th), np.sin(th)]) * np.sqrt(K4 * D["f_crit"] * lam)[:, None]
        pe = (U @ circ).T + np.array([b1, b2])
        ell = Polygon(*[ax.c2p(float(p[0]), float(p[1])) for p in pe], stroke_color=C_LUCK,
                      stroke_width=5, fill_color=C_LUCK, fill_opacity=0.18)
        origin = Dot(ax.c2p(0, 0), radius=0.14, color=C_OBS)
        o_lab = label("both = 0", 24, C_OBS, True).next_to(origin, DL, buff=0.1)

        # VO: "Every estimate is a point on this plane: one effect against the other"
        b.at("plane", 0.03)
        self.play(FadeIn(ax), FadeIn(xl), FadeIn(yl), FadeIn(est), run_time=1.2)
        # VO: "Looking variable by variable is looking at the rectangle"
        b.at("rect", 0.16)
        r_t = col(label("one by one: the rectangle", 28, C_EST, True), 0.9, 6.8, 3.3)
        self.play(Create(rect), FadeIn(r_t), run_time=1.6)
        b.at("origin", 0.34)
        self.play(FadeIn(origin, scale=0.4), FadeIn(o_lab), run_time=0.8)
        inside = col(label("zero fits inside →\n'not significant'", 26, C_SOFT), 0.9, 6.8, 2.45)
        self.play(FadeIn(inside), run_time=0.8)
        # VO: "Looking at them together is looking at the ellipse"
        b.at("ellipse", 0.52)
        e_t = col(label("together: the ellipse", 28, C_LUCK, True), 0.9, 6.8, 1.3)
        self.play(Create(ell), FadeIn(e_t), run_time=1.8)
        # VO: "...and the ellipse says zero is not plausible"
        b.at("verdict", 0.76)
        out = col(label("zero falls outside →\nreject H₀", 26, C_OBS, True), 0.9, 6.8, 0.45)
        self.play(Indicate(origin, scale_factor=2.2, color=C_OBS), FadeIn(out), run_time=1.4)
        b.at("why", 0.90)
        why = col(label("The tilt: both estimates\nmove together", 24, C_SOFT), 0.9, 6.8, -0.75)
        fm = farmer(C_A, 0.9).move_to([6.0, -2.7, 0]); lens = magnifier(0.3, C_LUCK).move_to([4.9, -2.5, 0])
        self.play(FadeIn(why), FadeIn(fm), FadeIn(lens), run_time=0.8)
        b.end()


class S44WhatF(Scene):
    """4.4  F = how much the fit worsens when the group is removed, versus the noise."""

    def construct(self):
        b = Beat(self, "4.4")
        y, fit_ = D["y"], D["fit"]
        lo, hi = float(min(y.min(), fit_.min())) - 5, float(max(y.max(), fit_.max())) + 5

        def panel(cx, title, color):
            ax = Axes(x_range=[lo, hi, 20], y_range=[lo, hi, 20], x_length=4.6, y_length=3.2, tips=False,
                      axis_config={"color": C_AXIS, "stroke_width": 3, "include_ticks": False}
                      ).move_to([cx, 0.5, 0])
            tt = label(title, 28, color, True).next_to(ax, UP, buff=0.2)
            return ax, tt

        axf, tf = panel(-3.6, "Full model", C_TRUE)
        axr, tr = panel(3.6, "Without irrigation + rainfall", C_OBS)
        dots_f = cloud(axf, fit_, y, C_DOT, 0.07)
        dots_r = cloud(axr, fit_, y, C_DOT, 0.07)
        line_f = axf.plot(lambda x: x, x_range=[lo, hi], color=C_EST, stroke_width=5)
        line_r = axr.plot(lambda x: float(y.mean()), x_range=[lo, hi], color=C_EST, stroke_width=5)
        res_f = VGroup(*[Line(axf.c2p(float(a), float(a)), axf.c2p(float(a), float(c)), color=C_OBS, stroke_width=3)
                         for a, c in zip(fit_, y)])
        res_r = VGroup(*[Line(axr.c2p(float(a), float(y.mean())), axr.c2p(float(a), float(c)), color=C_OBS, stroke_width=3)
                         for a, c in zip(fit_, y)])
        s_f = label(f"SSR = {D['ssr']:.0f}", 30, C_TRUE, True).next_to(axf, DOWN, buff=0.35)
        s_r = label(f"SSR = {D['ssr_r']:.0f}", 30, C_OBS, True).next_to(axr, DOWN, buff=0.35)
        ftxt = label(f"F = [(SSR_r − SSR_ur) / q] ÷ [SSR_ur / (n−k−1)] = {D['F']:.1f}", 28, C_LUCK, True,
                     max_w=12.4).move_to([0, -2.65, 0])
        crit = label(f"bar (5 %): F > {D['f_crit']:.2f}   →   the group matters", 28, C_TRUE, True,
                     max_w=12.4).move_to([0, -3.4, 0])

        # VO: "The full model leaves small errors, in red"
        b.at("full", 0.04)
        self.play(FadeIn(axf), FadeIn(tf), FadeIn(dots_f), Create(line_f), run_time=1.5)
        self.play(Create(res_f), FadeIn(s_f), run_time=1.5)
        # VO: "Take the group out of the model: the errors grow"
        b.at("remove", 0.34)
        arrow = VGroup(Line([-0.95, 0.9, 0], [0.95, 0.9, 0], color=C_OBS, stroke_width=6),
                       Polygon([0.95, 1.05, 0], [1.2, 0.9, 0], [0.95, 0.75, 0], stroke_width=0,
                               fill_color=C_OBS, fill_opacity=1))
        arrow_t = label("remove\nthe group", 20, C_OBS, True, max_w=1.8).move_to([0, 1.45, 0])
        self.play(FadeIn(arrow), FadeIn(arrow_t), FadeIn(axr), FadeIn(tr), FadeIn(dots_r), Create(line_r), run_time=1.5)
        self.play(Create(res_r), FadeIn(s_r), run_time=1.5)
        # VO: "F compares how much the fit got worse with the noise that was already there"
        b.at("F", 0.62)
        self.play(Write(ftxt), run_time=2.0)
        b.at("crit", 0.85)
        self.play(FadeIn(crit), run_time=1.0)
        b.end()


class S45Which(Scene):
    """4.5  Which tool for which case."""

    def construct(self):
        b = Beat(self, "4.5")
        c1 = card("One coefficient", "→  t test\n(Act 2)", C_EST, 6.2, 2.6, 32).move_to([-3.5, 1.4, 0])
        c2 = card("A group of coefficients", "→  F test\n(this act)", C_LUCK, 6.2, 2.6, 32).move_to([3.5, 1.4, 0])
        ic1 = sack("β", C_EST, 0.8).move_to([-6.0, 0.9, 0])
        ic2 = VGroup(sack("β", C_LUCK, 0.6).move_to([-0.35, 0, 0]), sack("β", C_LUCK, 0.6).move_to([0.35, 0, 0]),
                     sack("β", C_LUCK, 0.6).move_to([0, 0.35, 0])).move_to([1.35, 0.9, 0])
        eq = label("With a single restriction: F = t²", 28, C_SOFT).move_to([0, -0.8, 0])
        no = label("Never add the t's of a group by eye", 34, C_OBS, True, max_w=10.5).move_to([0.6, -2.2, 0])
        x = VGroup(Line(UL * .3, DR * .3, color=C_OBS, stroke_width=9),
                   Line(DL * .3, UR * .3, color=C_OBS, stroke_width=9)).next_to(no, LEFT, buff=0.3)
        # VO: "Each tool has its case"
        b.at("t", 0.05)
        self.play(FadeIn(c1, shift=UP * 0.2), FadeIn(ic1), run_time=1.0)
        b.at("f", 0.30)
        self.play(FadeIn(c2, shift=UP * 0.2), FadeIn(ic2), run_time=1.0)
        b.at("eq", 0.55)
        self.play(FadeIn(eq), run_time=0.8)
        # VO: "In front of a group, never add the t's by eye"
        b.at("no", 0.72)
        self.play(FadeIn(no), Create(x), run_time=1.2)
        b.end()


# ======================================================================
# SECCIÓN 7: act5.py
# ======================================================================
"""
ACT 5 - How far does statistics go?   ~2:40
(Wooldridge §4.2 economic significance, §4.6 reporting, assumptions MLR.1-6, ch. 5)
Scenes: 5.1 significant ≠ important · 5.2 the p-value depends on assumptions
        5.3 searching until you find · 5.4 five questions · 5.5 close

Render: manim -pql act5.py S51Size      |      manim -qh act5.py -a
"""

# ----------------------------------------------------------------------
# 5.2: a data set where fertilizer does nothing, but rich-soil farms use more
# ----------------------------------------------------------------------
def soil_data(seed=21, n=60):
    r = np.random.default_rng(seed)
    rich = np.arange(n) < n // 2
    x = np.where(rich, r.uniform(4, 10, n), r.uniform(0, 6, n))          # rich soils fertilise more
    y = np.where(rich, 85, 55) + r.normal(0, 9, n)                      # soil sets the yield; x does nothing
    return x, y, rich


def slope_t(x, y):
    n = len(x)
    xc, yc = x - x.mean(), y - y.mean()
    b = (xc * yc).sum() / (xc ** 2).sum()
    res = yc - b * xc
    se = np.sqrt((res ** 2).sum() / (n - 2) / (xc ** 2).sum())
    return b, b / se, 2 * stats.t.sf(abs(b / se), n - 2)


class S51Size(Scene):
    """5.1  With huge samples everything is significant... but is it important?"""

    def construct(self):
        b = Beat(self, "5.1")
        est = 0.12                                    # a tiny effect: 0.12 t/ha per kg
        nl, nl_g = slope_line(-3, 3, 1, length=8.0, y=-2.4)
        base = nl.n2p(0)[1]
        zero = DashedLine(nl.n2p(0), nl.n2p(0) + UP * 4.8, color=C_TRUE, stroke_width=4)
        zl = label("0", 24, C_TRUE, True).next_to(zero, UP, buff=0.05)
        band = VGroup(*[Rectangle(width=nl.n2p(3)[0] - nl.n2p(1)[0], height=4.8, stroke_width=0,
                                  fill_color=C_TRUE, fill_opacity=0.16)
                        .move_to([(nl.n2p(s)[0] + nl.n2p(3 * s)[0]) / 2, base + 2.4, 0]) for s in (1, -1)])
        bl = col(label("an effect that would matter", 24, C_TRUE, True), 0.5, 6.6, 3.0)
        head = label("Significant ≠ important", 40, C_TEXT, True, max_w=11).to_edge(UP, buff=0.3)
        rows = []
        for i, n in enumerate((20, 5_000, 500_000)):
            se = se_theory(n); c = t_crit(n - 2)
            y0 = 1.5 - 1.4 * i
            dy = y0 - base
            iv = VGroup(Line(nl.n2p(est - c * se) + UP * dy, nl.n2p(est + c * se) + UP * dy,
                             color=C_EST, stroke_width=9),
                        Dot(nl.n2p(est) + UP * dy, radius=0.12, color=C_EST))
            sig = abs(est / se) > c
            lab = col(label(f"n = {n:,}", 28, C_SE, True), -6.9, -4.2, y0 + 0.0)
            crowd = plot_tiles((20, 60, 140)[i], 1.0, 0.55, C_TRUE).move_to([-3.55, y0, 0])
            txt = "p < 0.001  ✔\nsignificant" if n == 500_000 else ("not significant" if not sig else "p < 0.05")
            tag = col(label(txt, 24, C_OBS if sig else C_SOFT, True), 4.3, 6.9, y0)
            rows.append((iv, lab, tag, crowd))

        # VO: "Turn the knob of n again"
        b.at("band", 0.02)
        self.play(FadeIn(head), FadeIn(nl_g), Create(zero), FadeIn(zl), FadeIn(band), FadeIn(bl), run_time=1.6)
        for i, frac in enumerate((0.08, 0.30, 0.52)):
            b.at(f"row{i}", frac)
            iv, lab, tag, crowd = rows[i]
            self.play(FadeIn(lab), FadeIn(crowd), Create(iv), FadeIn(tag), run_time=1.2)
        # VO: "...the book's case: 401(k) plans, t = −3.25, yet 10,000 more employees lower participation by 1.3 points"
        b.at("book", 0.72)
        note = label("Book example (401(k) plans): t = −3.25,\nbut +10,000 employees → only −1.3 points",
                     24, C_SOFT, max_w=12.4).move_to([0, -3.45, 0])
        lens = magnifier(0.3, C_LUCK).move_to(nl.n2p(est) + UP * (rows[2][0][1].get_center()[1] - base) + RIGHT * 0.1)
        self.play(FadeIn(note), FadeIn(lens), Indicate(rows[2][0], color=C_EST), run_time=1.5)
        b.end()


class S52Assumptions(Scene):
    """5.2  The p-value answers 'if the assumptions hold'. Omitted soil quality breaks them."""

    def construct(self):
        b = Beat(self, "5.2")
        x, y, rich = soil_data()
        bb, tt, pp = slope_t(x, y)
        ax = Axes(x_range=[0, 10, 2], y_range=[30, 110, 20], x_length=5.6, y_length=3.8, tips=False,
                  axis_config={"color": C_AXIS, "stroke_width": 3, "include_ticks": False}
                  ).move_to([-3.2, -0.4, 0])
        xl = label(tx("fert"), 22, C_SOFT).next_to(ax, DOWN, buff=0.12)
        yl = label(tx("yield"), 22, C_SOFT).rotate(PI / 2).next_to(ax, LEFT, buff=0.12)
        pts = VGroup(*[Dot(ax.c2p(float(a), float(c)), radius=0.08, color=C_DOT) for a, c in zip(x, y)])
        b0, a0 = np.polyfit(x, y, 1)                       # np.polyfit returns (slope, intercept)
        line_all = ax.plot(lambda v: a0 + b0 * v, x_range=[0, 10], color=C_EST, stroke_width=6)
        ptxt = "p < 0.001" if pp < 0.001 else f"p = {pp:.3f}"
        res = col(label(f"slope = {bb:.1f}   t = {tt:.1f}   {ptxt}", 30, C_OBS, True), -6.2, -0.2, 2.45)

        # VO: "Fertilizer does nothing here... but the farms with better soil use more"
        b.at("scatter", 0.03)
        self.play(FadeIn(ax), FadeIn(xl), FadeIn(yl), run_time=0.8)
        self.play(LaggedStart(*[FadeIn(p, scale=0.4) for p in pts], lag_ratio=0.02), run_time=2.0)
        # VO: "The slope comes out positive... and 'significant'"
        b.at("line", 0.22)
        self.play(Create(line_all), FadeIn(res), run_time=1.5)
        # VO: "Something is missing: soil quality"
        b.at("soil", 0.42)
        riches = [pts[i] for i in range(len(x)) if rich[i]]
        poors = [pts[i] for i in range(len(x)) if not rich[i]]
        self.play(*[p.animate.set_color(C_TRUE) for p in riches], *[p.animate.set_color(C_SE) for p in poors],
                  run_time=1.2)
        ic_r = mini_field(0.9, 0.55, C_TRUE, 6, 2).move_to([1.5, 2.3, 0])
        ic_p = mini_field(0.9, 0.55, C_SE, 6, 3).move_to([1.5, 1.6, 0])
        leg = VGroup(col(label("rich soil", 26, C_TRUE, True), 2.2, 6.8, 2.3),
                     col(label("poor soil", 26, C_SE, True), 2.2, 6.8, 1.6))
        for t_ in leg:                                     # left-align the two legend texts
            t_.align_to([2.2, 0, 0], LEFT)
        self.play(FadeIn(leg), FadeIn(ic_r), FadeIn(ic_p), run_time=0.8)
        # inside each group, the slope is ~0
        b.at("flat", 0.58)
        flats = VGroup()
        for mask, colr in ((rich, C_TRUE), (~rich, C_SE)):
            b1, a1 = np.polyfit(x[mask], y[mask], 1)
            lo_, hi_ = float(x[mask].min()), float(x[mask].max())
            flats.add(ax.plot(lambda v, a1=a1, b1=b1: a1 + b1 * v, x_range=[lo_, hi_], color=colr, stroke_width=6))
        self.play(FadeOut(line_all), Create(flats), run_time=1.4)
        note = col(label("Within each soil,\nthe slope is ≈ 0", 28, C_TEXT, True), 1.0, 6.8, 0.55)
        self.play(FadeIn(note), run_time=0.8)
        # VO: "The p-value answers with the assumptions on: here, the error no longer has mean zero (MLR.4)"
        b.at("mlr4", 0.74)
        w4 = warn(0.6, C_OBS).move_to([1.5, -0.75, 0])
        m4 = col(label("MLR.4 broken:\na missing variable (soil)", 26, C_OBS, True), 2.3, 6.8, -0.75)
        w5 = warn(0.5, C_LUCK).move_to([1.5, -2.0, 0])
        m5 = col(label("MLR.5: unequal variance\nalso fools it", 24, C_SOFT), 2.3, 6.8, -2.0)
        self.play(FadeIn(m4), FadeIn(w4), run_time=1.0)
        b.at("mlr56", 0.88)
        self.play(FadeIn(m5), FadeIn(w5), run_time=1.0)
        b.end()


class S53Search(Scene):
    """5.3  Twenty irrelevant variables, tested one by one: some light turns on by chance."""

    def construct(self):
        b = Beat(self, "5.3")
        # fixed seed that makes at least one false alarm, like most runs do (64 % chance)
        for seed in range(100):
            r = np.random.default_rng(seed)
            ps = r.uniform(0, 1, 20)             # under H0 a p-value is uniform
            if 1 <= (ps < 0.05).sum() <= 2:
                break
        bulbs = VGroup()
        for i in range(20):
            bb_ = bulb(False, 0.3, C_OBS)
            lab = label(f"x{i + 1}", 18, C_SOFT, True).move_to(bb_.glass)
            bulbs.add(VGroup(bb_, lab))
        bulbs.arrange_in_grid(4, 5, buff=0.3).move_to([-3.4, 0.2, 0])
        head = label("20 variables unrelated to yield", 36, C_TEXT, True, max_w=12).to_edge(UP, buff=0.3)
        rule = col(label("Light = “significant” at 5 %", 26, C_OBS, True), -6.2, -0.6, -2.35)
        prob = col(label("P(at least one false alarm)\n= 1 − 0.95²⁰ ≈ 64 %", 30, C_LUCK, True), 0.8, 6.8, 1.9)
        barbg = Rectangle(width=4.6, height=0.5, stroke_color=C_AXIS, stroke_width=3, fill_opacity=0
                          ).move_to([3.8, 0.75, 0])
        bar = Rectangle(width=4.6 * 0.64, height=0.5, stroke_width=0, fill_color=C_LUCK, fill_opacity=0.85
                        ).align_to(barbg, LEFT).align_to(barbg, DOWN)
        fm = farmer(C_A, 1.1).move_to([5.9, -1.9, 0])
        bub = bubble("I found something!", C_OBS, 2.2, 24).move_to([4.6, -0.45, 0])

        # VO: "Test 20 variables that have nothing to do with the yield"
        b.at("bulbs", 0.04)
        self.play(FadeIn(head), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(g) for g in bulbs], lag_ratio=0.05), FadeIn(rule), run_time=2.0)
        # VO: "One by one... some light turns on"
        b.at("lights", 0.30)
        idx = [i for i in range(20) if ps[i] < 0.05]
        lit = [bulb(True, 0.3, C_OBS).move_to(bulbs[i][0].glass.get_center()) for i in idx]
        self.play(*[FadeIn(o) for o in lit], *[bulbs[i][1].animate.set_color(BG) for i in idx],
                  FadeIn(fm), FadeIn(bub), run_time=1.2)
        self.play(*[Indicate(o, scale_factor=1.4, color=C_OBS) for o in lit], run_time=1.0)
        # VO: "The probability that at least one lights up is 64 %"
        b.at("prob", 0.55)
        self.play(FadeIn(prob), Create(barbg), run_time=1.0)
        self.play(GrowFromEdge(bar, LEFT), run_time=1.5)
        # VO: "The luck of Act 1 also fabricates 'discoveries'"
        b.at("moral", 0.82)
        m = label("Test enough things and luck will “discover” something", 28, C_TEXT, True,
                  max_w=12.6).move_to([0, -3.4, 0])
        self.play(Write(m), run_time=1.6)
        b.end()


class S54Five(Scene):
    """5.4  Five questions to read any regression (what Wooldridge asks you to report, §4.6)."""

    def construct(self):
        b = Beat(self, "5.4")
        items = [("1", "How much changes?", "coefficient, with units", C_EST),
                 ("2", "How precisely?", "standard error · interval", C_SE),
                 ("3", "How odd if it were luck?", "t statistic · p-value", C_OBS),
                 ("4", "Does it matter in practice?", "size, not only significance", C_LUCK),
                 ("5", "What must hold?", "assumptions · what is missing", C_TRUE)]

        def icon(k):
            if k == 0:
                return VGroup(Line([-0.4, -0.25, 0], [0.35, 0.22, 0], color=C_EST, stroke_width=8),
                              Polygon([0.45, 0.28, 0], [0.18, 0.28, 0], [0.4, 0.02, 0], stroke_width=0,
                                      fill_color=C_EST, fill_opacity=1))
            if k == 1:
                return VGroup(Line([-0.45, 0, 0], [0.45, 0, 0], color=C_SE, stroke_width=7),
                              Line([-0.45, -0.12, 0], [-0.45, 0.12, 0], color=C_SE, stroke_width=7),
                              Line([0.45, -0.12, 0], [0.45, 0.12, 0], color=C_SE, stroke_width=7),
                              Dot([0, 0, 0], radius=0.1, color=C_SE))
            if k == 2:
                return die(0.7, C_OBS, 3)
            if k == 3:
                return magnifier(0.26, C_LUCK)
            return balance(0.38, C_TRUE)

        cards = VGroup(*[
            VGroup(Circle(radius=0.32, stroke_width=0, fill_color=c, fill_opacity=1),
                   label(n, 30, BG, True),
                   label(t_, 32, c, True), label(s, 24, C_SOFT), icon(k))
            for k, (n, t_, s, c) in enumerate(items)])
        for g, row in zip(cards, range(5)):
            circ, num, ttl, sub, ic = g
            circ.move_to([-5.2, 2.3 - 1.15 * row, 0]); num.move_to(circ)
            ttl.next_to(circ, RIGHT, buff=0.4).shift(UP * 0.17)
            sub.next_to(ttl, DOWN, buff=0.08, aligned_edge=LEFT)
            ic.move_to([5.7, 2.3 - 1.15 * row, 0])
        head = label("Five questions for any regression", 38, C_TEXT, True, max_w=12).to_edge(UP, buff=0.3)
        self.play(FadeIn(head), run_time=0.8)
        # VO: one question per card
        for i, frac in enumerate((0.06, 0.24, 0.42, 0.60, 0.78)):
            b.at(f"c{i}", frac)
            self.play(FadeIn(cards[i], shift=RIGHT * 0.3), run_time=0.9)
        b.end()


class S55Close(Scene):
    """5.5  Close: both farmers were right about their sample, neither about the farm."""

    def construct(self):
        b = Beat(self, "5.5")
        nl, nl_g = slope_line(-4, 8, 2, y=-2.2)
        se = se_theory(N_SAMPLE); c = t_crit(N_SAMPLE - 2)
        truth = DashedLine(nl.n2p(BETA_ACT1), nl.n2p(BETA_ACT1) + UP * 4.4, color=C_TRUE, stroke_width=5)
        tl = label(tx("true"), 24, C_TRUE, True).next_to(truth, UP, buff=0.08)

        def iv(mid, y, colr):
            a, b_ = nl.n2p(mid - c * se) + UP * y, nl.n2p(mid + c * se) + UP * y
            return VGroup(Line(a, b_, color=colr, stroke_width=8), Dot(nl.n2p(mid) + UP * y, radius=0.13, color=colr))

        fa = farmer(C_A, 0.8).move_to([-5.6, 1.4, 0]); fb = farmer(C_B, 0.8).move_to([-5.6, -0.3, 0])
        iva, ivb = iv(SLOPE_A, 3.4, C_A), iv(SLOPE_B, 1.7, C_B)
        la = label(f"A: +{SLOPE_A}", 26, C_A, True).next_to(iva, UP, buff=0.1)
        lb = label(f"B: +{SLOPE_B}", 26, C_B, True).next_to(ivb, UP, buff=0.1)
        field = farm(13.0, 1.5, 70, C_TRUE, 2, 9).move_to([0, -3.25, 0])
        field.set_opacity(0.55)

        # VO: "Farmer A got +2.9... Farmer B +0.3"
        b.at("farmers", 0.04)
        self.play(FadeIn(nl_g), FadeIn(fa), FadeIn(fb), Create(truth), FadeIn(tl), run_time=1.4)
        self.play(Create(iva), FadeIn(la), run_time=1.0)
        self.play(Create(ivb), FadeIn(lb), run_time=1.0)
        # VO: "Both were right about their sample; neither about the farm"
        b.at("both", 0.35)
        self.play(Indicate(truth, color=C_TRUE), run_time=1.4)
        # VO: closing phrase (rewrite it in your own words)
        b.at("phrase", 0.58)
        self.play(FadeOut(VGroup(nl_g, fa, fb, iva, ivb, la, lb, truth, tl)), FadeIn(field), run_time=1.0)
        ph = label("What you see in a sample\nis a clue, not a verdict.", 50, C_TEXT, True,
                   max_w=12).move_to([0, 0.7, 0])
        self.play(Write(ph), run_time=2.5)
        # final title card
        b.at("title", 0.80)
        t1 = VGroup(label("real…", 44, C_TRUE, True), label("or luck?", 44, C_LUCK, True)
                    ).arrange(RIGHT, buff=0.3).move_to([0, -1.2, 0])
        self.play(FadeIn(t1, shift=UP * 0.2), run_time=1.2)
        b.end()
