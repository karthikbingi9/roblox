"""Small compatibility OpenGL binding. One context per render process."""

import ctypes as c
import ctypes.util
import os
import sys
from functools import lru_cache
from math import sqrt

win = sys.platform == "win32"
F, GLint, P = c.c_float, c.c_int, c.c_void_p


def bind(lib, name, result, *args):
    fn = getattr(lib, name)
    fn.argtypes, fn.restype = args, result
    return fn


def start(w, h, device):
    global \
        move, \
        rotate, \
        push, \
        pop, \
        scale, \
        call, \
        begin, \
        end, \
        vertex, \
        color, \
        normal, \
        new, \
        close, \
        read, \
        clear, \
        identity, \
        shade, \
        buf, \
        window, \
        context, \
        sdl, \
        gl, \
        error
    mesh.cache_clear()
    if not win:
        os.environ.setdefault("SDL_VIDEODRIVER", "offscreen")
        if device == "cpu":
            os.environ["LIBGL_ALWAYS_SOFTWARE"] = "1"
    if win:
        from pathlib import Path

        import sdl2dll

        dll = next(Path(sdl2dll.__file__).parent.rglob("SDL2.dll"))
    sdl = c.CDLL(str(dll) if win else ctypes.util.find_library("SDL2") or "libSDL2-2.0.so.0")
    gl = c.WinDLL("opengl32.dll") if win else c.CDLL("libGL.so.1")

    def fn(name, *args):
        return bind(gl, "gl" + name, None, *args)

    bind(sdl, "SDL_Init", GLint, GLint)(32)
    window = bind(sdl, "SDL_CreateWindow", P, c.c_char_p, GLint, GLint, GLint, GLint, GLint)(
        b"Studio", 0, 0, w, h, 10
    )
    context = bind(sdl, "SDL_GL_CreateContext", P, P)(window) if window else None
    if not context:
        raise RuntimeError(bind(sdl, "SDL_GetError", c.c_char_p)())
    name = bind(gl, "glGetString", c.c_char_p, GLint)(0x1F01).decode()
    if device == "gpu" and any(
        x in name.lower()
        for x in (
            "llvmpipe",
            "softpipe",
            "software",
            "gdi generic",
            "swiftshader",
            "microsoft basic render",
            "swrast",
            "lavapipe",
            "warp",
        )
    ):
        raise RuntimeError("GPU unavailable: " + name)
    move, scale, vertex, normal, color = [
        fn(n, F, F, F) for n in ("Translatef", "Scalef", "Vertex3f", "Normal3f", "Color3f")
    ]
    rotate = fn("Rotatef", F, F, F, F)
    push, pop, end, close, identity = [
        fn(n) for n in ("PushMatrix", "PopMatrix", "End", "EndList", "LoadIdentity")
    ]
    call, begin, clear, shade = [fn(n, GLint) for n in ("CallList", "Begin", "Clear", "Enable")]
    new = fn("NewList", GLint, GLint)
    error = bind(gl, "glGetError", GLint)
    read = fn("ReadPixels", GLint, GLint, GLint, GLint, GLint, GLint, P)
    buf = c.create_string_buffer(w * h * 3)
    fn("PixelStorei", GLint, GLint)(3333, 1)
    fn("Viewport", GLint, GLint, GLint, GLint)(0, 0, w, h)
    fn("MatrixMode", GLint)(5889)
    a = 0.045 * w / h
    fn("Frustum", *([c.c_double] * 6))(-a, a, -0.045, 0.045, 0.1, 90)
    fn("MatrixMode", GLint)(5888)
    fn("ClearColor", F, F, F, F)(0.44, 0.8, 0.99, 1)
    for feature in (2929, 2896, 16384, 2903, 2977):
        shade(feature)
    light = fn("Lightfv", GLint, GLint, P)
    for key, vec in [
        (4611, (-0.45, 0.85, 0.58, 0)),
        (4608, (0.35, 0.35, 0.4, 1)),
        (4609, (0.58, 0.55, 0.49, 1)),
    ]:
        light(16384, key, (F * 4)(*vec))
    return name


def pixels(w, h):
    read(0, 0, w, h, 6407, 5121, buf)
    if error():
        raise RuntimeError("OpenGL frame failed")
    return buf.raw


@lru_cache(None)
def mesh(radius):
    # Project a subdivided cube onto the rounded surface of an inner box.
    idx = 1 + round(radius * 100)
    new(idx, 4864)
    begin(7)
    b = 1 - radius
    v = [-1, -1 + radius * 0.29, -b, b, 1 - radius * 0.29, 1]
    if radius <= 0.12:
        v = [-1, 1]
    for axis in range(3):
        for side in [-1, 1]:
            for i in range(len(v) - 1):
                for j in range(len(v) - 1):
                    for u, t in [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]:
                        p = [side, v[u], v[t]]
                        p = p[axis:] + p[:axis]
                        if radius <= 0.12:
                            normal(*[side if abs(k + axis) % 3 == 0 else 0 for k in range(3)])
                            vertex(*p)
                            continue
                        q = [min(b, max(-b, x)) for x in p]
                        n = [x - y for x, y in zip(p, q)]
                        length = sqrt(sum(x * x for x in n))
                        normal(*(x / length for x in n))
                        vertex(*(y + radius * x / length for x, y in zip(n, q)))
    end()
    close()
    return idx


def joint(x, y, z, rx=0, ry=0, rz=0):
    push()
    move(x, y, z)
    if ry:
        rotate(ry, 0, 1, 0)
    if rx:
        rotate(rx, 1, 0, 0)
    if rz:
        rotate(rz, 0, 0, 1)


@lru_cache(None)
def rgb(col):
    return tuple(((col >> i) & 255) / 255 for i in (16, 8, 0))


def box(x, y, z, w, h, d, col, r=0.12, rz=0):
    joint(x, y, z, rz=rz)
    scale(w / 2, h / 2, d / 2)
    color(*rgb(col))
    call(mesh(r))
    pop()
