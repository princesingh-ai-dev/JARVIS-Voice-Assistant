"""
Command Parser - Intent recognition and command routing
"""
import re
from typing import Callable, Optional, Any
from dataclasses import dataclass


@dataclass
class CommandResult:
    """Result of a command execution."""
    success: bool
    response: str
    data: Any = None


class CommandParser:
    """
    Parse voice commands and route to appropriate handlers.
    Uses keyword matching for reliable intent recognition.
    """
    
    def __init__(self):
        """Initialize the command parser with command patterns."""
        self.commands = {}
        self.fallback_handler = None
        self._register_default_patterns()
    
    def _register_default_patterns(self):
        """Register default command patterns."""
        # Command patterns: (keywords, intent_name)
        self.patterns = {
            # App Control
            "open_app": ["open", "launch", "start", "run"],
            "close_app": ["close", "exit", "quit", "terminate", "kill"],
            
            # System Control
            "volume_up": ["increase volume", "volume up", "louder", "raise volume"],
            "volume_down": ["decrease volume", "volume down", "quieter", "lower volume"],
            "set_volume": ["set volume to", "volume to", "volume at"],
            "mute": ["mute", "silence", "quiet"],
            "unmute": ["unmute", "unsilence"],
            "brightness_up": ["increase brightness", "brightness up", "brighter"],
            "brightness_down": ["decrease brightness", "brightness down", "dimmer"],
            "set_brightness": ["set brightness to", "brightness to", "brightness at"],
            
            # System Info
            "battery": ["battery", "battery status", "power level", "charge"],
            "system_info": ["system info", "system status", "performance", "cpu", "memory", "ram"],
            "temperature": ["temperature", "cpu temp", "how hot"],
            
            # Web & Media
            "youtube": ["play on youtube", "youtube", "play song", "play music", "play video"],
            "search": ["search for", "search", "google", "look up", "find"],
            
            # Information
            "weather": ["weather", "temperature outside", "forecast", "how's the weather"],
            "news": ["news", "headlines", "what's happening", "latest news"],
            "ai_tools": ["ai tools", "trending ai", "artificial intelligence tools", "ai trends"],
            
            # Assistant Control
            "stop": ["stop", "cancel", "never mind", "forget it"],
            "help": ["help", "what can you do", "commands", "capabilities"],
            "goodbye": ["goodbye", "bye", "exit jarvis", "quit jarvis", "shutdown"],
            "time": ["what time", "current time", "time now", "what's the time"],
            "date": ["what date", "today's date", "what day", "current date"],
        }
    
    def register_handler(self, intent: str, handler: Callable):
        """
        Register a handler function for an intent.
        
        Args:
            intent: Intent name (e.g., "open_app")
            handler: Function to call when intent is matched
        """
        self.commands[intent] = handler
    
    def set_fallback(self, handler: Callable):
        """Set fallback handler for unrecognized commands."""
        self.fallback_handler = handler
    
    def parse(self, text: str) -> tuple[str, str]:
        """
        Parse text to extract intent and parameters.
        
        Args:
            text: Input text to parse
            
        Returns:
            Tuple of (intent_name, extracted_params)
        """
        text_lower = text.lower().strip()
        
        if not text_lower:
            return ("empty", "")
        
        # Check each pattern
        for intent, keywords in self.patterns.items():
            for keyword in keywords:
                if keyword in text_lower:
                    # Extract parameters (text after the keyword)
                    idx = text_lower.find(keyword)
                    params = text[idx + len(keyword):].strip()
                    return (intent, params)
        
        # No pattern matched
        return ("unknown", text)
    
    def execute(self, text: str) -> CommandResult:
        """
        Parse and execute a command.
        
        Args:
            text: Voice command text
            
        Returns:
            CommandResult with success status and response
        """
        intent, params = self.parse(text)
        
        if intent == "empty":
            return CommandResult(
                success=False,
                response="I didn't catch that. Could you please repeat?"
            )
        
        if intent in self.commands:
            try:
                handler = self.commands[intent]
                return handler(params, text)
            except Exception as e:
                return CommandResult(
                    success=False,
                    response=f"Error executing command: {str(e)}"
                )
        
        # Use fallback handler if available
        if self.fallback_handler:
            try:
                return self.fallback_handler(text)
            except Exception as e:
                return CommandResult(
                    success=False,
                    response=f"Sorry, I encountered an error: {str(e)}"
                )
        
        return CommandResult(
            success=False,
            response=f"I'm not sure how to handle: {text}"
        )
    
    def get_help(self) -> str:
        """Get help text listing available commands."""
        help_text = """
Here's what I can do:

🖥️ **App Control**
- "Open Chrome" / "Close Notepad"

🔊 **Volume Control**
- "Increase volume" / "Decrease volume"
- "Set volume to 50" / "Mute" / "Unmute"

💡 **Brightness Control**
- "Increase brightness" / "Decrease brightness"
- "Set brightness to 70"

📊 **System Information**
- "Battery status" / "System info" / "Temperature"

🎵 **Media**
- "Play [song] on YouTube"

🔍 **Search**
- "Search for [query]"

🌤️ **Information**
- "What's the weather" / "Tell me the news"
- "Trending AI tools"

⏰ **Utilities**
- "What time is it" / "What's the date"

🛑 **Control**
- "Stop" / "Help" / "Goodbye"
"""
        return help_text.strip()


# Quick test
if __name__ == "__main__":
    parser = CommandParser()
    
    test_commands = [
        "open chrome",
        "play shape of you on youtube",
        "what's the weather in delhi",
        "increase volume",
        "set brightness to 50",
        "tell me the news",
        "search for python tutorials",
        "battery status",
    ]
    
    for cmd in test_commands:
        intent, params = parser.parse(cmd)
        print(f"'{cmd}' -> Intent: {intent}, Params: {params}")
