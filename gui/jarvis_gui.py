"""
Advanced GUI for Jarvis Voice Assistant
Modern floating panel with glassmorphism design, animations, and waveform visualizer
"""
import sys
import threading
import time
import math
import numpy as np
from typing import Optional, Callable, List
from collections import deque

try:
    from PyQt6.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
        QLabel, QPushButton, QComboBox, QSlider, QFrame, QGraphicsOpacityEffect,
        QSystemTrayIcon, QMenu
    )
    from PyQt6.QtCore import (
        Qt, QTimer, QPropertyAnimation, QEasingCurve, pyqtSignal, QObject,
        QPoint, QSize, QThread
    )
    from PyQt6.QtGui import (
        QPainter, QColor, QPen, QBrush, QLinearGradient, QFont,
        QPainterPath, QIcon, QAction
    )
    PYQT_AVAILABLE = True
except ImportError:
    PYQT_AVAILABLE = False
    print("[WARN] PyQt6 not installed. GUI features disabled.")
    print("[INFO] Install with: pip install PyQt6")


if PYQT_AVAILABLE:
    
    class SignalBridge(QObject):
        """Bridge for thread-safe signal communication."""
        update_status = pyqtSignal(str)
        update_transcript = pyqtSignal(str)
        update_response = pyqtSignal(str)
        update_waveform = pyqtSignal(list)
        set_listening = pyqtSignal(bool)
        set_speaking = pyqtSignal(bool)
    
    
    class WaveformWidget(QWidget):
        """Animated waveform visualizer widget."""
        
        def __init__(self, parent=None):
            super().__init__(parent)
            self.setMinimumHeight(60)
            self.setMaximumHeight(80)
            
            self.bars = 32
            self.bar_values = [0.1] * self.bars
            self.target_values = [0.1] * self.bars
            self.animation_timer = QTimer(self)
            self.animation_timer.timeout.connect(self._animate)
            self.animation_timer.start(30)  # ~33 FPS
            
            self.is_active = False
            self.color_primary = QColor(0, 200, 255)  # Cyan
            self.color_secondary = QColor(100, 100, 255)  # Purple
        
        def set_active(self, active: bool):
            """Set whether the waveform is actively receiving audio."""
            self.is_active = active
        
        def update_audio(self, audio_levels: List[float]):
            """Update the waveform with new audio levels."""
            if len(audio_levels) >= self.bars:
                self.target_values = audio_levels[:self.bars]
            else:
                # Interpolate to fill bars
                for i in range(self.bars):
                    idx = int(i * len(audio_levels) / self.bars)
                    self.target_values[i] = audio_levels[min(idx, len(audio_levels)-1)]
        
        def _animate(self):
            """Animate bars towards target values."""
            changed = False
            for i in range(self.bars):
                if self.is_active:
                    # Add some randomness when active
                    target = self.target_values[i] + np.random.uniform(-0.05, 0.05)
                else:
                    target = 0.1 + np.random.uniform(0, 0.05)
                
                # Smooth interpolation
                diff = target - self.bar_values[i]
                self.bar_values[i] += diff * 0.3
                changed = True
            
            if changed:
                self.update()
        
        def paintEvent(self, event):
            """Draw the waveform bars."""
            painter = QPainter(self)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            
            width = self.width()
            height = self.height()
            bar_width = (width / self.bars) * 0.7
            gap = (width / self.bars) * 0.3
            
            for i, value in enumerate(self.bar_values):
                x = i * (bar_width + gap) + gap / 2
                bar_height = max(4, value * height * 0.8)
                y = (height - bar_height) / 2
                
                # Gradient color based on position and activity
                if self.is_active:
                    t = i / self.bars
                    r = int(self.color_primary.red() * (1-t) + self.color_secondary.red() * t)
                    g = int(self.color_primary.green() * (1-t) + self.color_secondary.green() * t)
                    b = int(self.color_primary.blue() * (1-t) + self.color_secondary.blue() * t)
                    color = QColor(r, g, b, 200)
                else:
                    color = QColor(100, 100, 100, 100)
                
                painter.setBrush(QBrush(color))
                painter.setPen(Qt.PenStyle.NoPen)
                
                # Draw rounded bar
                path = QPainterPath()
                path.addRoundedRect(x, y, bar_width, bar_height, bar_width/2, bar_width/2)
                painter.drawPath(path)
    
    
    class GlassPanel(QFrame):
        """Glassmorphism styled panel."""
        
        def __init__(self, parent=None):
            super().__init__(parent)
            self.setStyleSheet("""
                GlassPanel {
                    background-color: rgba(20, 20, 30, 200);
                    border: 1px solid rgba(255, 255, 255, 30);
                    border-radius: 16px;
                }
            """)
    
    
    class JarvisGUI(QMainWindow):
        """
        Modern floating GUI for Jarvis Voice Assistant.
        Features glassmorphism design, waveform visualizer, and smooth animations.
        """
        
        def __init__(
            self,
            on_start_listening: Optional[Callable] = None,
            on_stop_listening: Optional[Callable] = None,
            on_voice_change: Optional[Callable] = None,
            on_clear_memory: Optional[Callable] = None
        ):
            super().__init__()
            
            self.on_start_listening = on_start_listening
            self.on_stop_listening = on_stop_listening
            self.on_voice_change = on_voice_change
            self.on_clear_memory = on_clear_memory
            
            # Signal bridge for thread-safe updates
            self.signals = SignalBridge()
            self.signals.update_status.connect(self._update_status)
            self.signals.update_transcript.connect(self._update_transcript)
            self.signals.update_response.connect(self._update_response)
            self.signals.update_waveform.connect(self._update_waveform)
            self.signals.set_listening.connect(self._set_listening)
            self.signals.set_speaking.connect(self._set_speaking)
            
            self._setup_ui()
            self._setup_tray()
            
            self.is_listening = False
            self.is_speaking = False
        
        def _setup_ui(self):
            """Setup the user interface."""
            # Window properties
            self.setWindowTitle("Jarvis")
            self.setFixedSize(400, 500)
            self.setWindowFlags(
                Qt.WindowType.FramelessWindowHint |
                Qt.WindowType.WindowStaysOnTopHint |
                Qt.WindowType.Tool
            )
            self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
            
            # Central widget
            central = QWidget()
            self.setCentralWidget(central)
            layout = QVBoxLayout(central)
            layout.setContentsMargins(10, 10, 10, 10)
            
            # Main glass panel
            self.main_panel = GlassPanel()
            panel_layout = QVBoxLayout(self.main_panel)
            panel_layout.setSpacing(12)
            panel_layout.setContentsMargins(20, 20, 20, 20)
            
            # Header
            header = QHBoxLayout()
            
            # Title
            title = QLabel("J.A.R.V.I.S")
            title.setStyleSheet("""
                QLabel {
                    color: #00D4FF;
                    font-size: 24px;
                    font-weight: bold;
                    font-family: 'Segoe UI', Arial;
                }
            """)
            header.addWidget(title)
            
            header.addStretch()
            
            # Close button
            close_btn = QPushButton("×")
            close_btn.setFixedSize(30, 30)
            close_btn.setStyleSheet("""
                QPushButton {
                    background-color: rgba(255, 100, 100, 100);
                    color: white;
                    border: none;
                    border-radius: 15px;
                    font-size: 18px;
                }
                QPushButton:hover {
                    background-color: rgba(255, 100, 100, 180);
                }
            """)
            close_btn.clicked.connect(self.hide)
            header.addWidget(close_btn)
            
            panel_layout.addLayout(header)
            
            # Status indicator
            self.status_label = QLabel("Ready")
            self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.status_label.setStyleSheet("""
                QLabel {
                    color: #888;
                    font-size: 14px;
                    padding: 5px;
                }
            """)
            panel_layout.addWidget(self.status_label)
            
            # Waveform visualizer
            self.waveform = WaveformWidget()
            panel_layout.addWidget(self.waveform)
            
            # Transcript display
            self.transcript_label = QLabel("Say 'Jarvis' to begin...")
            self.transcript_label.setWordWrap(True)
            self.transcript_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.transcript_label.setMinimumHeight(60)
            self.transcript_label.setStyleSheet("""
                QLabel {
                    color: #FFF;
                    font-size: 16px;
                    background-color: rgba(255, 255, 255, 10);
                    border-radius: 8px;
                    padding: 10px;
                }
            """)
            panel_layout.addWidget(self.transcript_label)
            
            # Response display
            self.response_label = QLabel("")
            self.response_label.setWordWrap(True)
            self.response_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.response_label.setMinimumHeight(80)
            self.response_label.setStyleSheet("""
                QLabel {
                    color: #00D4FF;
                    font-size: 14px;
                    background-color: rgba(0, 200, 255, 10);
                    border-radius: 8px;
                    padding: 10px;
                }
            """)
            panel_layout.addWidget(self.response_label)
            
            # Voice selection
            voice_layout = QHBoxLayout()
            voice_label = QLabel("Voice:")
            voice_label.setStyleSheet("color: #AAA; font-size: 12px;")
            voice_layout.addWidget(voice_label)
            
            self.voice_combo = QComboBox()
            self.voice_combo.addItems([
                "Neerja (Indian Female)",
                "Prabhat (Indian Male)",
                "Jenny (US Female)",
                "Guy (US Male)",
                "Aria (US Expressive)"
            ])
            self.voice_combo.setStyleSheet("""
                QComboBox {
                    background-color: rgba(255, 255, 255, 20);
                    color: white;
                    border: 1px solid rgba(255, 255, 255, 30);
                    border-radius: 8px;
                    padding: 8px;
                    min-width: 180px;
                }
                QComboBox::drop-down {
                    border: none;
                }
                QComboBox QAbstractItemView {
                    background-color: #2a2a3a;
                    color: white;
                    selection-background-color: #00D4FF;
                }
            """)
            self.voice_combo.currentIndexChanged.connect(self._on_voice_changed)
            voice_layout.addWidget(self.voice_combo)
            voice_layout.addStretch()
            panel_layout.addLayout(voice_layout)
            
            # Control buttons
            button_layout = QHBoxLayout()
            
            # Listen button
            self.listen_btn = QPushButton("[MIC] Start Listening")
            self.listen_btn.setMinimumHeight(50)
            self.listen_btn.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #00D4FF, stop:1 #6366F1);
                    color: white;
                    border: none;
                    border-radius: 12px;
                    font-size: 16px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #00E5FF, stop:1 #7C7FFF);
                }
                QPushButton:pressed {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #00B4DF, stop:1 #5356E1);
                }
            """)
            self.listen_btn.clicked.connect(self._toggle_listening)
            button_layout.addWidget(self.listen_btn)
            
            panel_layout.addLayout(button_layout)
            
            # Memory control
            memory_layout = QHBoxLayout()
            
            clear_btn = QPushButton("Clear Memory")
            clear_btn.setStyleSheet("""
                QPushButton {
                    background-color: rgba(255, 100, 100, 50);
                    color: #FFA0A0;
                    border: 1px solid rgba(255, 100, 100, 100);
                    border-radius: 8px;
                    padding: 8px 16px;
                    font-size: 12px;
                }
                QPushButton:hover {
                    background-color: rgba(255, 100, 100, 100);
                }
            """)
            clear_btn.clicked.connect(self._on_clear_memory)
            memory_layout.addWidget(clear_btn)
            
            memory_layout.addStretch()
            panel_layout.addLayout(memory_layout)
            
            layout.addWidget(self.main_panel)
            
            # Position at bottom right of screen
            self._position_window()
        
        def _setup_tray(self):
            """Setup system tray icon."""
            # Note: Tray icon requires an icon file
            pass
        
        def _position_window(self):
            """Position window at bottom right of screen."""
            screen = QApplication.primaryScreen().geometry()
            x = screen.width() - self.width() - 20
            y = screen.height() - self.height() - 60
            self.move(x, y)
        
        def _toggle_listening(self):
            """Toggle listening state."""
            if self.is_listening:
                self.is_listening = False
                self.listen_btn.setText("[MIC] Start Listening")
                self.waveform.set_active(False)
                self.status_label.setText("Stopped")
                if self.on_stop_listening:
                    threading.Thread(target=self.on_stop_listening, daemon=True).start()
            else:
                self.is_listening = True
                self.listen_btn.setText("[STOP] Stop Listening")
                self.waveform.set_active(True)
                self.status_label.setText("Listening...")
                if self.on_start_listening:
                    threading.Thread(target=self.on_start_listening, daemon=True).start()
        
        def _on_voice_changed(self, index: int):
            """Handle voice selection change."""
            voice_map = {
                0: "en-IN-NeerjaNeural",
                1: "en-IN-PrabhatNeural",
                2: "en-US-JennyNeural",
                3: "en-US-GuyNeural",
                4: "en-US-AriaNeural"
            }
            voice = voice_map.get(index, "en-IN-NeerjaNeural")
            if self.on_voice_change:
                self.on_voice_change(voice)
        
        def _on_clear_memory(self):
            """Handle clear memory button."""
            if self.on_clear_memory:
                self.on_clear_memory()
            self.response_label.setText("Memory cleared.")
        
        # Thread-safe update methods
        def _update_status(self, text: str):
            self.status_label.setText(text)
        
        def _update_transcript(self, text: str):
            self.transcript_label.setText(f'"{text}"')
        
        def _update_response(self, text: str):
            self.response_label.setText(text)
        
        def _update_waveform(self, levels: list):
            self.waveform.update_audio(levels)
        
        def _set_listening(self, listening: bool):
            self.is_listening = listening
            self.waveform.set_active(listening)
            if listening:
                self.listen_btn.setText("[STOP] Stop Listening")
                self.status_label.setText("Listening...")
            else:
                self.listen_btn.setText("[MIC] Start Listening")
        
        def _set_speaking(self, speaking: bool):
            self.is_speaking = speaking
            if speaking:
                self.status_label.setText("Speaking...")
            else:
                self.status_label.setText("Ready")
        
        # Public API for external updates
        def set_status(self, text: str):
            """Thread-safe status update."""
            self.signals.update_status.emit(text)
        
        def set_transcript(self, text: str):
            """Thread-safe transcript update."""
            self.signals.update_transcript.emit(text)
        
        def set_response(self, text: str):
            """Thread-safe response update."""
            self.signals.update_response.emit(text)
        
        def set_waveform(self, levels: List[float]):
            """Thread-safe waveform update."""
            self.signals.update_waveform.emit(levels)
        
        def set_listening_state(self, listening: bool):
            """Thread-safe listening state update."""
            self.signals.set_listening.emit(listening)
        
        def set_speaking_state(self, speaking: bool):
            """Thread-safe speaking state update."""
            self.signals.set_speaking.emit(speaking)
        
        # Window dragging
        def mousePressEvent(self, event):
            if event.button() == Qt.MouseButton.LeftButton:
                self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
                event.accept()
        
        def mouseMoveEvent(self, event):
            if event.buttons() == Qt.MouseButton.LeftButton and hasattr(self, '_drag_pos'):
                self.move(event.globalPosition().toPoint() - self._drag_pos)
                event.accept()


def create_gui(
    on_start_listening: Optional[Callable] = None,
    on_stop_listening: Optional[Callable] = None,
    on_voice_change: Optional[Callable] = None,
    on_clear_memory: Optional[Callable] = None
) -> Optional['JarvisGUI']:
    """
    Create and return the Jarvis GUI instance.
    
    Args:
        on_start_listening: Callback when user starts listening
        on_stop_listening: Callback when user stops listening
        on_voice_change: Callback when voice is changed
        on_clear_memory: Callback when memory is cleared
        
    Returns:
        JarvisGUI instance or None if PyQt6 is not available
    """
    if not PYQT_AVAILABLE:
        return None
    
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
    
    gui = JarvisGUI(
        on_start_listening=on_start_listening,
        on_stop_listening=on_stop_listening,
        on_voice_change=on_voice_change,
        on_clear_memory=on_clear_memory
    )
    
    return gui


# Quick test
if __name__ == "__main__":
    if PYQT_AVAILABLE:
        app = QApplication(sys.argv)
        
        def on_start():
            print("Started listening")
        
        def on_stop():
            print("Stopped listening")
        
        gui = JarvisGUI(
            on_start_listening=on_start,
            on_stop_listening=on_stop
        )
        gui.show()
        
        # Test updates
        QTimer.singleShot(1000, lambda: gui.set_status("Testing..."))
        QTimer.singleShot(2000, lambda: gui.set_transcript("Hello Jarvis"))
        QTimer.singleShot(3000, lambda: gui.set_response("Hello! How can I help?"))
        
        sys.exit(app.exec())
    else:
        print("PyQt6 not available. Install with: pip install PyQt6")
