from PyQt5.QtWidgets import QApplication, QMainWindow, QTextEdit, QStackedWidget, QWidget, QLineEdit, QGridLayout, QVBoxLayout, QPushButton, QFrame, QLabel, QSizePolicy, QHBoxLayout
from PyQt5.QtGui import QIcon, QPainter, QMovie, QTextCharFormat, QFont, QPixmap, QTextBlockFormat, QColor
from PyQt5.QtCore import Qt, QSize, QTimer
from dotenv import dotenv_values

import sys
import os
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

env_vars = dotenv_values(".env")
Assistantname = env_vars.get("Assistantname")

# Use file-location based paths so reads/writes are consistent regardless of CWD
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))  # project root
TempDirPath = os.path.join(BASE_DIR, "Frontend", "Files")
GraphicsDirPath = os.path.join(BASE_DIR, "Frontend", "Graphics")

# ensure the Files directory exists and required files exist with defaults
os.makedirs(TempDirPath, exist_ok=True)
for fname, default in [("Mic.data", "False"), ("Status.data", ""), ("Responses.data", ""), ("AssistantStatus.data", "Available...")]:
    fpath = os.path.join(TempDirPath, fname)
    if not os.path.exists(fpath):
        with open(fpath, "w", encoding="utf-8") as f:
            f.write(default)

def GraphicsDirectoryPath(Filename):
    return os.path.abspath(os.path.join(GraphicsDirPath, Filename))

def TempDirectoryPath(Filename):
    return os.path.join(TempDirPath, Filename)

old_chat_message = ""

def AnswerModifier(Answer):
    lines = Answer.split('/n')
    non_empty_lines = [line for line in lines if line.strip()]
    modified_answer = "\n".join(non_empty_lines)
    return modified_answer

def QueryModifier(Query):
    new_query = Query.lower().strip()
    query_words = new_query.split()
    question_words = ["how", "what", "when", "why", "which", "whom", "can you", "what's", "where's", "how's"]
    if any(word + " " in new_query for word in question_words):
        if query_words[-1][-1] in ['.', '?', '!']:
            new_query = new_query[:-1] + "?"
        else:
            new_query += "?"
    else:
        if query_words[-1][-1] in ['.', '?', '!']:
            new_query = new_query[:-1] + "."
        else:
            new_query += "."
    return new_query.capitalize()

def SetMicrophoneStatus(Command):
    with open(TempDirectoryPath('Mic.data'), "w", encoding="utf-8") as file:
        file.write(Command)

def GetMicrophoneStatus():
    try:
        with open(TempDirectoryPath('Mic.data'), "r", encoding="utf-8") as file:
            Status = file.read().strip()
    except FileNotFoundError:
        Status = "False"
    return Status

def SetAssistantStatus(Status):
    with open(TempDirectoryPath('AssistantStatus.data'), "w", encoding="utf-8") as file:
        file.write(Status)

def GetAssistantStatus():
    try:
        with open(TempDirectoryPath('AssistantStatus.data'), "r", encoding="utf-8") as file:
            Status = file.read().strip()
    except FileNotFoundError:
        Status = "Available..."
    return Status

def MicButtonInitialed():
    SetMicrophoneStatus("True")

def MicButtonClosed():
    SetMicrophoneStatus("False")

def ShowTextScreen(Text):
    with open(TempDirectoryPath('Responses.data'), "w", encoding='utf-8') as file:
        file.write(Text)

class MessageScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        screen = QApplication.primaryScreen()
        geometry = screen.availableGeometry()
        screen_width = geometry.width()
        screen_height = geometry.height()

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(10, 40, 40, 100)
        main_layout.setSpacing(10)

        self.chat_section = ChatSection()
        main_layout.addWidget(self.chat_section)

        # Add status label below chat
        self.label = QLabel("")
        self.label.setStyleSheet("color: white; font-size: 16px; margin-right: 20px;")
        self.label.setAlignment(Qt.AlignRight)
        main_layout.addWidget(self.label, alignment=Qt.AlignRight)

        self.setLayout(main_layout)
        self.setStyleSheet("background-color: black;")
        self.setFixedHeight(screen_height)
        self.setFixedWidth(screen_width)

global_chat_display = None

