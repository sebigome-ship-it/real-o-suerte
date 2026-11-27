"""
ACT 5 - How far does statistics go?   ~2:40
(Wooldridge §4.2 economic significance, §4.6 reporting, assumptions MLR.1-6, ch. 5)
Scenes: 5.1 significant ≠ important · 5.2 the p-value depends on assumptions
        5.3 searching until you find · 5.4 five questions · 5.5 close

Render: manim -pql act5.py S51Size      |      manim -qh act5.py -a
"""
from common import *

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
