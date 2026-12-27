<h1 align="center">Smriti</h1>

<p align="center"><b>Aapka Hinglish desktop assistant. Type karo, Smriti khol de.</b></p>

<p align="center">
  <img src="https://img.shields.io/badge/Windows-11-0078D4" alt="Windows 11">
  <img src="https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white" alt="Python 3">
  <img src="https://img.shields.io/badge/AI-Gemini-8E75B2" alt="Gemini">
</p>

## Features

| Feature | Example |
|---|---|
| Hinglish chat | `tum kaun ho` |
| Open apps | `notepad khol de` |
| Open websites | `yt khol de` |
| PC details | `pc` |
| Floating bar | Drag it anywhere, `Esc` to close |

## Quickstart

1. Get a key from [Google AI Studio](https://aistudio.google.com).
2. Run these commands:
   ```
   git clone https://github.com/siddharth2580/smriti.git
   cd smriti
   setx GEMINI_API_KEY "your-api-key"
   ```
3. Open a new terminal in the `smriti` folder and run:
   ```
   py bar.pyw
   ```

## Privacy

Chat messages and basic PC details are sent to Google's Gemini API. Do not share passwords or private information.

## Roadmap

- [ ] Screen understanding
- [ ] Voice input
- [ ] Permission-based mouse and keyboard control
