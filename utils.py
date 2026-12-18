from PIL import Image
import numpy as np
import os
import sys
import pyautogui
import cv2

if sys.platform == "win32":
    import ctypes
    from ctypes import wintypes

TERMINAL_COLUMN_WIDTH_CONSTANT = 9.028871391076116
TERMINAL_ROW_HEIGHT_CONSTANT = 17.142857142857142

_smoothed_frame: np.ndarray | None = None


def enable_windows_ansi():
    if sys.platform != "win32":
        return
    kernel32 = ctypes.windll.kernel32
    handle = kernel32.GetStdHandle(-11)
    mode = wintypes.DWORD()
    if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
        kernel32.SetConsoleMode(handle, mode.value | 0x0004)


def get_screen_size() -> tuple[int, int]:
    return pyautogui.size()


def get_frame_size(cap: cv2.VideoCapture) -> tuple[int, int]:
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    return (w or 640), (h or 480)


def get_terminal_size(window_number) -> tuple[int, int, int, int, int, int]:
    x = 0
    y = 0
    if sys.platform == "win32":
        user32 = ctypes.windll.user32
        hwnd = user32.GetForegroundWindow()
        if hwnd:
            rect = wintypes.RECT()
            if user32.GetWindowRect(hwnd, ctypes.byref(rect)):
                x = int(rect.left)
                y = int(rect.top)
    try:
        cols, rows = os.get_terminal_size()
    except OSError:
        cols, rows = 140, 42
    width = int(cols * TERMINAL_COLUMN_WIDTH_CONSTANT)
    height = int(rows * TERMINAL_ROW_HEIGHT_CONSTANT)
    return x, y, width, height, cols, rows


def resize_frame(frame, frame_width, frame_height) -> np.ndarray:
    screen_width, screen_height = get_screen_size()
    fw = frame_width or frame.shape[1]
    fh = frame_height or frame.shape[0]
    if fh > screen_height:
        adjusted_width = max(1, int(screen_height / fh * fw))
        adjusted_height = max(1, screen_height)
    else:
        adjusted_width = max(1, int(screen_width))
        adjusted_height = max(1, int(screen_width / max(1, fw) * fh))
    return cv2.resize(frame, (adjusted_width, adjusted_height), interpolation=cv2.INTER_AREA)


def smooth_frame(frame: np.ndarray, alpha: float = 0.35, deadband: float = 3.0) -> np.ndarray:
    global _smoothed_frame
    f = frame.astype(np.float32)
    if _smoothed_frame is None or _smoothed_frame.shape != f.shape:
        _smoothed_frame = f
    else:
        diff = f - _smoothed_frame
        mask = np.abs(diff) < deadband
        diff[mask] = 0.0
        _smoothed_frame = _smoothed_frame + alpha * diff
    return np.clip(_smoothed_frame, 0, 255).astype(np.uint8)


def prepare_image(frame: np.ndarray) -> Image.Image:
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    clahe = cv2.createCLAHE(clipLimit=1.5, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)
    return Image.fromarray(enhanced)


def lazy_print(ascii_art: str):
    payload = "\x1b[H" + ascii_art.replace("\n", "\x1b[K\r\n") + "\x1b[J"
    sys.stdout.write(payload)
    sys.stdout.flush()