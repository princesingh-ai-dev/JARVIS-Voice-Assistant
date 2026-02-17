"""
Jarvis Voice Assistant - Configuration
Enhanced Edition with LLM, GUI, Wake Word, and more
"""
import os
from dotenv import load_dotenv

load_dotenv()

# === ASSISTANT SETTINGS ===
ASSISTANT_NAME = "Jarvis"
WAKE_WORD = "jarvis"
WAKE_WORD_ENABLED = False  # Set to True to enable wake word detection

# === SPEECH-TO-TEXT SETTINGS ===
# Using 'medium' model for best accuracy (downloads ~1.5GB once)
# Options: tiny (fastest), base, small, medium (recommended), large (most accurate)
WHISPER_MODEL = "medium"
WHISPER_DEVICE = "cuda"  # Use "cuda" for RTX 2050
WHISPER_COMPUTE_TYPE = "float16"  # Best for GPU

# === TEXT-TO-SPEECH SETTINGS ===
# Available voices: neerja, prabhat (Indian), jenny, guy, aria (US), sonia, ryan (UK)
TTS_VOICE = "en-IN-NeerjaNeural"  # Indian English female voice
TTS_RATE = "+10%"  # Speech rate adjustment
TTS_VOLUME = "+0%"  # Volume adjustment

# === SPEAK-TO-INTERRUPT SETTINGS ===
INTERRUPT_ENABLED = False  # Set True to allow interrupting while assistant speaks
INTERRUPT_THRESHOLD = 0.1  # Audio level to trigger interrupt (higher = less sensitive)

# === AUDIO SETTINGS (Optimized for accuracy) ===
SAMPLE_RATE = 16000  # Whisper optimal sample rate
CHANNELS = 1
SILENCE_THRESHOLD = 0.008  # Lower threshold for better speech detection
SILENCE_DURATION = 1.2  # Slightly faster response after speech ends
MAX_RECORD_DURATION = 15  # Extended recording duration for longer commands

# === LLM SETTINGS (For Smart Q&A) ===
# Get free API key at: https://console.groq.com/keys
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
LLM_MODEL = "llama-3.1-8b-instant"  # Fast, free model
LLM_MAX_TOKENS = 150  # Keep responses concise

# === CONVERSATION MEMORY ===
MEMORY_ENABLED = True
MAX_MEMORY_MESSAGES = 20  # Number of messages to remember

# === GUI SETTINGS ===
GUI_ENABLED = True  # Set to False for console-only mode
GUI_ALWAYS_ON_TOP = True
GUI_OPACITY = 0.95

# === API KEYS (Get free keys from respective services) ===
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY", "")
NEWS_API_KEY = os.getenv("NEWS_API_KEY", "")

# === DEFAULT LOCATION ===
DEFAULT_CITY = "Delhi"
DEFAULT_COUNTRY = "IN"

# === APPLICATION PATHS (Windows) ===
APP_PATHS = {
    "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "firefox": r"C:\Program Files\Mozilla Firefox\firefox.exe",
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "explorer": "explorer.exe",
    "cmd": "cmd.exe",
    "spotify": r"C:\Users\{}\AppData\Roaming\Spotify\Spotify.exe",
    "code": r"C:\Users\{}\AppData\Local\Programs\Microsoft VS Code\Code.exe",
}

