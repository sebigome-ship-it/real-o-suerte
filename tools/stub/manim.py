"""Simulador mínimo de Manim: ejecuta construct() y lleva el reloj de la escena."""
import numpy as np

class D:
    """Objeto comodín: acepta cualquier atributo, llamada, operación o índice."""
    def __init__(self, *a, **k):
        self.kids = [x for x in a if isinstance(x, D)]
        self.kw = k
    _SELF = {"arrange","scale","move_to","shift","next_to","to_edge","align_to","rotate","set_color",
             "arrange_in_grid","set_fill","set_opacity"}
    def __getattr__(self, n):
        if n.startswith("__"): raise AttributeError(n)
        if n in ("width", "height"): return 1.0
        if n in ("n2p","c2p","get_center","get_corner","get_top","get_start"): return lambda *a, **k: np.zeros(3)
        if n in D._SELF: return lambda *a, **k: self
        return D()
    def __len__(s): return 40
    def __gt__(s, o): return False
    __lt__ = __ge__ = __le__ = __gt__
    def __call__(self, *a, **k): return D(*a, **k)
    def __add__(s, o): return D()
    __radd__ = __sub__ = __rsub__ = __mul__ = __rmul__ = __truediv__ = __add__
    def __neg__(s): return D()
    def __getitem__(s, i):
        if isinstance(i, slice): return D(*s.kids[i]) if s.kids else D()
        return s.kids[i] if s.kids and isinstance(i, int) and -len(s.kids) <= i < len(s.kids) else D()
    def __iter__(s): return iter(s.kids)
    def add(s, *a): s.kids += [x for x in a if isinstance(x, D)]; return s
    def get_unit_size(s): return 1.0

def _mk(name):
    return type(name, (D,), {})

class Scene:
    def __init__(self): self.time = 0.0; self.mobjects = [D()]; self.sounds = []
    def play(self, *anims, run_time=None, **k):
        self.time += 1.0 if run_time is None else run_time
    def wait(self, d=1.0): self.time += d
    def add(self, *a): pass
    def add_sound(self, p): self.sounds.append(p)

class ValueTracker(D):
    def __init__(s, v=0): super().__init__(); s.v = v
    def get_value(s): return s.v
    def set_value(s, v): s.v = v

def always_redraw(f): return D()
def smooth(t): return t

import sys as _s
_m = _s.modules[__name__]
for _n in ['Axes', 'Circle', 'Create', 'DashedLine', 'Dot', 'Ellipse', 'FadeIn', 'FadeOut', 'Group', 'GrowFromEdge', 'Indicate', 'LaggedStart', 'Line', 'MathTex', 'Normal', 'NumberLine', 'Path', 'Polygon', 'Rectangle', 'ReplacementTransform', 'Rotate', 'RoundedRectangle', 'Square', 'SurroundingRectangle', 'Text', 'Uniform', 'VGroup', 'Var', 'Write', 'config']:
    setattr(_m, _n, _mk(_n)() if _n == "config" else _mk(_n))
UP = np.array([0., 1., 0.]); DOWN = -UP; LEFT = np.array([-1., 0., 0.]); RIGHT = -LEFT
PI = np.pi

UL=UP+LEFT;UR=UP+RIGHT;DL=DOWN+LEFT;DR=DOWN+RIGHT;ORIGIN=UP*0;BOLD='b';NORMAL='n';linear=smooth
for _c in ['PI']:pass
