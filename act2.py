"""
ACT 2 - How rare is what I saw?   ~3:20   (Wooldridge §4.2)
Scenes: 2.1 steps of luck (t) · 2.2 the p-value as an area · 2.3 the 5 % rule
        2.4 degrees of freedom · 2.5 what the p-value does NOT say

Setup: n = 20 plots, 1 regressor -> 18 degrees of freedom.
Your slope (2.3 t/ha per kg) is 2.35 standard errors from zero; p ≈ 0.03.

Render: manim -pql act2.py S22PValue      |      manim -qh act2.py -a
"""
from common import *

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
