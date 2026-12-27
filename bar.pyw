import os, io, json, ctypes, threading, subprocess, pathlib, urllib.parse, contextlib, tkinter as tk
from ctypes import wintypes as wt

ctypes.windll.shcore.SetProcessDpiAwareness(1)
src = pathlib.Path(__file__).with_name("smriti.py").read_text(encoding="utf-8")
s = {}
exec(src.split('print("Smriti ready!')[0], s)

# ---------- Commands ----------
def ps(cmd):
    return subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True,
                          text=True, errors="ignore", creationflags=0x08000000).stdout.strip()

INSTALLED, INFO = {}, ""

def load():
    global INFO
    INSTALLED.update({a["Name"].lower(): a["AppID"] for a in json.loads(ps("Get-StartApps | ConvertTo-Json") or "[]")})
    INFO = ps("""$c=Get-CimInstance Win32_ComputerSystem; "Laptop: $($c.Manufacturer) $($c.Model)"
"Windows: $((Get-CimInstance Win32_OperatingSystem).Caption)"
"CPU: $((Get-CimInstance Win32_Processor).Name)"
"RAM: $([math]::Round($c.TotalPhysicalMemory/1GB)) GB"
"GPU: $((Get-CimInstance Win32_VideoController).Name -join ', ')"
Get-CimInstance Win32_LogicalDisk -Filter "DriveType=3" | % {"$($_.DeviceID) $([math]::Round($_.FreeSpace/1GB)) GB free / $([math]::Round($_.Size/1GB)) GB"}
$b=Get-CimInstance Win32_Battery; if($b){"Battery: $($b.EstimatedChargeRemaining)%"}""")
    s["history"][:0] = [{"role": "user", "parts": [{"text": "Mere PC ki info:\n" + INFO}]},
                        {"role": "model", "parts": [{"text": "Theek hai."}]}]

loader = threading.Thread(target=load, daemon=True)
loader.start()

OPEN = {"open", "khol", "kholo", "kholde", "khold", "chalu", "chala", "chalao", "start", "laga", "lagao"}
FILLER = {"de", "do", "dena", "kar", "karo", "ker", "kero", "mera", "meri", "app", "folder", "please", "plz", "na", "bhai", "ko", "smriti"}
ALIAS = {"yt": "youtube", "calc": "calculator", "crome": "chrome", "chorme": "chrome", "insta": "instagram", "pannel": "panel"}
TARGETS = {"control panel": "control", "settings": "ms-settings:", "task manager": "taskmgr",
           "file explorer": "explorer", "cmd": "cmd", "downloads": "shell:Downloads",
           "documents": "shell:Personal", "desktop": "shell:Desktop", "pictures": "shell:My Pictures"}
SITES = {"youtube": "https://youtube.com", "google": "https://google.com",
         "gmail": "https://mail.google.com", "instagram": "https://instagram.com"}

def web(url):
    try:
        os.startfile("chrome", arguments=url)
    except OSError:
        os.startfile(url)

def fits(query, words):
    if not query:
        return True
    for i in range(len(words)):
        for j in range(i + 1, len(words) + 1):
            chunk = words[i:j]
            hit = chunk[0].startswith(query[0]) if len(chunk) == 1 else query[0] == "".join(w[0] for w in chunk)
            if hit and fits(query[1:], words[j:]):
                return True
    return False

def ai_pick(name):
    prompt = (f"User wants to open: '{name}'. Installed apps:\n" + "\n".join(INSTALLED) +
              "\nReply with only the exact app name from this list, or NONE.")
    body = {"contents": [{"parts": [{"text": prompt}]}]}
    request = s["urllib"].request
    req = request.Request(s["URL"], json.dumps(body).encode(),
                          {"Content-Type": "application/json", "x-goog-api-key": s["KEY"]})
    try:
        data = json.load(request.urlopen(req, timeout=30))
        return data["candidates"][0]["content"]["parts"][0]["text"].strip().lower()
    except Exception:
        return ""

def open_any(name):
    if name in SITES:
        web(SITES[name])
    elif name in TARGETS:
        t = TARGETS[name]
        if t.startswith("shell:"):
            subprocess.Popen(["explorer.exe", t])
        else:
            os.startfile(t)
    else:
        app = name if name in INSTALLED else ""
        if not app:
            found = [n for n in INSTALLED if "uninstall" not in n and fits(name.split(), n.split())]
            app = min(found, key=len) if found else ai_pick(name)
        if app in INSTALLED:
            subprocess.Popen(["explorer.exe", "shell:AppsFolder\\" + INSTALLED[app]])
        else:
            web("https://google.com/search?q=" + urllib.parse.quote_plus(name))

