"""
Jarvis Voice Assistant - Main Entry Point
Voice-to-voice interactive assistant for laptop control
"""
import sys
import os
import signal
import time

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.speech_to_text import SpeechToText
from core.text_to_speech import TextToSpeech
from core.command_parser import CommandParser, CommandResult

from features.app_control import AppController
from features.system_control import SystemController
from features.system_info import SystemInfo
from features.weather import WeatherService
from features.news import NewsService
from features.youtube_player import YouTubePlayer
from features.web_search import WebSearch
from features.ai_tools import AIToolsService

import config


class JarvisAssistant:
    """Main Jarvis Voice Assistant orchestrator."""
    
    def __init__(self):
        """Initialize Jarvis with all modules."""
        print("[*] Initializing Jarvis Voice Assistant...")
        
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
        
        self.tts = TextToSpeech(
            voice=config.TTS_VOICE,
            rate=config.TTS_RATE,
            volume=config.TTS_VOLUME,
        )
        
        self.parser = CommandParser()
        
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
        
        print("[OK] Jarvis initialized successfully!")
    
    def _register_handlers(self):
        """Register all command handlers with the parser."""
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
        
        # Set fallback for unknown commands
        self.parser.set_fallback(self._handle_unknown)
    
    def _handle_help(self, params: str, full_text: str) -> CommandResult:
        """Handle help command."""
        help_text = self.parser.get_help()
        return CommandResult(
            success=True,
            response="Here's what I can do. " + 
                     "I can open and close apps, control volume and brightness, " +
                     "tell you the weather, read news headlines, play YouTube videos, " +
                     "search the web, and provide system information."
        )
    
    def _handle_stop(self, params: str, full_text: str) -> CommandResult:
        """Handle stop command."""
        return CommandResult(
            success=True,
            response="Okay, cancelled."
        )
    
    def _handle_goodbye(self, params: str, full_text: str) -> CommandResult:
        """Handle goodbye command."""
        self.running = False
        return CommandResult(
            success=True,
            response="Goodbye! Have a great day!"
        )
    
    def _handle_unknown(self, text: str) -> CommandResult:
        """Handle unknown commands."""
        return CommandResult(
            success=False,
            response=f"I'm not sure how to help with that. Say 'help' to see what I can do."
        )
    
    def speak(self, text: str):
        """Speak a response."""
        self.tts.speak(text)
    
    def listen(self) -> str:
        """Listen for user input."""
        return self.stt.listen()
    
    def process_command(self, text: str) -> CommandResult:
        """Process a voice command."""
        return self.parser.execute(text)
    
    def greet(self):
        """Greet the user."""
        greeting = f"Hello! I'm {config.ASSISTANT_NAME}, your voice assistant. How can I help you today?"
        self.speak(greeting)
    
    def run(self):
        """Main loop - continuously listen and respond."""
        self.running = True
        
        # Setup signal handler for graceful shutdown
        def signal_handler(sig, frame):
            print("\n[*] Shutting down Jarvis...")
            self.running = False
        
        signal.signal(signal.SIGINT, signal_handler)
        
        # Greet user
        self.greet()
        
        print("\n" + "="*50)
        print("[MIC] Jarvis is listening... (Ctrl+C to exit)")
        print("="*50 + "\n")
        
        while self.running:
            try:
                # Listen for command
                text = self.listen()
                
                if not text:
                    continue
                
                # Check for wake word (optional - can be disabled)
                text_lower = text.lower()
                
                # Process command
                result = self.process_command(text)
                
                # Speak response
                if result.response:
                    self.speak(result.response)
                
                # Check if we should exit
                if not self.running:
                    break
                
                # Small delay before next listen
                time.sleep(0.5)
                
            except KeyboardInterrupt:
                print("\n[*] Goodbye!")
                break
            except Exception as e:
                print(f"[ERROR] Error: {e}")
                self.speak("Sorry, something went wrong. Please try again.")
                continue
        
        print("[OK] Jarvis has shut down.")


def main():
    """Entry point."""
    print("""
    +-------------------------------------------------------+
    |                                                       |
    |               J A R V I S                             |
    |                                                       |
    |         Voice-to-Voice Assistant v1.0                 |
    |                                                       |
    +-------------------------------------------------------+
    """)
    
    try:
        jarvis = JarvisAssistant()
        jarvis.run()
    except KeyboardInterrupt:
        print("\n[*] Goodbye!")
    except Exception as e:
        print(f"[FATAL] Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
