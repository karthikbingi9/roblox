"""Y up, actors face +Z. Dimensions in stage units."""

from math import cos, pi, sin

from . import gl
from .gl import box as B
from .gl import joint as J


def P():
    gl.pop()


ink, white, lemon = 0x201932, 0xFFF9EA, 0xFFC22E
places = "school bedroom house neighborhood street park playground mall restaurant hospital beach forest fantasy".split()


def tree(x, z, h):
    B(x, h / 2, z, 0.36, h, 0.36, 0x97442E)
    for i in range(3):
        B(
            x + 0.55 * sin(i * 4),
            h + i * 0.62,
            z,
            2.1 - i * 0.32,
            1.7,
            1.8,
            [0x148465, 0x4FC957, 0xADDC48][i],
            0.72,
        )


def stage(place, t):
    outside = place in "neighborhood street park playground beach forest fantasy".split()
    floor = 0xFABE75 if not outside else (0xFFDC98 if place == "beach" else 0x7BCE86)
    if place in ("street", "mall", "hospital"):
        floor = 0xB0CADA
    B(0, -0.12, 0, 32, 0.23, 30, floor)
    for i in range(-7, 8):
        B(i * 1.5, -0.003, 0, 0.014, 0.004, 22, 0xA89072)
        B(0, -0.003, i * 1.5, 24, 0.004, 0.014, 0xA89072)
    if outside:
        for i in range(-4, 5):
            x = i * 3
            B(x + t * 0.03, 5 + i % 3, -14, 3, 1, 1, white, 0.8)
            if place == "beach":
                B(0, 0.02, -8, 30, 0.05, 10, 0x23BCD9)
                B(x, 0.07, -4 + i % 3 + 0.2 * sin(t + i), 1.7, 0.03, 0.18, white)
            elif place in ("street", "neighborhood", "fantasy"):
                h = 3 + (i * 5) % 4
                B(x, h / 2, -8, 2.93, h, 3, [0xFE856E, 0xFFD151, 0x9971EA][i % 3])
                for a in [-0.65, 0.65]:
                    for b in range(1, h):
                        B(x + a, b, -6.46, 0.63, 0.68, 0.1, 0x355386 if i % 2 else white)
            else:
                tree(x, -7, 2 + i % 3)
        for s in (-1, 1):
            tree(s * 3.1, -3.6, 2.6)
            if place in ("beach", "playground", "park"):
                B(s * 2, 0.98, -2, 0.09, 2, 0.1, white)
                B(s * 2, 2, -2, 2, 0.38, 1.6, 0xF45150, 0.65)
        if place == "fantasy":
            for i in range(17):
                B(3 * sin(i), 2 + sin(t + i * 5), -2, 0.13, 0.2, 0.13, lemon, 0.25, t * 60)
    else:
        wall = {
            "school": 0x238A83,
            "restaurant": 0xC04A46,
            "bedroom": 0x8874CF,
            "hospital": 0x40BDD0,
            "mall": 0x3669AC,
        }.get(place, 0xD58457)
        B(0, 4, -4, 23, 9, 0.3, wall)
        for y in (0.2, 1, 4.6):
            B(0, y, -3.8, 23, 0.12, 0.13, 0xFFD19B)
        for x in (-4.6, -2.6, 2.6, 4.6):
            B(x, 2.8, -3.77, 1.85, 3, 0.15, white)
            B(x, 2.8, -3.65, 1.63, 2.8, 0.14, 0x83DFFF)
            for y in (2.1, 3.5):
                B(x, y, -3.56, 1.65, 0.065, 0.06, white)
            B(x, 2.8, -3.56, 0.07, 2.8, 0.07, white)
        B(0, 2.7, -3.65, 3.1, 2.2, 0.2, 0xE19750, 0.16)
        B(0, 2.7, -3.53, 2.92, 2, 0.1, 0x174553 if place == "school" else 0xFFE6B2)
        if place == "school":
            for i in range(4):
                for j in range(3):
                    B(
                        -1 + i * 0.45,
                        3.16 - j * 0.28,
                        -3.46,
                        0.28,
                        0.05,
                        0.04,
                        white,
                        rz=12 * sin(i + j),
                    )
            B(0.93, 2.84, -3.45, 0.72, 0.72, 0.06, white, 0.99)
            for a in [0, 115]:
                B(0.93, 2.9, -3.4, 0.045, 0.29, 0.05, ink, rz=a)
        elif place == "hospital":
            for a in (0, 90):
                B(0, 2.7, -3.4, 1.2, 0.34, 0.1, 0xF03143, rz=a)
        else:
            for i in range(5):
                B(
                    -1 + i * 0.5,
                    2.65,
                    -3.42,
                    0.46,
                    1.35,
                    0.11,
                    [wall, lemon, 0x299EAC][i % 3],
                    0.4,
                    10 * i - 20,
                )
        for i in (-1, 1):
            x = 2 * i
            B(x, 1, -2.3, 2.1, 0.16, 1, 0xEB9849, 0.2)
            for d in [-0.8, 0.8]:
                B(x + d, 0.48, -2.3, 0.14, 0.96, 0.72, ink)
            for j in range(4):
                B(x, 1.16 + j * 0.14, -2.3, 0.7, 0.13, 0.53, [lemon, white, wall, 0xFA6243][j])
            if place in ("bedroom", "house"):
                B(x, 0.56, -1.7, 2.4, 0.82, 1.3, 0xFF7260, 0.45)
                B(x, 1, -1.7, 0.85, 0.41, 0.61, white, 0.6)
            if place == "restaurant":
                B(x, 2, -2.3, 1, 0.23, 1, lemon, 0.95)
                B(x, 1.83, -2.3, 0.1, 0.33, 0.1, white)
    if place == "restaurant":
        for i in range(-6, 7):
            B(0.62 * i, 4.45, -3.2, 0.62, 0.72, 0.7, white if i % 2 else 0xF45150, 0.3)
        for x in (-1.65, 1.65):
            B(x, 3.97, -2.48, 0.046, 1.6, 0.05, ink)
            B(x, 3.22, -2.48, 0.76, 0.39, 0.62, lemon, 0.46)
            B(x, 3.03, -2.48, 0.37, 0.22, 0.34, white, 0.72)
    if place == "bedroom":
        for i in range(-8, 9):
            B(
                0.45 * i,
                3.84 + 0.006 * i * i,
                -3.29,
                0.16,
                0.2,
                0.12,
                [lemon, white, 0xFF7186][i % 3],
                0.76,
            )
    if place == "fantasy":
        for x in (-1.9, 1.9):
            B(x, 2, -5, 1.45, 4, 1.2, 0x7364CE)
            for j in range(5):
                B(x, 4 + 0.24 * j, -5, 1.8 - j * 0.32, 0.29, 1.8 - j * 0.32, 0xC94E89)
            B(x, 3.27, -4.36, 0.48, 0.84, 0.14, lemon, 0.4)
    if place == "beach":
        for x in (-2.5, 2.5):
            for j in range(5):
                B(x, 0.29 + j * 0.56, -2, 0.17, 0.56, 0.17, white if j % 2 else 0xFF6449)
            B(x, 2.62, -2, 0.94, 0.45, 0.09, lemon, rz=6 * sin(t * 4))
    for s in (-1, 1):
        B(s * 1.01, 0.004, 0, 1.23, 0.012, 0.78, 0x856350 if not outside else 0x598064, 0.99)


