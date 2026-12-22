import os
import sys

import cv2
import numpy as np
import pygame

# Settings
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VIDEO_PATH = os.path.join(BASE_DIR, "eye.mp4")
ASCII_CHARS = " .:-=+*#%@"
DARK_THRESHOLD = 20  # pixels darker than this count as "empty" video border


def enable_dpi_awareness():
    """Make Windows report real screen pixels so fullscreen covers the whole display."""
    if sys.platform == "win32":
        try:
            import ctypes

            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            try:
                ctypes.windll.user32.SetProcessDPIAware()
            except Exception:
                pass


def find_content_box(cap):
    """Find the bounding box of the actual picture, ignoring black borders.

    The eye clip is a wide video padded with huge black bars inside a portrait
    frame. Scanning sampled frames gives us the area worth showing.
    """
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if total <= 0:
        total = 1

    x0 = y0 = 10**9
    x1 = y1 = -1

    step = max(1, total // 120)
    for pos in range(0, total, step):
        cap.set(cv2.CAP_PROP_POS_FRAMES, pos)
        ok, frame = cap.read()
        if not ok:
            continue
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        ys, xs = np.where(gray > DARK_THRESHOLD)
        if len(xs) == 0:
            continue
        x0 = min(x0, int(xs.min()))
        y0 = min(y0, int(ys.min()))
        x1 = max(x1, int(xs.max()))
        y1 = max(y1, int(ys.max()))

    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)

    if x1 < 0:
        ok, frame = cap.read()
        if not ok:
            return 0, 0, 0, 0
        h, w = frame.shape[:2]
        return 0, 0, w, h

    return x0, y0, x1 - x0 + 1, y1 - y0 + 1


def main():
    enable_dpi_awareness()
    pygame.init()

    # Borderless fullscreen covering the whole display
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN | pygame.NOFRAME)
    screen_w, screen_h = screen.get_size()
    pygame.display.set_caption("Colorful ASCII Video")
    pygame.mouse.set_visible(False)

    font = pygame.font.SysFont("Courier New", 10, bold=True)
    cell_w = font.size("A")[0]
    cell_h = font.get_linesize()

    # Open video
    cap = cv2.VideoCapture(VIDEO_PATH)
    if not cap.isOpened():
        print(f"Error: Cannot open video: {VIDEO_PATH}")
        pygame.quit()
        sys.exit(1)

    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps <= 0:
        fps = 30

    # Locate the real picture inside the black bars of the portrait frame
    bx, by, bw, bh = find_content_box(cap)
    if bw <= 0 or bh <= 0:
        print("Error: No frames found in video!")
        cap.release()
        pygame.quit()
        sys.exit(1)

    # Center-crop the picture to the screen's aspect ratio so it can fill
    # the whole display edge to edge without being stretched.
    screen_aspect = screen_w / screen_h
    if bw / bh > screen_aspect:
        vis_w = int(round(bh * screen_aspect))
        vis_h = bh
        crop_x = bx + (bw - vis_w) // 2
        crop_y = by
    else:
        vis_h = int(round(bw / screen_aspect))
        vis_w = bw
        crop_x = bx
        crop_y = by + (bh - vis_h) // 2

    ret, frame = cap.read()
    if not ret:
        print("Error: No frames found in video!")
        cap.release()
        pygame.quit()
        sys.exit(1)

    # Character grid matching the screen's aspect ratio, sized so each
    # character cell lands on native screen pixels (crisp full-screen ASCII).
    cols = max(8, round(screen_w / cell_w))
    rows = max(1, round(cols * screen_h / screen_w * cell_w / cell_h))

    virtual = pygame.Surface((cols * cell_w, rows * cell_h))
    virt_w, virt_h = virtual.get_size()

    max_index = len(ASCII_CHARS) - 1
    clock = pygame.time.Clock()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        # Loop the video when it ends
        if not ret:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = cap.read()
            if not ret:
                break

        # Take only the real picture area (removes the black padding)
        picture = frame[crop_y:crop_y + vis_h, crop_x:crop_x + vis_w]

        small = cv2.resize(picture, (cols, rows), interpolation=cv2.INTER_AREA)
        rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)

        virtual.fill((0, 0, 0))

        for y in range(rows):
            row_rgb = rgb[y]
            row_gray = gray[y]
            for x in range(cols):
                brightness = int(row_gray[x])
                index = int(brightness / 255 * max_index)
                char = ASCII_CHARS[index]

                if char != " ":
                    r, g, b = row_rgb[x]
                    text = font.render(char, True, (int(r), int(g), int(b)))
                    virtual.blit(text, (x * cell_w, y * cell_h))

        if (screen_w, screen_h) == (virt_w, virt_h):
            screen.blit(virtual, (0, 0))
        else:
            screen.blit(
                pygame.transform.smoothscale(virtual, (screen_w, screen_h)),
                (0, 0),
            )
        pygame.display.flip()

        clock.tick(fps)
        ret, frame = cap.read()

    cap.release()
    pygame.quit()


if __name__ == "__main__":
    main()
