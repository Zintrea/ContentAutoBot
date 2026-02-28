# 🎬 ContentAutoBot

**ContentAutoBot** is an advanced, AI-powered cinematic video generation engine designed to create high-retention short-form content (YouTube Shorts, TikTok, Reels) automatically.

## 🚀 Features

- **Brain:** Powered by **Qwen 3 (32B)** for high-impact motivational scripts.
- **Perfect Sync:** Uses **OpenAI's Whisper AI** to transcribe audio and achieve frame-perfect word-level caption timing.
- **Cinematic Visuals:** 
  - Automatic vertical (9:16) video rendering.
  - Dynamic **Ken Burns Effect** (Smooth Zoom-pan) on backgrounds.
  - Professional typography with bold, shadowed, and centered captions.
- **Voiceover:** High-quality neural voices via **edge-tts**.
- **Multilingual:** Full support for **English** and **Thai** out of the box.
- **Batch Production:** Generate 10+ ready-to-post videos in a single run.

## 🛠️ Tech Stack

- **Python 3.12+**
- **FFmpeg** (Core Video Engine)
- **Faster-Whisper** (AI Transcription)
- **Edge-TTS** (Neural Voice Synthesis)
- **Groq API** (LLM Acceleration)

## 📦 Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Zintrea/ContentAutoBot.git
   cd ContentAutoBot
   ```

2. **Create a Virtual Environment:**
   ```bash
   python -m venv .venv
   source .venv/Scripts/activate  # On Windows
   ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configuration:**
   Create a `.env` file in the root directory and add your Groq API Key:
   ```env
   GROQ_API_KEY=your_api_key_here
   ```

## 🎮 Usage

Run the pro batch generator to start producing content:
```bash
python generator_pro.py
```
Videos will be exported to the `output/` folder.

## ⚖️ License
MIT License. Created by **Zintrea**.

---
*Disclaimer: This tool is for educational and content creation purposes. Ensure you comply with the terms of service of the platforms you upload to.*
