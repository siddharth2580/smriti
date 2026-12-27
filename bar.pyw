"""Smriti floating bar (user interface only)."""

import ctypes
import os
import threading
import tkinter as tk
from ctypes import wintypes as wt
from functools import lru_cache

from smriti import Smriti

ctypes.windll.shcore.SetProcessDpiAwareness(1)

KEY, BG, FG, MUTED = "#010203", "#212121", "#ececec", "#8e8e8e"
ORANGE, WHITE, GREY = (198, 97, 63), (255, 255, 255), (170, 170, 170)

# ---------- Windows API ----------

user32, gdi32 = ctypes.windll.user32, ctypes.windll.gdi32
H = ctypes.c_void_p

for func, result, args in (
    (user32.GetParent, H, [H]),
    (user32.GetDC, H, [H]),
    (user32.ReleaseDC, ctypes.c_int, [H, H]),
    (user32.GetWindowLongW, ctypes.c_long, [H, ctypes.c_int]),
    (user32.SetWindowLongW, ctypes.c_long, [H, ctypes.c_int, ctypes.c_long]),
    (user32.UpdateLayeredWindow, wt.BOOL, [H, H, H, H, H, H, wt.DWORD, H, wt.DWORD]),
    (gdi32.CreateCompatibleDC, H, [H]),
    (gdi32.CreateDIBSection, H, [H, H, wt.UINT, H, H, wt.DWORD]),
    (gdi32.SelectObject, H, [H, H]),
    (gdi32.DeleteObject, wt.BOOL, [H]),
    (gdi32.DeleteDC, wt.BOOL, [H]),
):
    func.restype, func.argtypes = result, args


class BitmapHeader(ctypes.Structure):
    _fields_ = [("size", wt.DWORD), ("width", wt.LONG), ("height", wt.LONG),
                ("planes", wt.WORD), ("bits", wt.WORD), ("compression", wt.DWORD),
                ("image_size", wt.DWORD), ("x_ppm", wt.LONG), ("y_ppm", wt.LONG),
                ("used", wt.DWORD), ("important", wt.DWORD)]


# ---------- Drawing helpers ----------

@lru_cache(maxsize=8)
def rounded_pixels(width, height, radius):
    """Anti-aliased rounded rectangle as premultiplied BGRA bytes."""
    r = min(radius, height / 2)

    def pixel(x, y):
        dx = max(r - x, x - (width - r), 0)
        dy = max(r - y, y - (height - r), 0)
        if dx and dy:
            d = r - (dx * dx + dy * dy) ** 0.5
        else:
            d = min(x, width - x, y, height - y)
        a = max(0.0, min(1.0, d + 0.5))
        v = 33 if d > 1.2 else 64
        return bytes((int(v * a), int(v * a), int(v * a), int(255 * a)))

    edge = int(r) + 2
    data = bytearray()
    for row in range(height):
        y = row + 0.5
        left = b"".join(pixel(i + 0.5, y) for i in range(edge))
        right = b"".join(pixel(i + 0.5, y) for i in range(width - edge, width))
        data += left + pixel(width / 2, y) * (width - 2 * edge) + right
    return bytes(data)


def distance(x, y, start, end):
    dx, dy = end[0] - start[0], end[1] - start[1]
    t = ((x - start[0]) * dx + (y - start[1]) * dy) / (dx * dx + dy * dy or 1)
    t = max(0, min(1, t))
    return ((x - start[0] - t * dx) ** 2 + (y - start[1] - t * dy) ** 2) ** 0.5


# ---------- Floating bar ----------