def work(q):
    text = ""
    try:
        loader.join()
        words = [ALIAS.get(w, w) for w in q.lower().split()]
        name = " ".join(w for w in words if w not in OPEN | FILLER)
        if OPEN & set(words) and name and not {"mat", "nahi", "nhi"} & set(words):
            open_any(name)
        elif words == ["pc"]:
            text = INFO
        else:
            root.after(0, show, "...")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                s["ask_ai"](q)
            text = out.getvalue().replace("Smriti: ", "").strip()
    except Exception as e:
        text = f"Error: {e}"
    root.after(0, show, text)

# ---------- Design ----------
u, g = ctypes.windll.user32, ctypes.windll.gdi32
H = ctypes.c_void_p
for f, res, args in (
    (u.GetParent, H, [H]), (u.GetDC, H, [H]), (u.ReleaseDC, ctypes.c_int, [H, H]),
    (u.GetWindowLongW, ctypes.c_long, [H, ctypes.c_int]),
    (u.SetWindowLongW, ctypes.c_long, [H, ctypes.c_int, ctypes.c_long]),
    (u.UpdateLayeredWindow, wt.BOOL, [H, H, H, H, H, H, wt.DWORD, H, wt.DWORD]),
    (g.CreateCompatibleDC, H, [H]), (g.CreateDIBSection, H, [H, H, wt.UINT, H, H, wt.DWORD]),
    (g.SelectObject, H, [H, H]), (g.DeleteObject, wt.BOOL, [H]), (g.DeleteDC, wt.BOOL, [H])):
    f.restype, f.argtypes = res, args

class Header(ctypes.Structure):
    _fields_ = [("size", wt.DWORD), ("w", wt.LONG), ("h", wt.LONG), ("planes", wt.WORD), ("bits", wt.WORD),
                ("comp", wt.DWORD), ("img", wt.DWORD), ("x", wt.LONG), ("y", wt.LONG),
                ("used", wt.DWORD), ("imp", wt.DWORD)]

root = tk.Tk()
k = root.winfo_fpixels("1i") / 96 * 0.85
p = lambda v: int(v * k)
KEY, BG, FG, W = "#010203", "#212121", "#ececec", p(580)
pos = {"x": (root.winfo_screenwidth() - W) // 2, "y": p(90), "h": p(56)}

back = tk.Toplevel(root)
back.overrideredirect(True)
back.attributes("-topmost", True)
back.update()
back_hwnd = u.GetParent(back.winfo_id())
u.SetWindowLongW(back_hwnd, -20, u.GetWindowLongW(back_hwnd, -20) | 0x80000 | 0x20 | 0x80 | 0x08000000)

root.overrideredirect(True)
root.attributes("-topmost", True)
root.attributes("-transparentcolor", KEY)
c = tk.Canvas(root, width=W, height=p(56), bg=KEY, highlightthickness=0)
c.pack()

def smooth_back():
    w, h = W, pos["h"]
    r = min(p(28), h / 2)

    def pixel(x, y):
        dx = max(r - x, x - (w - r), 0)
        dy = max(r - y, y - (h - r), 0)
        if dx and dy:
            d = r - (dx * dx + dy * dy) ** 0.5
        else:
            d = min(x, w - x, y, h - y)
        a = max(0.0, min(1.0, d + 0.5))
        v = 33 if d > 1.2 else 64
        return bytes((int(v * a), int(v * a), int(v * a), int(255 * a)))

    edge = int(r) + 2
    data = bytearray()
    for j in range(h):
        y = j + 0.5
        left = b"".join(pixel(i + 0.5, y) for i in range(edge))
        right = b"".join(pixel(i + 0.5, y) for i in range(w - edge, w))
        data += left + pixel(w / 2, y) * (w - 2 * edge) + right

    head = Header(40, w, -h, 1, 32, 0, 0, 0, 0, 0, 0)
    screen = u.GetDC(None)
    dc = g.CreateCompatibleDC(screen)
    bits = H()
    bmp = g.CreateDIBSection(dc, ctypes.byref(head), 0, ctypes.byref(bits), None, 0)
    ctypes.memmove(bits, bytes(data), len(data))
    old = g.SelectObject(dc, bmp)
    u.UpdateLayeredWindow(back_hwnd, screen, ctypes.byref(wt.POINT(pos["x"], pos["y"])),
                          ctypes.byref(wt.SIZE(w, h)), dc, ctypes.byref(wt.POINT(0, 0)), 0,
                          ctypes.byref((ctypes.c_ubyte * 4)(0, 0, 255, 1)), 2)
    g.SelectObject(dc, old)
    g.DeleteObject(bmp)
    g.DeleteDC(dc)
    u.ReleaseDC(None, screen)

def front_shape():
    m, h = p(3), pos["h"]
    r = min(p(28), h // 2) - m
    c.delete("shape")
    for x in (m, W - m - 2 * r):
        for y in (m, h - m - 2 * r):
            c.create_oval(x, y, x + 2 * r, y + 2 * r, fill=BG, outline=BG, tags="shape")
    c.create_rectangle(m + r, m, W - m - r, h - m, fill=BG, outline=BG, tags="shape")
    c.create_rectangle(m, m + r, W - m, h - m - r, fill=BG, outline=BG, tags="shape")
    c.tag_lower("shape")

def redraw():
    c.config(height=pos["h"])
    root.geometry(f"{W}x{pos['h']}+{pos['x']}+{pos['y']}")
    front_shape()
    smooth_back()

def show(text):
    c.delete("reply")
    pos["h"] = p(56)
    if text:
        c.create_line(p(24), p(56), W - p(24), p(56), fill="#3a3a3a", tags="reply")
        t = c.create_text(p(24), p(68), text=text, width=W - p(48), anchor="nw",
                          font=("Segoe UI", 10), fill=FG, tags="reply")
        pos["h"] = c.bbox(t)[3] + p(20)
    redraw()

def dist(x, y, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy or 1)))
    return ((x - a[0] - t * dx) ** 2 + (y - a[1] - t * dy) ** 2) ** 0.5

