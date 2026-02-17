"""
Jarvis Voice Assistant - Enhanced Main Entry Point
Features: LLM Q&A, Wake Word, GUI, Speak-to-Interrupt, Conversation Memory
"""
import sys
import os
import signal
import time
import threading

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.speech_to_text import SpeechToText
from core.enhanced_tts import InterruptibleTTS
from core.command_parser import CommandParser, CommandResult
from core.llm_brain import LLMBrain
from core.wake_word import SimpleWakeWordDetector

from features.app_control import AppController
from features.system_control import SystemController
from features.system_info import SystemInfo
from features.weather import WeatherService
from features.news import NewsService
from features.youtube_player import YouTubePlayer
from features.web_search import WebSearch
from features.ai_tools import AIToolsService

import config


class EnhancedJarvisAssistant:
    """
    Enhanced Jarvis Voice Assistant with:
    - Smart Q&A via LLM (Groq API)
    - Wake Word Detection
    - Speak-to-Interrupt
    - Conversation Memory
    - Voice Customization
    """
    
    def __init__(self, use_gui: bool = True, use_wake_word: bool = False):
        """
        Initialize Enhanced Jarvis.
        
        Args:
            use_gui: Whether to show the GUI
            use_wake_word: Whether to use wake word detection
        """
        print("[*] Initializing Enhanced Jarvis Voice Assistant...")
        
        # Core modules
        self.stt = SpeechToText(
            model_size=config.WHISPER_MODEL,
            device=config.WHISPER_DEVICE,
            compute_type=config.WHISPER_COMPUTE_TYPE,
            sample_rate=config.SAMPLE_RATE,
            silence_threshold=config.SILENCE_THRESHOLD,
            silence_duration=config.SILENCE_DURATION,
            max_duration=config.MAX_RECORD_DURATION,
        )
        
        self.tts = InterruptibleTTS(
            voice=config.TTS_VOICE,
            rate=config.TTS_RATE,
            volume=config.TTS_VOLUME,
            on_interrupted=self._on_speech_interrupted,
            on_speech_start=self._on_speech_start,
            on_speech_end=self._on_speech_end
        )
        
        self.parser = CommandParser()
        self.llm = LLMBrain()
        
        # Feature modules
        self.app_controller = AppController()
        self.system_controller = SystemController()
        self.system_info = SystemInfo()
        self.weather = WeatherService()
        self.news = NewsService()
        self.youtube = YouTubePlayer()
        self.web_search = WebSearch()
        self.ai_tools = AIToolsService()
        
        # Register command handlers
        self._register_handlers()
        
        # State
        self.running = False
        self.listening = False
        self.speaking = False
        self.interrupted = False
        self.use_gui = use_gui
        self.use_wake_word = use_wake_word
        self.gui = None
        self.wake_detector = None
        
        # Wake word detection (optional)
        if use_wake_word:
            self.wake_detector = SimpleWakeWordDetector(
                on_voice_detected=self._on_wake_word_detected
            )
        
        print("[OK] Enhanced Jarvis initialized successfully!")
    
    def _register_handlers(self):
        """Register all command handlers."""
        # App control
        self.parser.register_handler("open_app", self.app_controller.open_app)
        self.parser.register_handler("close_app", self.app_controller.close_app)
        
        # System control
        self.parser.register_handler("volume_up", self.system_controller.volume_up)
        self.parser.register_handler("volume_down", self.system_controller.volume_down)
        self.parser.register_handler("set_volume", self.system_controller.set_volume_to)
        self.parser.register_handler("mute", self.system_controller.mute)
        self.parser.register_handler("unmute", self.system_controller.unmute)
        self.parser.register_handler("brightness_up", self.system_controller.brightness_up)
        self.parser.register_handler("brightness_down", self.system_controller.brightness_down)
        self.parser.register_handler("set_brightness", self.system_controller.set_brightness_to)
        
        # System info
        self.parser.register_handler("battery", self.system_info.get_battery_status)
        self.parser.register_handler("system_info", self.system_info.get_system_info)
        self.parser.register_handler("temperature", self.system_info.get_temperature)
        self.parser.register_handler("time", self.system_info.get_time)
        self.parser.register_handler("date", self.system_info.get_date)
        
        # Information services
        self.parser.register_handler("weather", self.weather.get_weather)
        self.parser.register_handler("news", self.news.get_news)
        self.parser.register_handler("ai_tools", self.ai_tools.get_trending_tools)
        
        # Media & Web
        self.parser.register_handler("youtube", self.youtube.play)
        self.parser.register_handler("search", self.web_search.search)
        
        # Assistant control
        self.parser.register_handler("help", self._handle_help)
        self.parser.register_handler("stop", self._handle_stop)
        self.parser.register_handler("goodbye", self._handle_goodbye)
        self.parser.register_handler("clear_memory", self._handle_clear_memory)
        self.parser.register_handler("change_voice", self._handle_change_voice)
        
        # Set fallback for LLM-based responses
        self.parser.set_fallback(self._handle_llm_query)
    
    def _handle_help(self, params: str, full_text: str) -> CommandResult:
        """Handle help command."""
        return CommandResult(
            success=True,
            response="I can open and close apps, control volume and brightness, "
                     "tell you the weather, read news, play YouTube videos, "
                     "search the web, and answer your questions intelligently. "
                     "Just ask me anything!"
        )
    
    def _handle_stop(self, params: str, full_text: str) -> CommandResult:
        """Handle stop command."""
        self.tts.stop()
        return CommandResult(success=True, response="Okay, stopped.")
    
    def _handle_goodbye(self, params: str, full_text: str) -> CommandResult:
        """Handle goodbye command."""
        self.running = False
        return CommandResult(success=True, response="Goodbye! Have a great day!")
    
    def _handle_clear_memory(self, params: str, full_text: str) -> CommandResult:
        """Handle clear memory command."""
        self.llm.clear_memory()
        return CommandResult(success=True, response="Conversation memory cleared.")
    
    def _handle_change_voice(self, params: str, full_text: str) -> CommandResult:
        """Handle voice change command."""
        voice_keywords = {
            "male": "guy",
            "female": "jenny",
            "indian": "neerja",
            "british": "sonia",
            "australian": "natasha"
        }
        
        for keyword, voice in voice_keywords.items():
            if keyword in full_text.lower():
                self.tts.set_voice(voice)
                return CommandResult(
                    success=True,
                    response=f"Voice changed to {voice}."
                )
        
        return CommandResult(
            success=True,
            response="Available voices: male, female, Indian, British, Australian."
        )
    
    def _handle_llm_query(self, text: str) -> CommandResult:
        """Use LLM to answer unknown queries."""
        response = self.llm.ask(text)
        return CommandResult(success=True, response=response)
    
    def _on_speech_interrupted(self):
        """Called when user interrupts speech."""
        self.interrupted = True
        print("[*] Speech interrupted by user")
        if self.gui:
            self.gui.set_status("Interrupted - Listening...")
    
    def _on_speech_start(self):
        """Called when speech starts."""
        self.speaking = True
        if self.gui:
            self.gui.set_speaking_state(True)
    
    def _on_speech_end(self):
        """Called when speech ends."""
        self.speaking = False
        if self.gui:
            self.gui.set_speaking_state(False)
    
    def _on_wake_word_detected(self):
        """Called when wake word is detected."""
        print("[WAKE] Wake word detected!")
        if self.gui:
            self.gui.set_status("Wake word detected!")
        # Start listening for command
        self._process_single_command()
    
    def speak(self, text: str):
        """Speak with optional interrupt support based on config."""
        self.interrupted = False
        # Use config setting for interrupt - disabled by default to avoid false triggers
        allow_interrupt = getattr(config, 'INTERRUPT_ENABLED', False)
        completed = self.tts.speak(text, allow_interrupt=allow_interrupt)
        return completed
    
    def listen(self) -> str:
        """Listen for user input."""
        self.listening = True
        if self.gui:
            self.gui.set_listening_state(True)
        
        text = self.stt.listen()
        
        self.listening = False
        if self.gui:
            self.gui.set_listening_state(False)
        
        if text and self.gui:
            self.gui.set_transcript(text)
        
        return text
    
    def process_command(self, text: str) -> CommandResult:
        """Process a voice command."""
        return self.parser.execute(text)
    
    def greet(self):
        """Greet the user."""
        greeting = f"Hello! I'm {config.ASSISTANT_NAME}, your enhanced voice assistant. How can I help you?"
        self.speak(greeting)
    
    def change_voice(self, voice: str):
        """Change TTS voice."""
        self.tts.set_voice(voice)
        if self.gui:
            self.gui.set_response(f"Voice changed to {voice}")
    
    def _process_single_command(self):
        """Process a single command cycle."""
        text = self.listen()
        
        if not text:
            return
        
        # Process command
        result = self.process_command(text)
        
        # Update GUI
        if self.gui and result.response:
            self.gui.set_response(result.response)
        
        # Speak response
        if result.response:
            self.speak(result.response)
    
    def _on_gui_start_listening(self):
        """GUI callback for start listening."""
        self._run_listen_loop()
    
    def _on_gui_stop_listening(self):
        """GUI callback for stop listening."""
        self.listening = False
    
    def _run_listen_loop(self):
        """Run the listen-respond loop."""
        while self.running and self.listening:
            try:
                self._process_single_command()
                time.sleep(0.3)
            except Exception as e:
                print(f"[ERROR] Command processing error: {e}")
    
    def run_console(self):
        """Run in console mode (no GUI)."""
        self.running = True
        
        def signal_handler(sig, frame):
            print("\n[*] Shutting down Jarvis...")
            self.running = False
        
        signal.signal(signal.SIGINT, signal_handler)
        
        # Greet user
        self.greet()
        
        print("\n" + "="*50)
        print("[MIC] Jarvis is listening... (Ctrl+C to exit)")
        print("="*50 + "\n")
        
        # Start wake word detector if enabled
        if self.wake_detector:
            self.wake_detector.start()
            print("[*] Wake word detection enabled. Say 'Jarvis' to activate.")
        
        self.listening = True
        
        while self.running:
            try:
                self._process_single_command()
                
                if not self.running:
                    break
                
                time.sleep(0.3)
                
            except KeyboardInterrupt:
                print("\n[*] Goodbye!")
                break
            except Exception as e:
                print(f"[ERROR] Error: {e}")
                self.speak("Sorry, something went wrong. Please try again.")
        
        # Cleanup
        if self.wake_detector:
            self.wake_detector.stop()
        
        print("[OK] Jarvis has shut down.")
    
    def run_gui(self):
        """Run with GUI interface."""
        try:
            from gui.jarvis_gui import create_gui, PYQT_AVAILABLE
            
            if not PYQT_AVAILABLE:
                print("[WARN] PyQt6 not available. Falling back to console mode.")
                self.run_console()
                return
            
            from PyQt6.QtWidgets import QApplication
            from PyQt6.QtCore import QTimer
            
            app = QApplication.instance()
            if app is None:
                app = QApplication(sys.argv)
            
            self.gui = create_gui(
                on_start_listening=self._on_gui_start_listening,
                on_stop_listening=self._on_gui_stop_listening,
                on_voice_change=self.change_voice,
                on_clear_memory=lambda: self.llm.clear_memory()
            )
            
            self.running = True
            
            # Show GUI
            self.gui.show()
            
            # Greet after a short delay
            QTimer.singleShot(500, self.greet)
            
            # Run Qt event loop
            sys.exit(app.exec())
            
        except ImportError as e:
            print(f"[WARN] GUI import error: {e}")
            print("[*] Falling back to console mode...")
            self.run_console()
    
    def run(self, mode: str = "console"):
        """
        Run Jarvis in specified mode.
        
        Args:
            mode: "console" or "gui"
        """
        if mode == "gui" and self.use_gui:
            self.run_gui()
        else:
            self.run_console()


def main():
    """Entry point."""
    print("""
    +-------------------------------------------------------+
    |                                                       |
    |           J.A.R.V.I.S - Enhanced Edition              |
    |                                                       |
    |           Voice-to-Voice Assistant v2.0               |
    |       LLM + Wake Word + Interrupt + Memory            |
    |                                                       |
    +-------------------------------------------------------+
    """)
    
    # Parse command line arguments
    use_gui = "--gui" in sys.argv or "-g" in sys.argv
    use_wake = "--wake" in sys.argv or "-w" in sys.argv
    
    try:
        jarvis = EnhancedJarvisAssistant(
            use_gui=use_gui,
            use_wake_word=use_wake
        )
        
        if use_gui:
            jarvis.run("gui")
        else:
            jarvis.run("console")
            
    except KeyboardInterrupt:
        print("\n[*] Goodbye!")
    except Exception as e:
        print(f"[FATAL] Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
