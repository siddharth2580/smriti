<div align="center">

# ✦ S M R I T I ✦

### Your desktop, one sentence away.

A lightweight Hinglish AI assistant that lives in a floating bar on Windows.

![Windows](https://img.shields.io/badge/Windows-11-0078D4?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-API-8E75B2?style=for-the-badge)
![Dependencies](https://img.shields.io/badge/Dependencies-None-2EA44F?style=for-the-badge)

[Features](#-features) • [How it works](#-how-it-works) • [Setup](#-setup) • [Roadmap](#-roadmap)

<img src="assets/bar.png" alt="Smriti floating bar" width="600">

</div>

---

## ✨ Features

| | Feature | Try saying |
|---|---|---|
| 💬 | Chat in Hinglish | `tum kaun ho` |
| 🚀 | Open installed apps with smart name matching | `vs code open kero` |
| 🌐 | Open websites | `yt khol de` |
| 📁 | Open folders and settings | `open downloads` |
| 💻 | See your PC details | `pc` |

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

You need Windows 11, Python 3 and your own Gemini API key.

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

[Website](https://siddharthproduction.vercel.app/) • [GitHub](https://github.com/siddharth2580) • [Instagram](https://www.instagram.com/thesiddharth.in/) • [X](https://x.com/siddharth_in)

If you like Smriti, give it a ⭐

</div>
