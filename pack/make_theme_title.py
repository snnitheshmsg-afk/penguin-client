#!/usr/bin/env python3
"""Generates the Penguin Client resource pack (purple / galaxy theme).

Output: assets/PenguinClientTheme.zip

Contents
  pack.mcmeta / pack.png
  assets/minecraft/textures/gui/title/edition.png          ("PENGUIN CLIENT" banner under the MINECRAFT logo)
  assets/minecraft/textures/gui/title/background/panorama_0..5.png  (seamless galaxy cube-map)
  assets/minecraft/textures/gui/menu_background.png        (dark purple tile)
  assets/minecraft/textures/gui/menu_list_background.png
  assets/minecraft/textures/gui/inworld_menu_list_background.png
"""
import io, json, os, sys, zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(__file__), "..", "PenguinClientTheme.zip")
FACE = 512
rng = np.random.default_rng(26_3)

# ---------------------------------------------------------------- noise ----
TABLE = rng.random(4096).astype(np.float32)


def _h(ix, iy, iz):
    n = (ix * 73856093) ^ (iy * 19349663) ^ (iz * 83492791)
    return TABLE[n & 4095]


def vnoise(x, y, z):
    ix, iy, iz = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64), np.floor(z).astype(np.int64)
    fx, fy, fz = x - ix, y - iy, z - iz
    fx, fy, fz = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy), fz * fz * (3 - 2 * fz)
    c = lambda dx, dy, dz: _h(ix + dx, iy + dy, iz + dz)
    x00 = c(0, 0, 0) * (1 - fx) + c(1, 0, 0) * fx
    x10 = c(0, 1, 0) * (1 - fx) + c(1, 1, 0) * fx
    x01 = c(0, 0, 1) * (1 - fx) + c(1, 0, 1) * fx
    x11 = c(0, 1, 1) * (1 - fx) + c(1, 1, 1) * fx
    return (x00 * (1 - fy) + x10 * fy) * (1 - fz) + (x01 * (1 - fy) + x11 * fy) * fz


def fbm(x, y, z, octaves=6):
    total, amp, freq, norm = 0.0, 0.5, 1.0, 0.0
    for _ in range(octaves):
        total = total + amp * vnoise(x * freq + 17.3 * freq, y * freq - 4.1 * freq, z * freq + 9.7 * freq)
        norm += amp
        amp *= 0.5
        freq *= 2.03
    return total / norm


# ------------------------------------------------------------ panorama -----
def face_dirs(face, n):
    """Direction vectors for each pixel of a cube-map face, derived from how
    CubeMap.render() orients panorama_0..5 (front, +X, back, -X, top, bottom)."""
    u = (np.arange(n) + 0.5) / n
    v = (np.arange(n) + 0.5) / n
    U, V = np.meshgrid(u, v)  # V = row (image top = 0)
    a, b = 2 * U - 1, 1 - 2 * V
    one = np.ones_like(a)
    return {
        0: (a, b, -one),
        1: (one, b, a),
        2: (-a, b, one),
        3: (-one, b, -a),
        4: (a, one, -b),   # top: image top edge toward the back (+Z)
        5: (a, -one, -b * -1 * -1 if False else -b),  # bottom: image top edge toward the front (-Z)
    }[face]


# NOTE: face 4 / 5 z-components: top -> z = 1-2v = b ; bottom -> z = 2v-1 = -b
def dirs(face, n):
    u = (np.arange(n) + 0.5) / n
    U, V = np.meshgrid(u, u)
    a, b = 2 * U - 1, 1 - 2 * V
    one = np.ones_like(a)
    return {
        0: (a, b, -one),
        1: (one, b, a),
        2: (-a, b, one),
        3: (-one, b, -a),
        4: (a, one, b),
        5: (a, -one, -b),
    }[face]


def ramp(t, stops):
    """Piece-wise linear colour ramp. stops = [(pos, (r,g,b)), ...]"""
    t = np.clip(t, 0, 1)
    out = np.zeros(t.shape + (3,), np.float32)
    for (p0, c0), (p1, c1) in zip(stops[:-1], stops[1:]):
        m = (t >= p0) & (t <= p1)
        k = ((t - p0) / (p1 - p0))[m][:, None]
        out[m] = np.array(c0) * (1 - k) + np.array(c1) * k
    return out


