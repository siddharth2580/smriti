import csv
import ctypes
import json
import os
import shutil
import subprocess
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

# ---------- Configuration ----------

API_URL = ("https://generativelanguage.googleapis.com/v1beta/models/"
           "gemini-3.5-flash-lite:generateContent")
API_KEY = os.environ.get("GEMINI_API_KEY", "")
SYSTEM_PROMPT = (
    "Your name is Smriti. Reply briefly in the user's language: English for English, "
    "Hinglish for Hinglish. In chat you cannot perform actions, so never claim you did."
)
MAX_HISTORY = 20
NO_WINDOW = 0x08000000

OPEN_WORDS = {"open", "start", "launch", "khol", "kholo", "kholde", "khold",
              "chalu", "chala", "chalao", "laga", "lagao"}
FILLER_WORDS = {"de", "do", "dena", "kar", "karo", "ker", "kero", "mera", "meri",
                "my", "the", "app", "folder", "please", "plz", "na", "bhai", "ko", "smriti"}
NEGATIVE_WORDS = {"mat", "nahi", "nhi", "dont", "don't", "not"}
ALIASES = {"yt": "youtube", "calc": "calculator", "crome": "chrome",
           "chorme": "chrome", "insta": "instagram", "pannel": "panel"}
SITES = {"youtube": "https://youtube.com", "google": "https://google.com",
         "gmail": "https://mail.google.com", "instagram": "https://instagram.com"}
SYSTEM_TARGETS = {
    "control panel": "control", "settings": "ms-settings:", "task manager": "taskmgr",
    "file explorer": "explorer", "cmd": "cmd", "downloads": "shell:Downloads",
    "documents": "shell:Personal", "desktop": "shell:Desktop", "pictures": "shell:My Pictures",
}

PC_INFO_SCRIPT = """
$c = Get-CimInstance Win32_ComputerSystem
"Laptop: $($c.Manufacturer) $($c.Model)"
"Windows: $((Get-CimInstance Win32_OperatingSystem).Caption)"
"CPU: $((Get-CimInstance Win32_Processor).Name)"
"RAM: $([math]::Round($c.TotalPhysicalMemory / 1GB)) GB"
"GPU: $((Get-CimInstance Win32_VideoController).Name -join ', ')"
$b = Get-CimInstance Win32_Battery
if ($b) { "Battery: $($b.EstimatedChargeRemaining)%" }
"""


def powershell(script):
    result = subprocess.run(["powershell", "-NoProfile", "-Command", script],
                            capture_output=True, text=True, errors="ignore",
                            creationflags=NO_WINDOW)
    return result.stdout.strip()


# ---------- AI ----------

class GeminiClient:
    def __init__(self):
        self.history = []
        self.context = ""
        self._lock = threading.Lock()

    def _request(self, body):
        request = urllib.request.Request(
            API_URL, json.dumps(body).encode(),
            {"Content-Type": "application/json", "x-goog-api-key": API_KEY})
        with urllib.request.urlopen(request, timeout=60) as response:
            data = json.load(response)
        return data["candidates"][0]["content"]["parts"]

    @staticmethod
    def _text(parts):
        return "".join(part.get("text", "") for part in parts).strip()

    def chat(self, message):
        if not API_KEY:
            return "GEMINI_API_KEY set nahi hai. / API key is not set."
        with self._lock:
            turn = {"role": "user", "parts": [{"text": message}]}
            body = {
                "system_instruction": {"parts": [{"text": SYSTEM_PROMPT + "\n" + self.context}]},
                "contents": self.history + [turn],
            }
            try:
                parts = self._request(body)
            except urllib.error.HTTPError as error:
                if error.code == 429:
                    return "Free limit reached. Thodi der baad try karo."
                return f"API error: {error.code}"
            except (OSError, KeyError, IndexError, ValueError) as error:
                return f"Error: {error}"
            self.history += [turn, {"role": "model", "parts": parts}]
            self.history = self.history[-MAX_HISTORY:]
            return self._text(parts)

    def pick_app(self, name, apps):
        prompt = (f"User wants to open: '{name}'. Installed apps:\n" + "\n".join(apps) +
                  "\nReply with only the exact app name from this list, or NONE.")
        try:
            parts = self._request({"contents": [{"parts": [{"text": prompt}]}]})
        except (OSError, KeyError, IndexError, ValueError):
            return ""
        return self._text(parts).lower()


# ---------- App launcher ----------

