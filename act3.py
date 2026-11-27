"""
ACT 3 - Between which values can the truth be?   ~1:50   (Wooldridge §4.3)
Scenes: 3.1 two intervals · 3.2 the 95 % of the recipe · 3.3 confidence vs precision
        3.4 the interval and the test tell the same story

Render: manim -pql act3.py S32Hundred      |      manim -qh act3.py -a
"""
from common import *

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