NEBULA = [
    (0.00, (4, 2, 14)),
    (0.35, (22, 8, 56)),
    (0.55, (66, 20, 130)),
    (0.72, (140, 48, 190)),
    (0.88, (210, 110, 235)),
    (1.00, (150, 215, 255)),
]


def make_face(face):
    x, y, z = dirs(face, FACE)
    L = np.sqrt(x * x + y * y + z * z)
    x, y, z = x / L, y / L, z / L
    s = 2.2
    # domain warp -> wispy gas clouds
    wx = fbm(x * s + 5, y * s, z * s, 4)
    wy = fbm(x * s, y * s + 9, z * s, 4)
    wz = fbm(x * s, y * s, z * s + 3, 4)
    d = fbm(x * s + 1.6 * wx, y * s + 1.6 * wy, z * s + 1.6 * wz, 6)
    d = np.clip((d - 0.38) * 2.3, 0, 1)
    img = ramp(d ** 1.25, NEBULA)
    # a second cooler band (blue/teal) for depth
    d2 = fbm(x * 1.3 - 4, y * 1.3 + 2, z * 1.3, 5)
    d2 = np.clip((d2 - 0.5) * 3.0, 0, 1) * 0.55
    img += d2[..., None] * np.array([20, 70, 150], np.float32)
    # milky-way style bright band around a tilted great circle
    nx, ny, nz = 0.35, 0.8, 0.45
    nl = (nx * nx + ny * ny + nz * nz) ** 0.5
    dist = np.abs(x * nx / nl + y * ny / nl + z * nz / nl)
    band = np.exp(-(dist / 0.22) ** 2) * (0.35 + 0.65 * fbm(x * 4, y * 4, z * 4, 5))
    img += band[..., None] * np.array([70, 30, 120], np.float32)
    img = np.clip(img, 0, 255)

    pil = Image.fromarray(img.astype(np.uint8), "RGB")
    px = np.array(pil).astype(np.float32)

    # stars (random per face; edge continuity is irrelevant for point sources)
    local = np.random.default_rng(face * 7919 + 13)
    n_stars = 900
    sx = local.integers(1, FACE - 1, n_stars)
    sy = local.integers(1, FACE - 1, n_stars)
    br = local.random(n_stars) ** 3
    tint = local.random(n_stars)
    for i in range(n_stars):
        b = 120 + 135 * br[i]
        col = np.array([b, b, b], np.float32)
        if tint[i] < 0.25:
            col *= np.array([0.75, 0.7, 1.0])   # violet
        elif tint[i] < 0.4:
            col *= np.array([0.7, 0.9, 1.0])    # ice blue
        px[sy[i], sx[i]] = np.maximum(px[sy[i], sx[i]], col)
        if br[i] > 0.55:                         # bigger stars get a soft cross glow
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                px[sy[i] + dy, sx[i] + dx] = np.maximum(px[sy[i] + dy, sx[i] + dx], col * 0.45)
    return Image.fromarray(np.clip(px, 0, 255).astype(np.uint8), "RGB")