class SmritiBar:
    def __init__(self):
        self.assistant = Smriti()
        self.root = tk.Tk()
        self.scale = self.root.winfo_fpixels("1i") / 96 * 0.85
        self.width = self.px(580)
        self.height = self.px(56)
        self.x = (self.root.winfo_screenwidth() - self.width) // 2
        self.y = self.px(90)
        self.drag = (0, 0)

        self.shadow = self._create_shadow()
        self._create_window()
        self._create_input()
        self._create_buttons()
        self._bind_events()
        self.redraw()

    def px(self, value):
        return int(value * self.scale)

    def _create_shadow(self):
        """Click-through window behind the bar that draws the smooth edge."""
        back = tk.Toplevel(self.root)
        back.overrideredirect(True)
        back.attributes("-topmost", True)
        back.update()
        handle = user32.GetParent(back.winfo_id())
        style = user32.GetWindowLongW(handle, -20)
        user32.SetWindowLongW(handle, -20, style | 0x80000 | 0x20 | 0x80 | 0x08000000)
        return handle

    def _create_window(self):
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-transparentcolor", KEY)
        self.canvas = tk.Canvas(self.root, width=self.width, height=self.height,
                                bg=KEY, highlightthickness=0)
        self.canvas.pack()

    def _create_input(self):
        font = ("Segoe UI", 12)
        self.entry = tk.Entry(self.canvas, font=font, bg=BG, fg=FG, bd=0,
                              highlightthickness=0, insertbackground=FG)
        self.canvas.create_window(self.px(24), self.px(28), window=self.entry,
                                  anchor="w", width=self.width - self.px(124))
        self.hint = tk.Label(self.entry, text="Ask Smriti", font=font,
                             bg=BG, fg=MUTED, bd=0)
        self.hint.place(x=3, rely=0.5, anchor="w")
        self.hint.bind("<Button-1>", lambda event: self.entry.focus_force())

    def _icon(self, layers):
        size = self.px(36)
        image = tk.PhotoImage(width=size, height=size)
        rows = []
        for j in range(size):
            row = []
            for i in range(size):
                x, y = (i + 0.5) / self.scale, (j + 0.5) / self.scale
                rgb = [33, 33, 33]
                for color, width, segments in layers:
                    d = min(distance(x, y, a, b) for a, b in segments)
                    alpha = max(0, min(1, (width / 2 - d) * self.scale + 0.5))
                    rgb = [v + (t - v) * alpha for v, t in zip(rgb, color)]
                row.append("#%02x%02x%02x" % tuple(int(v) for v in rgb))
            rows.append("{" + " ".join(row) + "}")
        image.put(" ".join(rows))
        return image

    def _create_buttons(self):
        arrow = [((18, 25), (18, 12)), ((12.5, 17), (18, 11.5)), ((23.5, 17), (18, 11.5))]
        cross = [((13, 13), (23, 23)), ((23, 13), (13, 23))]
        self.send_icon = self._icon([(ORANGE, 35, [((18, 18), (18, 18))]), (WHITE, 2.2, arrow)])
        self.close_icon = self._icon([(GREY, 1.8, cross)])
        self._button(self.send_icon, self.width - self.px(72), self.send)
        self._button(self.close_icon, self.width - self.px(28), self.close)

    def _button(self, image, x, action):
        item = self.canvas.create_image(x, self.px(28), image=image)
        self.canvas.tag_bind(item, "<Button-1>", lambda event: action())
        self.canvas.tag_bind(item, "<Enter>", lambda event: self.canvas.config(cursor="hand2"))
        self.canvas.tag_bind(item, "<Leave>", lambda event: self.canvas.config(cursor=""))

    def _bind_events(self):
        self.canvas.bind("<Button-1>", self.start_drag)
        self.canvas.bind("<B1-Motion>", self.move)
        self.entry.bind("<Return>", lambda event: self.send())
        self.entry.bind("<KeyRelease>", lambda event: self.update_hint())
        self.root.bind("<Escape>", lambda event: self.close())

    # ----- Rendering -----

    def _draw_shadow(self):
        width, height = self.width, self.height
        data = rounded_pixels(width, height, self.px(28))
        header = BitmapHeader(40, width, -height, 1, 32, 0, 0, 0, 0, 0, 0)
        screen = user32.GetDC(None)
        dc = gdi32.CreateCompatibleDC(screen)
        bits = H()
        bitmap = gdi32.CreateDIBSection(dc, ctypes.byref(header), 0, ctypes.byref(bits), None, 0)
        ctypes.memmove(bits, data, len(data))
        old = gdi32.SelectObject(dc, bitmap)
        user32.UpdateLayeredWindow(
            self.shadow, screen, ctypes.byref(wt.POINT(self.x, self.y)),
            ctypes.byref(wt.SIZE(width, height)), dc, ctypes.byref(wt.POINT(0, 0)), 0,
            ctypes.byref((ctypes.c_ubyte * 4)(0, 0, 255, 1)), 2)
        gdi32.SelectObject(dc, old)
        gdi32.DeleteObject(bitmap)
        gdi32.DeleteDC(dc)
        user32.ReleaseDC(None, screen)

    def _draw_body(self):
        m, width, height = self.px(3), self.width, self.height
        r = min(self.px(28), height // 2) - m
        self.canvas.delete("body")
        style = {"fill": BG, "outline": BG, "tags": "body"}
        for x in (m, width - m - 2 * r):
            for y in (m, height - m - 2 * r):
                self.canvas.create_oval(x, y, x + 2 * r, y + 2 * r, **style)
        self.canvas.create_rectangle(m + r, m, width - m - r, height - m, **style)
        self.canvas.create_rectangle(m, m + r, width - m, height - m - r, **style)
        self.canvas.tag_lower("body")

    def redraw(self):
        self.canvas.config(height=self.height)
        self.root.geometry(f"{self.width}x{self.height}+{self.x}+{self.y}")
        self._draw_body()
        self._draw_shadow()

    def show(self, text):
        self.canvas.delete("reply")
        self.height = self.px(56)
        if text:
            self.canvas.create_line(self.px(24), self.px(56), self.width - self.px(24),
                                    self.px(56), fill="#3a3a3a", tags="reply")
            item = self.canvas.create_text(
                self.px(24), self.px(68), text=text[:900], width=self.width - self.px(48),
                anchor="nw", font=("Segoe UI", 10), fill=FG, tags="reply")
            self.height = self.canvas.bbox(item)[3] + self.px(20)
        self.redraw()

    # ----- Actions -----

    def update_hint(self):
        if self.entry.get():
            self.hint.place_forget()
        else:
            self.hint.place(x=3, rely=0.5, anchor="w")

    def send(self):
        text = self.entry.get().strip()
        if not text:
            return
        self.entry.delete(0, "end")
        self.update_hint()
        self.show("...")
        threading.Thread(target=self._work, args=(text,), daemon=True).start()

    def _work(self, text):
        reply = self.assistant.handle(text)
        self.root.after(0, self.show, reply)

    def start_drag(self, event):
        self.drag = (event.x_root - self.x, event.y_root - self.y)

    def move(self, event):
        self.x, self.y = event.x_root - self.drag[0], event.y_root - self.drag[1]
        self.redraw()

    def close(self):
        os._exit(0)

    def run(self):
        self.root.lift()
        self.root.after(200, self.entry.focus_force)
        self.root.mainloop()


if __name__ == "__main__":
    SmritiBar().run()