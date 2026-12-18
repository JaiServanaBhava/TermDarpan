from typing import Optional
from PIL import Image
import numpy as np
import cv2

RAMP = " .:-=+*#%@"
EDGE_RAMP = " .:-=+*#%@"


def _rgb_to_256(r: int, g: int, b: int) -> int:
    return 16 + (36 * (r // 51)) + (6 * (g // 51)) + (b // 51)


def image_to_ascii_art(
    img: Image.Image,
    rows: int = 0,
    color_frame: Optional[np.ndarray] = None,
    mode: str = "ascii",
    color_mode: str = "truecolor",
    aspect_ratio_fix: float = 0.48,
) -> str:
    cols = max(32, rows - 1)
    gray = np.asarray(img.convert("L"), dtype=np.uint8)
    h, w = gray.shape[:2]
    if h == 0 or w == 0:
        return ""

    out_h = max(4, int((h / max(1, w)) * cols * aspect_ratio_fix))

    # Smooth slightly before downsampling to reduce sensor grain/flicker
    denoised = cv2.GaussianBlur(gray, (3, 3), 0)
    gray_small = cv2.resize(denoised, (cols, out_h), interpolation=cv2.INTER_AREA)

    # Edge strength highlights facial contours (eyes, lips, jawline)
    gx = cv2.Sobel(gray_small, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray_small, cv2.CV_32F, 0, 1, ksize=3)
    edges = cv2.magnitude(gx, gy)
    if edges.max() > 1e-5:
        edges = edges / edges.max()

    norm = np.clip(gray_small.astype(np.float32) / 255.0, 0.0, 1.0)
    boosted = np.clip(np.power(norm, 0.72) + 0.22 * edges, 0.0, 1.0)
    idx = np.clip((boosted * (len(RAMP) - 1)).astype(np.int32), 0, len(RAMP) - 1)

    if color_frame is None or getattr(color_frame, "size", 0) == 0:
        return "\n".join("".join(RAMP[v] for v in row) for row in idx)

    rgb = cv2.cvtColor(color_frame, cv2.COLOR_BGR2RGB)
    rgb_small = cv2.resize(rgb, (cols, out_h), interpolation=cv2.INTER_AREA).astype(np.float32)

    # Temporal-friendly saturation & brightness lift without blowing highlights
    luma = (
        0.299 * rgb_small[:, :, 0]
        + 0.587 * rgb_small[:, :, 1]
        + 0.114 * rgb_small[:, :, 2]
    )
    rgb_boost = np.clip(
        luma[:, :, None] + 1.28 * (rgb_small - luma[:, :, None]) + 10.0,
        0,
        255,
    ).astype(np.uint8)

    lines = []
    for r in range(out_h):
        parts = []
        prev = None
        row_idx = idx[r]
        row_rgb = rgb_boost[r]
        for c in range(cols):
            cr, cg, cb = int(row_rgb[c, 0]), int(row_rgb[c, 1]), int(row_rgb[c, 2])
            if color_mode == "256":
                fg = _rgb_to_256(cr, cg, cb)
                if fg != prev:
                    parts.append(f"\x1b[38;5;{fg}m")
                    prev = fg
            else:
                key = (cr, cg, cb)
                if key != prev:
                    parts.append(f"\x1b[38;2;{cr};{cg};{cb}m")
                    prev = key
            parts.append(RAMP[int(row_idx[c])])
        parts.append("\x1b[0m")
        lines.append("".join(parts))
    return "\n".join(lines)