"""
ACT 1 (v2) - Is it real or luck?   ~3:10
Scenes: 1.1 Hook · 1.2 The question · 1.3 Playing God · 1.4 The knob · 1.5 The rigor

Render one scene (low quality, opens the video):   manim -pql act1.py S13PlayGod
Render the whole act in final quality:             manim -qh act1.py -a

Each "VO:" comment says what the voice says at that cue; the animation
starts when the voice reaches that moment (see config.py / README).
"""
from common import *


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
