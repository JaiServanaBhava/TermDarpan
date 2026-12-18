from img2ascii import image_to_ascii_art
from colorama import init, Fore
from utils import (
    enable_windows_ansi,
    get_frame_size,
    get_terminal_size,
    resize_frame,
    smooth_frame,
    prepare_image,
    lazy_print,
)

import sys
import time
import cv2

if sys.platform == "win32":
    import msvcrt


class WebcamAscii:
    init(autoreset=True)

    def __init__(self, window_number, color_mode="truecolor", full_frame=True, target_fps=15):
        self.window_number = window_number
        self.color_mode = color_mode
        self.full_frame = full_frame
        self.frame_interval = 1.0 / max(1, target_fps)

    def open_webcam(self):
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW) if sys.platform == "win32" else cv2.VideoCapture(0)
        if not cap.isOpened():
            cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print(Fore.RED + "Error: No se puede abrir la cámara.")
            sys.exit(1)
        cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cap.set(cv2.CAP_PROP_FPS, 30)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        print(Fore.GREEN + "Conexión exitosa con la cámara.")
        return cap

    def _handle_key(self) -> bool:
        if sys.platform == "win32" and msvcrt.kbhit():
            key = msvcrt.getch()
            if key in (b"q", b"Q"):
                return True
            if key in (b"c", b"C"):
                self.color_mode = "256" if self.color_mode == "truecolor" else "truecolor"
            elif key in (b"f", b"F"):
                self.full_frame = not self.full_frame
        return False

    def run(self):
        enable_windows_ansi()
        sys.stdout.write("\x1b[2J\x1b[H\x1b[?25l")
        sys.stdout.flush()
        cap = self.open_webcam()
        try:
            frame_width, frame_height = get_frame_size(cap)
            while True:
                t0 = time.perf_counter()
                ret, frame = cap.read()
                if not ret or frame is None or frame.size == 0:
                    print(Fore.RED + "Error: No se puede leer el frame.")
                    break

                frame = cv2.flip(frame, 1)
                _, _, _, _, terminal_columns, _ = get_terminal_size(self.window_number)

                if self.full_frame:
                    target = frame
                else:
                    resized_frame = resize_frame(frame, frame_width, frame_height)
                    tx, ty, tw, th, _, _ = get_terminal_size(self.window_number)
                    h, w = resized_frame.shape[:2]
                    x1, y1 = max(0, min(tx, w)), max(0, min(ty, h))
                    x2, y2 = max(0, min(tx + tw, w)), max(0, min(ty + th, h))
                    target = resized_frame[y1:y2, x1:x2]
                    if target.size == 0:
                        target = resized_frame

                target = smooth_frame(target, alpha=0.35, deadband=3.5)
                pre = prepare_image(target)
                output = image_to_ascii_art(
                    pre,
                    rows=terminal_columns,
                    color_frame=target,
                    mode="ascii",
                    color_mode=self.color_mode,
                )
                lazy_print(output)

                if self._handle_key():
                    break

                elapsed = time.perf_counter() - t0
                if elapsed < self.frame_interval:
                    time.sleep(self.frame_interval - elapsed)
        finally:
            cap.release()
            sys.stdout.write("\x1b[0m\x1b[?25h\n")
            sys.stdout.flush()


if __name__ == "__main__":
    window_number = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    color_mode = sys.argv[2] if len(sys.argv) > 2 else "truecolor"
    cam = WebcamAscii(window_number, color_mode=color_mode, full_frame=True, target_fps=15)
    cam.run()