def actor(profile, s, t, u, active, mood, action, mouth, prop, shape=(1, 1), listen=0, fins=False):
    role, voice, pitch, skin, hair, coat, style, size, energy = profile
    skin, hair, coat = [int(c, 16) for c in (skin, hair, coat)]
    beat = sin(pi * u) ** 2
    wave = sin(t * 6 + s)
    shock = mood == "shock"
    jump = 0.57 * max(0, 1 - ((u - 0.35) / 0.24) ** 2) if action == "jump" else 0
    sit = 0.38 * beat if action == "sit" else 0
    travel = action in ("walk", "run")
    stride = 2 if action == "walk" else 4
    x = 1.01 * s
    if travel:
        x += s * 0.46 * (1 - cos(2 * pi * u))
    J(x, jump, 0, ry=-s * (13 + beat * (19 if action == "turn" else 4)))
    gl.scale(size, size, size)
    if sit:
        B(0, 0.29, -0.28, 0.96, 0.56, 0.75, 0x7F4E36, 0.18)
    for k in (-1, 1):
        step = 2 * pi * stride * u + (pi if k == 1 else 0)
        lift = 0.23 * max(0, sin(step)) if travel else 0
        J(k * 0.235, 0.965 - sit, 0)
        dz = 0.26 * sin(step) if travel else 0
        B(0, -0.4 + lift * 0.5, dz * 0.5 + sit * 0.5, 0.43, 0.8 - lift - sit, 0.44, 0x253454, 0.18)
        B(0, -0.85 + lift + sit, 0.06 + dz + sit, 0.46, 0.22, 0.65, coat, 0.28)
        if fins:
            J(0, -0.88 + lift, 0.35 + dz, rx=-9 - 7 * sin(7 * t + k))
            B(0, 0, 0.33, 0.43, 0.087, 0.82, 0x057BD5, 0.3)
            B(0, 0, 0.72, 0.465, 0.097, 0.24, 0x1BC8FF, 0.32)
            B(0, 0.047, 0.44, 0.064, 0.025, 0.53, 0x94EDFF, 0.2)
            P()
        B(0, -0.924 + lift + sit, 0.06 + dz + sit, 0.47, 0.082, 0.67, white, 0.2)
        P()
    emphasis = mouth * beat if active else listen
    J(
        0,
        0.94 - sit,
        0,
        rx=3 * wave + 4 * emphasis,
        rz=energy * (1.6 * wave + s * beat * 3) + s * listen * 4,
    )
    B(0, 0.5, 0, 0.99, 1.09, 0.63, coat, 0.26)
    B(0, 0.1, 0, 1.015, 0.12, 0.655, ink, 0.2)
    B(0, 0.95, -0.16, 1.12, 0.36, 0.74, coat, 0.48)
    for k in (-1, 1):
        B(0.145 * k, 0.78, 0.33, 0.032, 0.31, 0.04, white, rz=7 * k)
        B(0.135 * k, 0.36, 0.32, 0.32, 0.13, 0.045, lemon, rz=30 * k)
        for j in range(3):
            B(0.29 * k + j * 0.05, 0.19, 0.339, 0.019, 0.05, 0.02, white)
        gest = active and (k == -s or shock or action == "shrug")
        swing = (
            beat * (70 if action in ("wave", "point") or shock else 35) + wave * 8 + emphasis * 11
            if gest
            else 3 * wave
        )
        spread = 32 * beat if action == "shrug" else 0
        J(0.59 * k, 0.86, 0, -12 - swing, 0, k * (9 + spread + swing * 0.1))
        B(0, -0.31, 0, 0.4, 0.78, 0.51, coat, 0.24)
        B(0, -0.59, 0, 0.426, 0.09, 0.535, white, 0.19)
        J(0, -0.67, 0, -12 - (50 if spread else 18) * beat)
        B(0, -0.116, 0, 0.37, 0.37, 0.4, skin, 0.32)
        if k == s and prop:
            B(0, -0.18, 0.29, 0.42, 0.53, 0.17, ink, 0.24)
            B(0, -0.18, 0.39, 0.35, 0.42, 0.05, lemon)
            B(0, -0.15, 0.43, 0.22, 0.1, 0.04, coat)
        P()
        P()
    J(
        0,
        1.06 + 0.025 * sin(t * 4),
        0,
        (-10 if shock else 4) * beat + wave * (4 if active else 2) - listen * 9,
        s * (12 if active else -6) + s * 6 * listen,
        s * beat * (13 if mood == "doubt" else -4),
    )
    B(0, 0.55, 0, 1.29, 1.14, 1.09, skin, 0.31)
    B(0, 1, -0.12, 1.43, 0.55, 1.18, hair, 0.38)
    for k in (-1, 1):
        B(k * 0.65, 0.48, 0, 0.19, 0.29, 0.22, skin, 0.48)
        B(k * 0.6, 0.86, -0.09, 0.21, 0.51 + style * 0.13, 0.95, hair, 0.35)
        if style == 3:
            B(k * 0.68, 0.69, -0.53, 0.52, 1.12, 0.52, hair, 0.68)
    for i in range(7):
        B(
            (i - 3) * 0.188,
            1.13 + 0.07 * sin(i + style),
            0.41,
            0.35,
            0.46 + 0.14 * cos(i * 2 + style),
            0.46,
            hair,
            0.49,
            25 * sin(style + 1) + 12 * i - 35,
        )
    if style == 2:
        B(0, 1.32, 0, 1.52, 0.43, 1.39, coat, 0.48)
        B(0, 1.17, 0.67, 1.54, 0.13, 0.74, lemon, 0.37)
    if style == 1:
        B(0, 0.57, 0.596, 0.13, 0.041, 0.042, ink)
        for k in (-1, 1):
            for d in (-1, 1):
                B(k * 0.263, 0.575 + d * 0.17, 0.609, 0.425, 0.038, 0.045, ink, 0.24)
                B(k * 0.263 + d * 0.2, 0.575, 0.609, 0.038, 0.345, 0.045, ink, 0.24)
    blink = max(0.08, min(1, abs((t + s * 0.7) % (3.1 + style * 0.23) - 0.12) * 12))
    gaze = s * (0.012 if active else 0.038) + 0.012 * sin(t * 2.3)

    for k in (-1, 1):
        x = k * 0.263
        B(
            x,
            0.55,
            0.546,
            0.24 if shock else 0.17,
            (0.32 if shock else 0.25) * blink,
            0.058,
            white,
            0.72,
        )
        B(x - gaze, 0.54, 0.576, 0.137, 0.218 * blink, 0.052, ink, 0.68)
        if blink == 1:
            B(x - gaze - 0.026, 0.594, 0.606, 0.05, 0.05, 0.018, white, 0.86)
        B(
            x,
            0.765 + shock * 0.06 + (0.08 * k if mood == "doubt" else 0),
            0.55,
            0.25,
            0.058,
            0.059,
            hair,
            0.39,
            k * (22 if mood == "angry" else -12),
        )
        B(k * 0.41, 0.358, 0.551, 0.15, 0.043, 0.026, 0xEF7867, 0.58)
    m = mouth if active else 0
    width, opening = shape if active else (1.0, 1.0)
    m = min(1, m * opening)
    B(
        0,
        0.26,
        0.556,
        (0.2 if shock else 0.285) * width,
        0.042 + 0.22 * m + 0.035 * shock,
        0.057,
        ink,
        0.62,
        6 * s if mood == "doubt" else 0,
    )
    if mood == "happy" and m < 0.28:
        for k in (-1, 1):
            B(0.128 * k * width, 0.282, 0.566, 0.081, 0.04, 0.05, ink, 0.38, k * 36)
    if m > 0.52:
        B(0, 0.257 + 0.082 * m, 0.591, 0.174 * width, 0.036, 0.024, white, 0.32)
    if m > 0.29:
        B(0, 0.26 - 0.073 * m, 0.59, 0.115, 0.069 * m, 0.02, 0xFF6781, 0.55)
    P()
    P()
    P()