def matches(query, words):
    """True if query words match app words by prefix or initials (vs = Visual Studio)."""
    if not query:
        return True
    for i in range(len(words)):
        for j in range(i + 1, len(words) + 1):
            chunk = words[i:j]
            if len(chunk) == 1:
                hit = chunk[0].startswith(query[0])
            else:
                hit = query[0] == "".join(word[0] for word in chunk)
            if hit and matches(query[1:], words[j:]):
                return True
    return False


def open_url(url):
    try:
        os.startfile("chrome", arguments=url)
    except OSError:
        os.startfile(url)


class Launcher:
    def __init__(self, ai):
        self.ai = ai
        self.apps = {}

    def load(self):
        items = json.loads(powershell("Get-StartApps | ConvertTo-Json") or "[]")
        self.apps = {item["Name"].lower(): item["AppID"] for item in items}

    def find(self, name):
        if name in self.apps:
            return name
        found = [app for app in self.apps
                 if "uninstall" not in app and matches(name.split(), app.split())]
        return min(found, key=len) if found else self.ai.pick_app(name, self.apps)

    def open(self, name):
        if name in SITES:
            open_url(SITES[name])
        elif name in SYSTEM_TARGETS:
            target = SYSTEM_TARGETS[name]
            if target.startswith("shell:"):
                subprocess.Popen(["explorer.exe", target])
            else:
                os.startfile(target)
        else:
            app = self.find(name)
            if app in self.apps:
                subprocess.Popen(["explorer.exe", "shell:AppsFolder\\" + self.apps[app]])
            else:
                open_url("https://google.com/search?q=" + urllib.parse.quote_plus(name))


# ---------- PC information ----------

class MemoryStatus(ctypes.Structure):
    _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
        (name, ctypes.c_ulonglong)
        for name in ("total", "free", "page_total", "page_free",
                     "virtual_total", "virtual_free", "extended")]


def usage_report(top=5):
    memory = MemoryStatus()
    memory.length = ctypes.sizeof(memory)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(memory))
    disk = shutil.disk_usage("C:\\")
    output = subprocess.run(["tasklist", "/fo", "csv", "/nh"], capture_output=True,
                            text=True, errors="ignore", creationflags=NO_WINDOW).stdout
    apps = {}
    for row in csv.reader(output.splitlines()):
        if len(row) >= 5:
            size = int("".join(c for c in row[4] if c.isdigit()) or 0)
            apps[row[0]] = apps.get(row[0], 0) + size
    lines = [f"RAM: {memory.load}% used ({memory.free / 1024**3:.1f} GB free)",
             f"C drive: {disk.free / 1024**3:.0f} GB free of {disk.total / 1024**3:.0f} GB",
             "Top apps:"]
    for name, size in sorted(apps.items(), key=lambda item: -item[1])[:top]:
        lines.append(f"  {name}: {size / 1024:.0f} MB")
    return "\n".join(lines)


# ---------- Assistant ----------

class Smriti:
    def __init__(self):
        self.ai = GeminiClient()
        self.launcher = Launcher(self.ai)
        self.pc_info = ""
        self._ready = threading.Event()
        threading.Thread(target=self._load, daemon=True).start()

    def _load(self):
        try:
            self.launcher.load()
            self.pc_info = powershell(PC_INFO_SCRIPT)
            self.ai.context = "User's PC:\n" + self.pc_info
        finally:
            self._ready.set()

    def handle(self, text):
        """Run one command and return the reply ('' when an app was opened)."""
        self._ready.wait()
        words = [ALIASES.get(word, word) for word in text.lower().split()]
        name = " ".join(w for w in words if w not in OPEN_WORDS | FILLER_WORDS)
        try:
            if words == ["pc"]:
                return self.pc_info + "\n" + usage_report()
            if name and OPEN_WORDS & set(words) and not NEGATIVE_WORDS & set(words):
                self.launcher.open(name)
                return ""
            return self.ai.chat(text)
        except (OSError, ValueError) as error:
            return f"Error: {error}"


# ---------- Terminal mode ----------

def live():
    try:
        while True:
            os.system("cls")
            print("LIVE (Ctrl+C to stop)\n" + usage_report(8))
            time.sleep(3)
    except KeyboardInterrupt:
        print("\nLive stopped.")


def main():
    assistant = Smriti()
    print("Smriti ready! Commands: open <app>, pc, live, bye")
    while True:
        text = input("You: ").strip()
        if text.lower() == "bye":
            break
        if text.lower() == "live":
            live()
        elif text:
            print("Smriti:", assistant.handle(text) or "Done!")


if __name__ == "__main__":
    main()