def icon(layers):
    n = p(36)
    img = tk.PhotoImage(width=n, height=n)
    rows = []
    for j in range(n):
        row = []
        for i in range(n):
            x, y = (i + 0.5) / k, (j + 0.5) / k
            rgb = [33, 33, 33]
            for color, width, segments in layers:
                d = min(dist(x, y, a, b) for a, b in segments)
                alpha = max(0, min(1, (width / 2 - d) * k + 0.5))
                rgb = [v + (t - v) * alpha for v, t in zip(rgb, color)]
            row.append("#%02x%02x%02x" % tuple(int(v) for v in rgb))
        rows.append("{" + " ".join(row) + "}")
    img.put(" ".join(rows))
    return img

send_img = icon([((198, 97, 63), 35, [((18, 18), (18, 18))]),
                 ((255, 255, 255), 2.2, [((18, 25), (18, 12)), ((12.5, 17), (18, 11.5)), ((23.5, 17), (18, 11.5))])])
close_img = icon([((170, 170, 170), 1.8, [((13, 13), (23, 23)), ((23, 13), (13, 23))])])

box = tk.Entry(c, font=("Segoe UI", 12), bg=BG, fg=FG, bd=0, highlightthickness=0, insertbackground=FG)
c.create_window(p(24), p(28), window=box, anchor="w", width=W - p(124))
hint = tk.Label(box, text="Ask Smriti", font=("Segoe UI", 12), bg=BG, fg="#8e8e8e", bd=0)
hint.place(x=3, rely=0.5, anchor="w")
hint.bind("<Button-1>", lambda e: box.focus_force())

def check_hint(event=None):
    if box.get():
        hint.place_forget()
    else:
        hint.place(x=3, rely=0.5, anchor="w")

def send(event=None):
    q = box.get().strip()
    if q:
        box.delete(0, "end")
        check_hint()
        show("")
        threading.Thread(target=work, args=(q,), daemon=True).start()

def button(img, x, action):
    item = c.create_image(x, p(28), image=img)
    c.tag_bind(item, "<Button-1>", lambda e: action())
    c.tag_bind(item, "<Enter>", lambda e: c.config(cursor="hand2"))
    c.tag_bind(item, "<Leave>", lambda e: c.config(cursor=""))

button(send_img, W - p(72), send)
button(close_img, W - p(28), lambda: os._exit(0))

drag = {}
def move(e):
    pos["x"], pos["y"] = e.x_root - drag["x"], e.y_root - drag["y"]
    redraw()

c.bind("<Button-1>", lambda e: drag.update(x=e.x_root - pos["x"], y=e.y_root - pos["y"]))
c.bind("<B1-Motion>", move)
box.bind("<Return>", send)
box.bind("<KeyRelease>", check_hint)
root.bind("<Escape>", lambda e: os._exit(0))
redraw()
root.lift()
root.after(200, box.focus_force)
root.mainloop()