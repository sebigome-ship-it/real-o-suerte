"""
common.py - Reusable pieces: simulation (numpy/scipy, no Manim), drawings
(farmers, farms, sugarcane) and the sync helpers used by every scene.
"""
import numpy as np
from manim import *
from scipy import stats

from config import *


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
