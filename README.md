# Smriti – AI Desktop Assistant

A Hinglish desktop assistant for Windows, built with Python and the Gemini API. It runs as a floating bar on your desktop.

## Features

- Chat in Hinglish
- Open apps, folders and websites with commands like `yt khol de`
- View PC details with `pc`
- Draggable, always-on-top floating bar

## Requirements

- Windows 11
- Python 3
- A Gemini API key from [Google AI Studio](https://aistudio.google.com)

No extra Python packages are needed.

## Setup

1. Clone the repository:
   ```
   git clone https://github.com/siddharth2580/smriti.git
   cd smriti
   ```
2. Set your API key, then open a new terminal:
   ```
   setx GEMINI_API_KEY "your-api-key"
   ```
3. Start Smriti:
   ```
   py bar.pyw
   ```

## Usage

| Command | Action |
|---|---|
| `notepad khol de` | Opens Notepad |
| `open downloads` | Opens the Downloads folder |
| `pc` | Shows PC details |
| `Esc` key | Closes Smriti |

## Privacy

Chat messages and basic PC details (model, CPU, RAM, GPU, storage, battery) are sent to Google's Gemini API. Do not share passwords or private information.

## Roadmap

- Screen understanding
- Voice input
- Permission-based mouse and keyboard control