class ChatSection(QWidget):
    def __init__(self):
        super(ChatSection, self).__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 40, 40, 100)
        layout.setSpacing(10)

        # Chat Display
        self.chat_text_edit = QTextEdit()
        self.chat_text_edit.setReadOnly(True)
        self.chat_text_edit.setTextInteractionFlags(Qt.NoTextInteraction)
        self.chat_text_edit.setFrameStyle(QFrame.NoFrame)
        font = QFont()
        font.setPointSize(13)
        self.chat_text_edit.setFont(font)
        layout.addWidget(self.chat_text_edit)

        self.setSizePolicy(QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding))
        layout.setSizeConstraint(QVBoxLayout.SetDefaultConstraint)

        text_color_text = QTextCharFormat()
        text_color_text.setForeground(QColor(Qt.blue))
        self.chat_text_edit.setCurrentCharFormat(text_color_text)

        # GIF Animation
        self.gif_label = QLabel()
        self.gif_label.setStyleSheet("border: none;")
        movie_path = GraphicsDirectoryPath('Jarvis.gif')
        movie = QMovie(movie_path)

        if not movie.isValid():
            print(f"Invalid GIF file at {movie_path}")
        else:
            movie.setScaledSize(QSize(480, 270))
            self.gif_label.setAlignment(Qt.AlignRight | Qt.AlignBottom)
            self.gif_label.setMovie(movie)
            movie.start()
            layout.addWidget(self.gif_label)

        # Status Text (e.g., "Listening..." / "Translating...")
        self.label = QLabel("")
        self.label.setStyleSheet("color: white; font-size:16px; margin-right: 195px; border: none; margin-top: -30px;")
        self.label.setAlignment(Qt.AlignRight)
        layout.addWidget(self.label)

        # Mic Button
        self.mic_button = QPushButton()
        self.mic_button.setIcon(QIcon(GraphicsDirectoryPath("Mic_off.png")))
        self.mic_button.setIconSize(QSize(28, 28))
        self.mic_button.setFixedSize(64, 64)
        self.mic_button.setStyleSheet("""
            QPushButton {
                background-color: #1E90FF;
                border-radius: 32px;
                border: none;
            }
            QPushButton:hover {
                background-color: #3AA0FF;
            }
        """)
        self.mic_button.clicked.connect(self.toggle_icon)
        layout.addWidget(self.mic_button, alignment=Qt.AlignCenter)

        # Initialize mic state
        self.toggled = GetMicrophoneStatus() == "True"
        if self.toggled:
            self.mic_button.setIcon(QIcon(GraphicsDirectoryPath('Mic_on.png')))
            self.label.setText("Listening...")
        else:
            self.mic_button.setIcon(QIcon(GraphicsDirectoryPath('Mic_off.png')))
            self.label.setText("Available...")

        # Timer for chat updates
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.loadMessages)
        self.timer.timeout.connect(self.SpeechRecogText)
        self.timer.start(200)

        self.chat_text_edit.viewport().installEventFilter(self)

        # Scrollbar styling
        self.setStyleSheet("""
            QScrollBar:vertical {
                border:none;
                background:black;
                width: 10px;
                margin: 0px 0px 0px 0px;
            }
            QScrollBar::handle:vertical {
                background: white;
                min-height: 20px;
            }
            QScrollBar::add-line:vertical {
                background: black;
                subcontrol-position: bottom;
                subcontrol-origin: margin;
                height:10px;
            }
            QScrollBar::sub-line:vertical {
                background: black;
                subcontrol-position: top;
                subcontrol-origin: margin;
                height:10px;
            }
            QScrollBar::up-arrow:vertical, QScrollBar::down-arrow:vertical {
                background: none;
                border:none;
                color:none;
            }
            QScrollBar::up-page:vertical, QScrollBar::down-page:vertical {
                background: none;
            }
        """)

    def toggle_icon(self):
        """Toggle mic state and update UI accordingly."""
        try:
            self.toggled = not self.toggled

            if self.toggled:
                self.mic_button.setIcon(QIcon(GraphicsDirectoryPath('Mic_on.png')))
                SetMicrophoneStatus("True")
                SetAssistantStatus("Listening...")
                self.label.setText("Listening...")
            else:
                self.mic_button.setIcon(QIcon(GraphicsDirectoryPath('Mic_off.png')))
                SetMicrophoneStatus("False")
                SetAssistantStatus("Available...")
                self.label.setText("Available...")
        except Exception as e:
            print(f"[toggle_icon Error] {e}")

    def loadMessages(self):
        global old_chat_message
        try:
            with open(TempDirectoryPath('Responses.data'), "r", encoding='utf-8') as file:
                messages = file.read()
                if not messages or messages == old_chat_message:
                    return
                self.addMessage(messages, 'White')
                old_chat_message = messages
        except Exception as e:
            print(f"[loadMessages Error] {e}")

    def SpeechRecogText(self):
        try:
            status = GetAssistantStatus()
            self.label.setText(status)
        except Exception as e:
            print(f"[SpeechRecogText Error] {e}")

    def addMessage(self, message, color):
        cursor = self.chat_text_edit.textCursor()
        formatm = QTextBlockFormat()
        formatm.setTopMargin(10)
        formatm.setLeftMargin(10)
        cursor.setBlockFormat(formatm)

        char_format = QTextCharFormat()
        char_format.setForeground(QColor(color))
        cursor.setCharFormat(char_format)

        cursor.insertText(message + "\n")
        self.chat_text_edit.setTextCursor(cursor)

