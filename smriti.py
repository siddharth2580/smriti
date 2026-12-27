import os, json, csv, time, shutil, ctypes, subprocess, urllib.request

URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"
KEY = os.environ.get("GEMINI_API_KEY", "")
APPS = {"notepad": "notepad", "calculator": "calc", "chrome": "chrome",
        "youtube": "https://youtube.com", "google": "https://google.com"}
history = []

class Memory(ctypes.Structure):
    _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
        (n, ctypes.c_ulonglong) for n in ("total", "free", "a", "b", "c", "d", "e")]

def pc_status():
    m = Memory()
    m.length = ctypes.sizeof(m)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    disk = shutil.disk_usage("C:\\")
    print(f"RAM: {m.load}% used ({m.free / 1024**3:.1f} GB free)")
    print(f"C drive: {disk.free / 1024**3:.0f} GB free")
    out = subprocess.run(["tasklist", "/fo", "csv", "/nh"], capture_output=True,
                         text=True, errors="ignore").stdout
    apps = {}
    for r in csv.reader(out.splitlines()):
        if len(r) >= 5:
            kb = int("".join(c for c in r[4] if c.isdigit()) or 0)
            apps[r[0]] = apps.get(r[0], 0) + kb
    print("Top apps:")
    for name, kb in sorted(apps.items(), key=lambda x: -x[1])[:8]:
        print(f"  {name}: {kb / 1024:.0f} MB")

def open_app(target):
    if target.startswith("https"):
        target = "chrome " + target
    subprocess.run("start " + target, shell=True)

def ask_ai(q):
    history.append({"role": "user", "parts": [{"text": q}]})
    body = {
        "system_instruction": {"parts": [{"text": "Tumhara naam Smriti hai. Hinglish mein short jawab do."}]},
        "contents": history,
    }
    req = urllib.request.Request(URL, json.dumps(body).encode(),
        {"Content-Type": "application/json", "x-goog-api-key": KEY})
    try:
        data = json.load(urllib.request.urlopen(req, timeout=60))
        parts = data["candidates"][0]["content"]["parts"]
        history.append({"role": "model", "parts": parts})
        print("Smriti:", "".join(p.get("text", "") for p in parts))
    except Exception as e:
        history.pop()
        if "429" in str(e):
            print("Smriti: Free limit poori ho gayi, thodi der baad try karo.")
        else:
            print("Error:", e)

print("Smriti ready! Commands: open youtube, pc, live, bye")
while True:
    q = input("Aap: ").strip()
    cmd = q.lower()
    words = cmd.split()
    if not q:
        continue
    if cmd == "bye":
        break
    if cmd == "pc":
        pc_status()
    elif cmd == "live":
        try:
            while True:
                os.system("cls")
                print("LIVE (rokne ke liye Ctrl+C)")
                pc_status()
                time.sleep(3)
        except KeyboardInterrupt:
            print("\nLive band.")
    elif len(words) == 2 and "open" in words and (set(words) & set(APPS)):
        name = (set(words) & set(APPS)).pop()
        open_app(APPS[name])
        print("Smriti: Khol diya!")
    else:
        ask_ai(q)