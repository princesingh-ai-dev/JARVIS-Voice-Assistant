# 🤖 JARVIS — AI Voice Assistant

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Whisper](https://img.shields.io/badge/Faster_Whisper-STT-FF6F00?style=for-the-badge&logo=openai&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-LLM-00D4AA?style=for-the-badge&logo=groq&logoColor=white)
![Edge TTS](https://img.shields.io/badge/Edge_TTS-Voice-0078D4?style=for-the-badge&logo=microsoft&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

### 🎙️ A voice-to-voice AI assistant that controls your laptop entirely by voice.

**LLM-powered Q&A · Speak-to-Interrupt · Conversation Memory · System Control · Modern GUI**

*Built from scratch with Python — no paid APIs required.*

</div>

---

## ✨ Key Features

### 🧠 Intelligence
| Feature | Description |
|---------|-------------|
| **LLM-Powered Q&A** | Intelligent responses via Groq (Llama 3.1) — ask anything! |
| **Conversation Memory** | Remembers context within a session — "What did I just ask?" |
| **Speak-to-Interrupt** | Interrupt Jarvis mid-sentence, just like Google Assistant |
| **Wake Word** | "Hey Jarvis" activation for hands-free start |

### 🖥️ System Control
| Feature | Description |
|---------|-------------|
| **App Control** | "Open Chrome", "Close Notepad" — launch & kill apps by voice |
| **Volume Control** | "Set volume to 50", "Mute", "Increase volume" |
| **Brightness** | "Set brightness to 70", "Decrease brightness" |
| **System Info** | Battery status, CPU/RAM usage, temperature monitoring |

### 🌐 Information & Media
| Feature | Description |
|---------|-------------|
| **YouTube** | "Play Shape of You on YouTube" — instant playback |
| **Web Search** | "Search for machine learning" — Google search |
| **Weather** | "Weather in Mumbai" — real-time weather data |
| **News** | "Tech news" — top headlines by category |
| **AI Tools** | "Trending AI tools" — latest AI tool information |

### 🎨 Voice & UI
| Feature | Description |
|---------|-------------|
| **10+ Voice Options** | Indian, US, UK, Australian accents — male & female |
| **Modern GUI** | Floating PyQt6 panel with waveform visualization |
| **Natural Conversation** | Sub-second response time for fluid voice interaction |

---

## 🏗️ Architecture

```
                         ┌──────────────────────────────────────┐
                         │         JARVIS Voice Assistant       │
                         └──────────────────────────────────────┘
                                          │
          ┌───────────────────────────────┼───────────────────────────────┐
          │                               │                               │
    ┌─────▼─────┐                  ┌──────▼──────┐                ┌──────▼──────┐
    │   INPUT    │                  │    BRAIN    │                │   OUTPUT    │
    │            │                  │             │                │             │
    │ Faster     │    Transcript    │ Command     │   Response     │ Edge-TTS    │
    │ Whisper ───┼────────────────▶ │ Parser  ────┼───────────────▶│ (Natural    │
    │ (Local STT)│                  │    │        │                │  Voices)    │
    │            │                  │    ▼        │                │             │
    │ Wake Word  │                  │ Groq LLM   │                │ PyQt6 GUI   │
    │ Detection  │                  │ (Llama 3.1)│                │ (Waveform)  │
    └────────────┘                  │    │        │                └─────────────┘
                                    │    ▼        │
                                    │ Memory      │
                                    │ (Context)   │
                                    └──────┬──────┘
                                           │
                    ┌──────────────────────┼──────────────────────┐
                    │                      │                      │
              ┌─────▼─────┐        ┌──────▼──────┐       ┌──────▼──────┐
              │  System    │        │ Information │       │   Media     │
              │  Control   │        │  Services   │       │  Services   │
              │            │        │             │       │             │
              │ • Apps     │        │ • Weather   │       │ • YouTube   │
              │ • Volume   │        │ • News      │       │ • Web Search│
              │ • Brightness│       │ • System    │       │ • AI Tools  │
              └────────────┘        └─────────────┘       └─────────────┘
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Windows 10/11
- Microphone

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/princesingh-ai-dev/JARVIS-Voice-Assistant.git
cd JARVIS-Voice-Assistant

# 2. Create virtual environment
python -m venv .venv
.venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure API keys
cp .env.example .env
# Edit .env and add your free API keys (see below)

# 5. Launch JARVIS
python main_enhanced.py         # Enhanced mode (recommended)
python main_enhanced.py --gui   # With floating GUI panel
python main.py                  # Standard mode
```

### 🔑 Getting Free API Keys

| Service | Purpose | Get Key |
|---------|---------|---------|
| **Groq** (recommended) | LLM Brain | [console.groq.com/keys](https://console.groq.com/keys) |
| **OpenWeatherMap** | Weather | [openweathermap.org](https://openweathermap.org/api) |
| **NewsAPI** | Headlines | [newsapi.org](https://newsapi.org/) |

> All APIs have **generous free tiers** — no credit card required.

---

## 📁 Project Structure

```
JARVIS-Voice-Assistant/
├── main.py                 # Original entry point
├── main_enhanced.py        # Enhanced: LLM + Interrupt + Memory
├── config.py               # All configuration settings
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variable template
│
├── core/                   # Core engine modules
│   ├── speech_to_text.py   # Faster Whisper (local, GPU-accelerated)
│   ├── text_to_speech.py   # Edge-TTS (natural Microsoft voices)
│   ├── enhanced_tts.py     # TTS with speak-to-interrupt capability
│   ├── command_parser.py   # Intent recognition & routing
│   ├── llm_brain.py        # Groq LLM integration (Llama 3.1)
│   └── wake_word.py        # "Hey Jarvis" wake word detection
│
├── features/               # Feature modules
│   ├── app_control.py      # Open/close applications
│   ├── system_control.py   # Volume, brightness control
│   ├── system_info.py      # Battery, CPU, memory, temperature
│   ├── weather.py          # OpenWeatherMap integration
│   ├── news.py             # News headlines (multi-source)
│   ├── youtube_player.py   # YouTube voice playback
│   ├── web_search.py       # Google web search
│   └── ai_tools.py         # AI tools information
│
├── gui/                    # User interface
│   └── jarvis_gui.py       # Modern floating PyQt6 GUI
│
├── webapp/                 # Web-based interface
│   └── ...                 # Flask web app (Iron Man HUD style)
│
└── utils/
    └── helpers.py          # Utility functions
```

---

## 🗣️ Example Voice Commands

```
"Open Chrome"                          → Launches Google Chrome
"Play Shape of You on YouTube"         → Opens YouTube and plays
"What's the weather in Mumbai"         → Current weather report
"Increase volume"                      → System volume up
"What is artificial intelligence?"     → LLM-powered answer 🧠
"Change voice to male"                 → Switches voice instantly
"Tell me the tech news"               → Latest tech headlines
"Battery status"                       → Battery level + charging state
"Set brightness to 70"                → Adjusts screen brightness
"Clear memory"                        → Resets conversation context
"Goodbye"                             → Exits gracefully
```

---

## 🛠️ Tech Stack

| Component | Technology | Cost |
|-----------|------------|------|
| Speech Recognition | Faster Whisper (local, GPU) | Free |
| Text-to-Speech | Edge-TTS (natural voices) | Free |
| LLM / AI Brain | Groq API + Llama 3.1 8B | Free tier |
| GUI | PyQt6 (floating panel) | Free |
| Volume Control | pycaw (Windows COM) | Free |
| Brightness | screen-brightness-control | Free |
| System Monitoring | psutil | Free |
| Weather | OpenWeatherMap API | Free tier |
| News | NewsAPI + Google RSS | Free tier |
| YouTube | pywhatkit | Free |

> **Total cost: $0/month** — All components use free or local models.

---

## ⚡ Performance

| Metric | Value |
|--------|-------|
| Wake Word Detection | < 200ms |
| Speech-to-Text | < 1s (GPU) / ~2s (CPU) |
| LLM Response | < 500ms (Groq) |
| Text-to-Speech | < 300ms |
| End-to-End Latency | ~1.5s voice-to-voice |
| Memory Usage | ~400MB RAM |

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| "No speech detected" | Check microphone permissions in Windows Settings |
| "LLM not responding" | Get free API key from [console.groq.com](https://console.groq.com/keys) |
| Weather/News errors | Add API keys to `.env` file |
| GUI not showing | Install PyQt6: `pip install PyQt6`, use `--gui` flag |
| Slow STT | Enable GPU: `pip install faster-whisper[gpu]` |

---

## 📄 License

MIT License — Feel free to use, modify, and distribute!

## 🙏 Acknowledgments

- [Faster Whisper](https://github.com/guillaumekln/faster-whisper) — Lightning-fast speech recognition
- [Edge-TTS](https://github.com/rany2/edge-tts) — Natural Microsoft voices
- [Groq](https://groq.com/) — Blazing-fast LLM inference
- [pycaw](https://github.com/AndreMiras/pycaw) — Windows audio control

---

<div align="center">

**Built with ❤️ by [Prince Singh](https://github.com/princesingh-ai-dev)**

⭐ Star this repo if you find it useful!

</div>