def ShowTextToScreen(text: str):
    global global_chat_display
    if global_chat_display:
        global_chat_display.append(text)
    else:
        print("[GUI ERROR] global_chat_display not initialized.")

class InitialScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        screen = QApplication.primaryScreen()
        geometry = screen.availableGeometry()
        screen_width = geometry.width()
        screen_height = geometry.height()

        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)

        # GIF Display
        self.gif_label = QLabel()
        self.gif_label.setAlignment(Qt.AlignCenter)
        gif_path = GraphicsDirectoryPath("Jarvis.gif")
        self.movie = QMovie(gif_path)
        if not self.movie.isValid():
            print(f"❌ GIF not found or invalid at path: {gif_path}")
        else:
            self.movie.setScaledSize(QSize(300, 300))
            self.gif_label.setMovie(self.movie)
            self.movie.start()

        # Status Label
        self.label = QLabel("")
        self.label.setStyleSheet("color: white; font-size: 16px; margin-bottom:0;")
        self.label.setAlignment(Qt.AlignCenter)

        # Mic Icon
        self.icon_label = QLabel()
        self.toggled = GetMicrophoneStatus() == "True"
        if self.toggled:
            self.load_icon("Mic_on.png", 60, 60)
            self.label.setText("Listening...")
        else:
            self.load_icon("Mic_off.png", 60, 60)
            self.label.setText("Available...")
        self.icon_label.setFixedSize(150, 150)
        self.icon_label.setAlignment(Qt.AlignCenter)
        self.icon_label.mousePressEvent = self.toggle_icon

        # Layout
        content_layout.addWidget(self.gif_label, alignment=Qt.AlignCenter)
        content_layout.addWidget(self.label, alignment=Qt.AlignCenter)
        content_layout.addWidget(self.icon_label, alignment=Qt.AlignCenter)
        content_layout.setContentsMargins(0, 0, 0, 150)

        self.setLayout(content_layout)
        self.setFixedHeight(screen_height)
        self.setFixedWidth(screen_width)
        self.setStyleSheet("background-color: black;")

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_status)
        self.timer.start(200)

    def load_icon(self, path, width=60, height=60):
        pixmap = QPixmap(GraphicsDirectoryPath(path))
        new_pixmap = pixmap.scaled(width, height)
        self.icon_label.setPixmap(new_pixmap)

    def toggle_icon(self, event=None):
        """Toggle mic state and update UI accordingly."""
        try:
            self.toggled = not self.toggled

            if self.toggled:
                self.load_icon("Mic_on.png", 60, 60)
                SetMicrophoneStatus("True")
                SetAssistantStatus("Listening...")
                self.label.setText("Listening...")
            else:
                self.load_icon("Mic_off.png", 60, 60)
                SetMicrophoneStatus("False")
                SetAssistantStatus("Available...")
                self.label.setText("Available...")
        except Exception as e:
            print(f"[toggle_icon Error] {e}")

    def update_status(self):
        """Update the status label from the data file."""
        try:
            status = GetAssistantStatus()
            self.label.setText(status)
        except Exception as e:
            print(f"[update_status Error] {e}")