def frame(board, cast, place, t, w, h):
    line = next((a for a in board if t < a["end"]), board[-1])
    u = max(0, min(1, (t - line["start"]) / (line["end"] - line["start"])))
    s = line["side"]
    shot = line["shot"]
    stop = line.get("stop", line["end"] - 0.18)
    reaction = t >= stop and shot == "reaction" and line["end"] - stop >= 0.32
    ease = u * u * (3 - 2 * u)
    target = -s if reaction else s
    wide = shot == "wide"
    cam = 0 if wide else target * (1.07 if shot in ("close", "reaction", "zoom") else 0.87)
    distance = 8.55 if wide else 4.32 if shot in ("close", "reaction", "zoom") else 4.98
    distance *= max(1, 0.56 * h / w)
    distance -= (1 - (1 - min(1, u * 2)) ** 3) * 0.34 if shot == "zoom" else ease * 0.18
    if w > h:
        distance += 0.72
    insert = shot == "insert" and u > 0.60
    if insert:
        cam = -0.89
        distance = 3.35 + 0.2 * (1 - u)
    gl.clear(16640)
    gl.identity()
    gl.move(0.045 * sin(t * 73) * max(0, 1 - u * 6) if shot == "zoom" else 0, 0, -distance)
    gl.rotate(25 if insert else 4, 1, 0, 0)
    gl.rotate((-18 * s if shot == "shoulder" else 4 * sin(t * 1.3)), 0, 1, 0)
    gl.move(-cam, -(0.16 if insert else 1.9 if wide else 2.52), -0.55 if insert else 0)
    stage(place, t)
    if line.get("fins") == "dropped":
        for x in (-1.63, -1.14):
            B(x, 0.08, 0.98, 0.43, 0.09, 0.96, 0x057BD5, 0.3)
            B(x, 0.085, 1.4, 0.46, 0.1, 0.23, 0x1BC8FF, 0.32)
    idx = int((t - line["start"]) * 50) if line["start"] <= t < stop else -1
    amp = line["mouth"]
    for k in [-1, 1]:
        active = s == k
        actor(
            cast[(k + 1) // 2],
            k,
            t,
            u,
            active,
            line["emotion"] if active else ("shock" if reaction else "doubt"),
            line["action"] if active else "idle",
            amp[idx] if 0 <= idx < len(amp) else 0,
            k == -1 and any("phone" in cue.get("text", "").lower() for cue in board),
            line["visemes"][idx] if "visemes" in line and 0 <= idx < len(amp) else (1, 1),
            0 if active else max(0, 1 - abs(t - stop - 0.12) / 0.34),
            k == -1 and line.get("fins") == "worn",
        )
    return gl.pixels(w, h)
