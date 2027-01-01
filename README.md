<div align="center">

# ✦ S M R I T I ✦

### Your desktop, one sentence away.

A lightweight AI assistant for Windows that understands **English** and **Hinglish** (Hindi written in English letters).

![Windows](https://img.shields.io/badge/Windows-11-0078D4?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-API-8E75B2?style=for-the-badge)
![Dependencies](https://img.shields.io/badge/Dependencies-None-2EA44F?style=for-the-badge)

[Features](#-features) • [How it works](#-how-it-works) • [Setup](#-setup) • [Roadmap](#-roadmap)

<img src="assets/bar.png" alt="Smriti floating bar" width="600">

</div>

---

## ✨ Features

| | Feature | English | Hinglish |
|---|---|---|---|
| 💬 | Chat | `who are you` | `tum kaun ho` |
| 🚀 | Open apps | `open vs code` | `vs code khol de` |
| 🌐 | Open websites | `open youtube` | `yt khol de` |
| 📁 | Open folders | `open downloads` | `downloads kholo` |
| 📊 | PC details, RAM usage and top apps | `pc` | `pc` |

Smriti replies in the language you use.

## ⚙ How it works

```mermaid
flowchart LR
    A[You type] --> B{Smriti}
    B -->|open command| C[Apps, sites, folders]
    B -->|pc| D[PC details]
    B -->|question| E[Gemini API]
    C -.->|name not matched| E
```

## 📦 Setup

You need Windows 11, Python 3, Git and your own Gemini API key.

**1. Get an API key** from [Google AI Studio](https://aistudio.google.com).

**2. Clone and save your key**

```bash
git clone https://github.com/siddharth2580/smriti.git
cd smriti
setx GEMINI_API_KEY "your-api-key"
```

**3. Open a new terminal in the `smriti` folder and run**

```bash
py bar.pyw
```

Drag the bar to move it. Press `Esc` to close it.

**Terminal mode (optional)**

```bash
py smriti.py
```

Type `live` for a live view of RAM usage and top apps, or `bye` to exit.

## 🔒 Privacy

Chat messages and basic PC details are sent to Google's Gemini API. If Smriti cannot match an app name, the list of installed app names is also sent so the AI can pick the right one. Never type passwords or private information.

## 🗺 Roadmap

- [x] Floating command bar
- [x] App and website launcher
- [x] Smart app name matching
- [ ] Screen understanding
- [ ] Voice input
- [ ] Permission-based mouse and keyboard control

---

<div align="center">

### A Siddharth Production

[Website](https://siddharthproduction.vercel.app/) • [GitHub](https://github.com/siddharth2580) • [Instagram](https://www.instagram.com/thesiddharth.in/) • [Threads](https://www.threads.com/@thesiddharth.in?hl=en)

If you like Smriti, give it a ⭐

</div>