class CustomTopBar(QWidget):
    def __init__(self, parent, stacked_widget):
        super().__init__(parent)
        self.initUI()
        self.current_screen = None
        self.stacked_widget = stacked_widget

    def initUI(self):
        self.setFixedHeight(50)
        layout = QHBoxLayout(self)
        layout.setAlignment(Qt.AlignRight)
        home_button = QPushButton()
        home_icon = QIcon(GraphicsDirectoryPath('Home.png'))
        home_button.setIcon(home_icon)
        home_button.setText(" Home")
        home_button.setStyleSheet("height: 40px; line-height:40px; background-color:white; color: black")
        message_button = QPushButton()
        message_icon = QIcon(GraphicsDirectoryPath('Chats.png'))
        message_button.setIcon(message_icon)
        message_button.setText(" Chat")
        message_button.setStyleSheet("height: 40px; line-height: 40px; background-color:white ; color: black")
        minimize_button = QPushButton()
        minimize_icon = QIcon(GraphicsDirectoryPath('Minimize2.png'))
        minimize_button.setIcon(minimize_icon)
        minimize_button.setStyleSheet("background-color: white")
        minimize_button.clicked.connect(self.minimizeWindow)
        self.maximize_button = QPushButton()
        self.maximize_icon = QIcon(GraphicsDirectoryPath('Maximize.png'))
        self.restore_icon = QIcon(GraphicsDirectoryPath('Minimize.png'))
        self.maximize_button.setIcon(self.maximize_icon)
        self.maximize_button.setFlat(True)
        self.maximize_button.setStyleSheet("background-color:white")
        self.maximize_button.clicked.connect(self.maximizeWindow)
        close_button = QPushButton()
        close_icon = QIcon(GraphicsDirectoryPath('Close.png'))
        close_button.setIcon(close_icon)
        close_button.setStyleSheet("background-color: white")
        close_button.clicked.connect(self.closeWindow)
        line_frame = QFrame()
        line_frame.setFixedHeight(1)
        line_frame.setFrameShape(QFrame.HLine)
        line_frame.setFrameShadow(QFrame.Sunken)
        line_frame.setStyleSheet("border-color:black;")
        title_label = QLabel(f" {str(Assistantname).capitalize()} AI   ")
        title_label.setStyleSheet("color: black; font-size: 18px;; background-color: white")
        home_button.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(0))
        message_button.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(1))
        layout.addWidget(title_label)
        layout.addStretch(1)
        layout.addWidget(home_button)
        layout.addWidget(message_button)
        layout.addStretch(1)
        layout.addWidget(minimize_button)
        layout.addWidget(self.maximize_button)
        layout.addWidget(close_button)
        layout.addWidget(line_frame)
        self.draggable = True
        self.offset = None

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), Qt.white)
        super().paintEvent(event)

    def minimizeWindow(self):
        self.parent().showMinimized()

    def maximizeWindow(self):
        if self.parent().isMaximized():
            self.parent().showNormal()
            self.maximize_button.setIcon(self.maximize_icon)
        else:
            self.parent().showMaximized()
            self.maximize_button.setIcon(self.restore_icon)

    def closeWindow(self):
        self.parent().close()

    def mousePressEvent(self, event):
        if self.draggable:
            self.offset = event.pos()

    def mouseMoveEvent(self, event):
        if self.draggable and self.offset:
            new_pos = event.globalPos() - self.offset
            self.parent().move(new_pos)

    def showMessageScreen(self):
        if self.current_screen is not None:
            self.current_screen.hide()

        message_screen = MessageScreen(self)
        layout = self.parent().layout()
        if layout is not None:
            layout.addWidget(message_screen)
        self.current_screen = message_screen

    def showInitialScreen(self):
        if self.current_screen is not None:
            self.current_screen.hide()

        initial_screen = InitialScreen(self)
        layout = self.parent().layout()
        if layout is not None:
            layout.addWidget(initial_screen)
        self.current_screen = initial_screen

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.initUI()

    def initUI(self):
        desktop = QApplication.desktop()
        screen_width = desktop.screenGeometry().width()
        screen_height = desktop.screenGeometry().height()
        stacked_widget = QStackedWidget(self)
        initial_screen = InitialScreen()
        message_screen = MessageScreen()
        stacked_widget.addWidget(initial_screen)
        stacked_widget.addWidget(message_screen)
        self.setGeometry(0, 0, screen_width, screen_height)
        self.setStyleSheet("background-color: black;")
        top_bar = CustomTopBar(self, stacked_widget)
        self.setMenuWidget(top_bar)
        self.setCentralWidget(stacked_widget)
        self.setWindowTitle(f"{Assistantname} AI Assistant")

def GraphicalUserInterface():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    GraphicalUserInterface()