# ----------------------------------------------------------- other art -----
def edition_banner():
    """128x14 banner drawn where 'JAVA EDITION' normally sits."""
    W, H = 128, 14
    big = 8
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 10 * big)
    text = "PENGUIN CLIENT"
    canvas = Image.new("L", (W * big, H * big), 0)
    d = ImageDraw.Draw(canvas)
    bbox = d.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((W * big - tw) / 2 - bbox[0], (H * big - th) / 2 - bbox[1]), text, font=font, fill=255)
    mask = canvas.resize((W, H), Image.LANCZOS).point(lambda p: 255 if p > 110 else 0)
    arr = np.array(mask) > 0
    out = np.zeros((H, W, 4), np.uint8)
    xs = np.linspace(0, 1, W)[None, :]
    ys = np.linspace(0, 1, H)[:, None]
    # purple -> pink -> cyan gradient across the text, brighter on top rows
    left, mid, right = np.array([150, 70, 255]), np.array([230, 110, 255]), np.array([120, 200, 255])
    t = xs
    grad = np.where(t < 0.5, left + (mid - left) * (t / 0.5)[..., None] if False else 0, 0)
    col = np.zeros((H, W, 3), np.float32)
    for xi in range(W):
        tt = xi / (W - 1)
        c = left + (mid - left) * (tt / 0.5) if tt < 0.5 else mid + (right - mid) * ((tt - 0.5) / 0.5)
        col[:, xi] = c
    col *= (1.12 - 0.35 * ys)[..., None]
    out[..., :3] = np.clip(col, 0, 255).astype(np.uint8)
    out[..., 3] = np.where(arr, 255, 0)
    # 1px dark purple drop shadow (bottom-right) for legibility, like vanilla's text
    shadow = np.zeros_like(arr)
    shadow[1:, 1:] = arr[:-1, :-1]
    shadow &= ~arr
    out[shadow] = (28, 8, 60, 255)
    return Image.fromarray(out, "RGBA")


def tile(base, jitter, size=16, seed=1):
    r = np.random.default_rng(seed)
    a = np.zeros((size, size, 3), np.float32)
    a[:] = base
    a += (r.random((size, size, 1)) - 0.5) * jitter
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")


def pack_icon():
    S = 128
    face = make_face(4).resize((S, S), Image.LANCZOS).convert("RGBA")
    d = ImageDraw.Draw(face)
    # a simple original penguin: body, belly, eyes, beak, feet
    d.ellipse((34, 22, 94, 112), fill=(18, 12, 38, 255))
    d.ellipse((46, 50, 82, 108), fill=(245, 240, 255, 255))
    d.ellipse((44, 26, 84, 66), fill=(18, 12, 38, 255))
    d.ellipse((50, 36, 62, 50), fill=(255, 255, 255, 255))
    d.ellipse((66, 36, 78, 50), fill=(255, 255, 255, 255))
    d.ellipse((55, 41, 60, 47), fill=(10, 5, 20, 255))
    d.ellipse((68, 41, 73, 47), fill=(10, 5, 20, 255))
    d.polygon([(58, 54), (70, 54), (64, 63)], fill=(255, 170, 40, 255))
    d.ellipse((38, 52, 52, 96), fill=(30, 20, 60, 255))
    d.ellipse((76, 52, 90, 96), fill=(30, 20, 60, 255))
    d.ellipse((42, 106, 62, 118), fill=(255, 170, 40, 255))
    d.ellipse((66, 106, 86, 118), fill=(255, 170, 40, 255))
    return face


def png_bytes(im):
    b = io.BytesIO()
    im.save(b, "PNG", optimize=True)
    return b.getvalue()


def main():
    os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
    mcmeta = {
        "pack": {
            "description": "§dPenguin Client §7— §5galaxy theme",
            # 26.3 pre-release 1 reports resource pack 97.1; the wide range keeps the pack
            # from showing "made for an older/newer version" if the final number shifts.
            "min_format": 34,
            "max_format": 999,
            "supported_formats": {"min_inclusive": 34, "max_inclusive": 999},
        }
    }
    files = {"pack.mcmeta": json.dumps(mcmeta, indent=2).encode(), "pack.png": png_bytes(pack_icon())}
    base = "assets/minecraft/textures/gui/"
    files[base + "title/edition.png"] = png_bytes(edition_banner())
    for i in range(6):
        files[base + f"title/background/panorama_{i}.png"] = png_bytes(make_face(i))
        print("panorama", i)
    files[base + "menu_background.png"] = png_bytes(tile((26, 10, 48), 10, seed=2))
    files[base + "menu_list_background.png"] = png_bytes(tile((20, 8, 38), 8, seed=3))
    files[base + "inworld_menu_list_background.png"] = png_bytes(tile((20, 8, 38), 8, seed=4))
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            z.writestr(name, data)
    print("wrote", os.path.abspath(OUT), os.path.getsize(OUT) // 1024, "KB")


if __name__ == "__main__":
    main()
