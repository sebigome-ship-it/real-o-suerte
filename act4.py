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
from common import *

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
