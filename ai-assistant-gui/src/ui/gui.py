import threading
import time
from pathlib import Path

from PyQt5.QtCore import QRectF, QTimer, Qt, pyqtSignal
from PyQt5.QtGui import QColor, QFont, QPainter, QPen, QRadialGradient, QTextDocument
from PyQt5.QtPrintSupport import QPrinter
from PyQt5.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from core.brain import process_command
from core.memory import (
    add_conversation,
    build_study_sessions_report_html,
    build_text_export_html,
    get_profile_value,
    set_profile,
)
from services.voice import listen, list_voices, speak, stop_speaking


class JarvisCoreWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.angle = 0
        self.pulse = 0
        self.setMinimumSize(260, 260)

        self.animation_timer = QTimer(self)
        self.animation_timer.timeout.connect(self.tick)
        self.animation_timer.start(35)

    def tick(self):
        self.angle = (self.angle + 3) % 360
        self.pulse = (self.pulse + 1) % 120
        self.update()

    def paintEvent(self, event):
        del event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        width = self.width()
        height = self.height()
        size = min(width, height)
        center_x = width / 2
        center_y = height / 2

        glow = QRadialGradient(center_x, center_y, size / 2)
        glow.setColorAt(0.0, QColor(0, 255, 255, 90))
        glow.setColorAt(0.45, QColor(0, 210, 255, 35))
        glow.setColorAt(1.0, QColor(0, 0, 0, 0))
        painter.setBrush(glow)
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(QRectF(center_x - size / 2, center_y - size / 2, size, size))

        rings = [
            (0.88, QColor(0, 229, 255, 95), 2, self.angle),
            (0.68, QColor(22, 242, 179, 125), 3, -self.angle * 1.4),
            (0.48, QColor(137, 240, 167, 95), 1, self.angle * 0.8),
        ]

        for scale, color, thickness, rotation in rings:
            diameter = size * scale
            rect = QRectF(center_x - diameter / 2, center_y - diameter / 2, diameter, diameter)
            painter.save()
            painter.translate(center_x, center_y)
            painter.rotate(rotation)
            painter.translate(-center_x, -center_y)
            painter.setPen(QPen(color, thickness))
            painter.setBrush(Qt.NoBrush)
            painter.drawArc(rect, 20 * 16, 120 * 16)
            painter.drawArc(rect, 200 * 16, 90 * 16)
            painter.restore()

        inner = size * 0.42
        painter.setBrush(QColor(0, 229, 255, 22))
        painter.setPen(QPen(QColor(0, 229, 255, 190), 2))
        painter.drawEllipse(QRectF(center_x - inner / 2, center_y - inner / 2, inner, inner))

        painter.setPen(QColor(200, 255, 255))
        title_font = QFont("Consolas", 18, QFont.Bold)
        title_font.setLetterSpacing(QFont.AbsoluteSpacing, 3)
        painter.setFont(title_font)
        painter.drawText(QRectF(0, center_y - 25, width, 34), Qt.AlignCenter, "STUDY")

        painter.setPen(QColor(0, 229, 255, 180))
        status_font = QFont("Consolas", 7, QFont.Bold)
        status_font.setLetterSpacing(QFont.AbsoluteSpacing, 2)
        painter.setFont(status_font)
        painter.drawText(QRectF(0, center_y + 12, width, 22), Qt.AlignCenter, "ASSISTANT ONLINE")


class GUI(QWidget):
    command_signal = pyqtSignal(str)
    finish_signal = pyqtSignal()
    listen_finished_signal = pyqtSignal()
    quit_signal = pyqtSignal()
    speaking_signal = pyqtSignal()
    speech_failed_signal = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.is_listening = True
        self.is_busy = False
        self.is_speaking = False
        self.is_listen_thread_running = False
        self.available_voices = []
        self.last_user_command = ""
        self.last_assistant_response = ""
        self.last_processed_command = ""
        self.last_processed_at = 0

        self.command_signal.connect(self.process_user_command)
        self.finish_signal.connect(self.finish_cycle)
        self.listen_finished_signal.connect(self.finish_listening)
        self.quit_signal.connect(self.quit_app)
        self.speaking_signal.connect(self.start_speaking)
        self.speech_failed_signal.connect(self.handle_speech_failure)

        self.init_ui()

        self.listen_timer = QTimer(self)
        self.listen_timer.timeout.connect(self.start_autonomous_listening)
        self.listen_timer.start(1200)

    def init_ui(self):
        self.setWindowTitle("Study Assistant")
        self.resize(1120, 760)
        self.setMinimumSize(900, 620)
        self.setStyleSheet(
            """
            QWidget {
                background-color: #020607;
                color: #c9fbff;
                font-family: 'Consolas', 'Segoe UI';
            }
            QFrame#card {
                background-color: rgba(0, 229, 255, 0.05);
                border: 1px solid rgba(0, 229, 255, 0.35);
                border-radius: 18px;
            }
            QFrame#statusCard {
                background-color: rgba(0, 229, 255, 0.06);
                border: 1px solid rgba(22, 242, 179, 0.48);
                border-radius: 18px;
            }
            QLabel#title {
                color: #00e5ff;
                font-size: 20pt;
                font-weight: 700;
                letter-spacing: 4px;
            }
            QLabel#sectionTitle {
                color: #8ff8ff;
                font-size: 11pt;
                font-weight: 600;
                letter-spacing: 2px;
            }
            QLabel#statPill {
                background-color: rgba(0, 229, 255, 0.08);
                border: 1px solid rgba(0, 229, 255, 0.35);
                border-radius: 14px;
                color: #c9fbff;
                padding: 7px 12px;
                font-size: 9pt;
                font-weight: 600;
            }
            QLabel#statusBadge {
                background-color: rgba(22, 242, 179, 0.09);
                border: 1px solid rgba(22, 242, 179, 0.55);
                border-radius: 14px;
                color: #16f2b3;
                padding: 7px 12px;
                font-size: 9pt;
                font-weight: 600;
            }
            QTextBrowser {
                background-color: rgba(2, 10, 14, 0.82);
                border: 1px solid rgba(0, 229, 255, 0.30);
                border-radius: 18px;
                padding: 12px;
                font-size: 10pt;
            }
            QLineEdit {
                background-color: rgba(0, 229, 255, 0.05);
                border: 1px solid rgba(0, 229, 255, 0.35);
                border-radius: 22px;
                padding: 12px 16px;
                color: #d8feff;
                font-size: 10pt;
            }
            QLineEdit:focus {
                border: 1px solid #16f2b3;
            }
            QComboBox {
                background-color: rgba(0, 229, 255, 0.05);
                border: 1px solid rgba(0, 229, 255, 0.30);
                border-radius: 12px;
                padding: 8px 10px;
                color: #d8feff;
                min-height: 18px;
            }
            QComboBox::drop-down {
                border: none;
                width: 24px;
            }
            QCheckBox {
                color: #d8feff;
                font-size: 9.5pt;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
                border-radius: 8px;
                border: 1px solid rgba(0, 229, 255, 0.38);
                background: rgba(0, 229, 255, 0.05);
            }
            QCheckBox::indicator:checked {
                background: #16f2b3;
                border: 1px solid #16f2b3;
            }
            QPushButton {
                background-color: rgba(0, 229, 255, 0.07);
                border: 1px solid rgba(0, 229, 255, 0.42);
                border-radius: 16px;
                color: #d8feff;
                padding: 10px 14px;
                font-size: 9.5pt;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: rgba(0, 229, 255, 0.14);
            }
            QPushButton#primaryButton {
                background-color: rgba(0, 229, 255, 0.15);
                border: 1px solid #00e5ff;
                color: #eaffff;
            }
            QPushButton#primaryButton:hover {
                background-color: rgba(22, 242, 179, 0.22);
            }
            """
        )

        root_layout = QVBoxLayout()
        root_layout.setContentsMargins(14, 14, 14, 14)
        root_layout.setSpacing(10)

        top_bar = QHBoxLayout()
        top_bar.setSpacing(10)

        title = QLabel("STUDY ASSISTANT")
        title.setObjectName("title")
        top_bar.addWidget(title)

        self.hero_status = QLabel("SYSTEM ONLINE")
        self.hero_status.setObjectName("statusBadge")
        self.hero_status.setAlignment(Qt.AlignCenter)
        top_bar.addWidget(self.hero_status)

        self.mode_pill = QLabel("MODE: AUTONOMOUS")
        self.mode_pill.setObjectName("statPill")
        top_bar.addWidget(self.mode_pill)

        self.state_pill = QLabel("STATE: READY")
        self.state_pill.setObjectName("statPill")
        top_bar.addWidget(self.state_pill)

        self.voice_pill = QLabel("VOICE: ENABLED")
        self.voice_pill.setObjectName("statPill")
        top_bar.addWidget(self.voice_pill)
        top_bar.addStretch()

        root_layout.addLayout(top_bar)

        content_row = QHBoxLayout()
        content_row.setSpacing(10)

        left_column = QVBoxLayout()
        left_column.setSpacing(10)

        core_card = QFrame()
        core_card.setObjectName("card")
        core_layout = QVBoxLayout(core_card)
        core_layout.setContentsMargins(12, 12, 12, 12)
        core_layout.setSpacing(6)

        self.jarvis_core = JarvisCoreWidget()
        core_layout.addWidget(self.jarvis_core, 1)

        left_column.addWidget(core_card)

        status_card = QFrame()
        status_card.setObjectName("statusCard")
        status_layout = QVBoxLayout(status_card)
        status_layout.setContentsMargins(14, 14, 14, 14)
        status_layout.setSpacing(8)

        status_title = QLabel("SYSTEM")
        status_title.setObjectName("sectionTitle")
        status_layout.addWidget(status_title)

        self.mic_label = QLabel("Listening ready")
        self.mic_label.setAlignment(Qt.AlignCenter)
        self.mic_label.setStyleSheet("font-size: 12pt; font-weight: 700; color: #16f2b3;")
        status_layout.addWidget(self.mic_label)

        self.status_label = QLabel("Ready")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("font-size: 9.5pt; color: #00e5ff;")
        status_layout.addWidget(self.status_label)

        left_column.addWidget(status_card)

        controls_card = QFrame()
        controls_card.setObjectName("card")
        controls_layout = QVBoxLayout(controls_card)
        controls_layout.setContentsMargins(14, 14, 14, 14)
        controls_layout.setSpacing(8)

        controls_title = QLabel("TOOLS")
        controls_title.setObjectName("sectionTitle")
        controls_layout.addWidget(controls_title)

        self.voice_check = QCheckBox("Voice replies")
        self.voice_check.setChecked(True)
        self.voice_check.toggled.connect(self.update_voice_badge)
        controls_layout.addWidget(self.voice_check)

        self.listen_now_button = QPushButton("Stop Talking & Listen")
        self.listen_now_button.clicked.connect(self.stop_talking_and_listen)
        controls_layout.addWidget(self.listen_now_button)

        voice_label = QLabel("VOICE AI")
        voice_label.setStyleSheet("font-size: 10pt; color: #d9e7f5; font-weight: 600;")
        controls_layout.addWidget(voice_label)

        self.voice_select = QComboBox()
        self.voice_select.currentTextChanged.connect(self.change_voice)
        controls_layout.addWidget(self.voice_select)

        export_label = QLabel("EXPORT")
        export_label.setStyleSheet("font-size: 10pt; color: #d9e7f5; font-weight: 600;")
        controls_layout.addWidget(export_label)

        export_row = QHBoxLayout()
        export_row.setSpacing(8)

        self.report_period_select = QComboBox()
        self.report_period_select.addItem("Next 7 days", 7)
        self.report_period_select.addItem("Next 30 days", 30)
        export_row.addWidget(self.report_period_select, 1)

        self.report_format_select = QComboBox()
        self.report_format_select.addItem("PDF", "pdf")
        self.report_format_select.addItem("Word", "doc")
        export_row.addWidget(self.report_format_select, 1)

        controls_layout.addLayout(export_row)

        self.export_button = QPushButton("Save Activity Report")
        self.export_button.clicked.connect(self.export_activity_report)
        controls_layout.addWidget(self.export_button)

        self.save_reply_button = QPushButton("Save Last Reply as PDF")
        self.save_reply_button.clicked.connect(self.export_last_reply_pdf)
        controls_layout.addWidget(self.save_reply_button)

        controls_layout.addStretch()
        left_column.addWidget(controls_card)
        left_column.setStretch(0, 2)
        left_column.setStretch(1, 1)
        left_column.setStretch(2, 2)

        right_column = QFrame()
        right_column.setObjectName("card")
        right_layout = QVBoxLayout(right_column)
        right_layout.setContentsMargins(14, 14, 14, 14)
        right_layout.setSpacing(10)

        chat_header = QHBoxLayout()
        chat_header.setSpacing(12)

        chat_title_group = QVBoxLayout()
        chat_title_group.setSpacing(3)

        chat_title = QLabel("CONVERSATION")
        chat_title.setObjectName("sectionTitle")
        chat_title_group.addWidget(chat_title)

        chat_header.addLayout(chat_title_group, 1)

        self.clear_button = QPushButton("CLEAR")
        self.clear_button.clicked.connect(self.clear_chat)
        chat_header.addWidget(self.clear_button)

        right_layout.addLayout(chat_header)

        self.text_area = QTextBrowser()
        self.text_area.setOpenExternalLinks(True)
        right_layout.addWidget(self.text_area, 1)

        composer_row = QHBoxLayout()
        composer_row.setSpacing(10)

        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Speak your command...")
        self.input_field.returnPressed.connect(self.send_typed_command)
        composer_row.addWidget(self.input_field, 1)

        self.send_button = QPushButton("EXECUTE")
        self.send_button.setObjectName("primaryButton")
        self.send_button.clicked.connect(self.send_typed_command)
        composer_row.addWidget(self.send_button)

        right_layout.addLayout(composer_row)

        content_row.addLayout(left_column, 1)
        content_row.addWidget(right_column, 3)

        root_layout.addLayout(content_row, 1)
        self.setLayout(root_layout)

        self.load_voice_options()
        self.update_voice_badge()
        self.append_system_message("Study Assistant is online.")

    def load_voice_options(self):
        try:
            self.available_voices = list_voices()
        except Exception as exc:
            self.available_voices = []
            self.append_system_message(f"Voice setup issue: {exc}")
            return

        self.voice_select.blockSignals(True)
        self.voice_select.clear()

        if not self.available_voices:
            self.voice_select.addItem("Default Windows Voice")
            self.voice_select.setEnabled(False)
            self.voice_select.blockSignals(False)
            return

        self.voice_select.addItems(self.available_voices)
        saved_voice = str(get_profile_value("voice_name", "")).strip()
        if saved_voice in self.available_voices:
            self.voice_select.setCurrentText(saved_voice)
        else:
            self.voice_select.setCurrentIndex(0)
            set_profile("voice_name", self.voice_select.currentText())

        self.voice_select.blockSignals(False)

    def change_voice(self, voice_name):
        if not voice_name:
            return
        set_profile("voice_name", voice_name)
        self.append_system_message(f"Voice changed to {voice_name}.")

    def send_typed_command(self):
        command = self.input_field.text().strip()
        if not command or self.is_busy:
            return
        self.input_field.clear()
        self.is_busy = True
        self.process_user_command(command)

    def clear_chat(self):
        self.text_area.clear()
        self.append_system_message("Conversation view cleared.")

    def append_chat_bubble(self, sender, message, bubble_type):
        safe_message = (
            str(message)
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace("\n", "<br>")
        )

        if bubble_type == "user":
            align = "right"
            bg = "#062d36"
            border = "#148ea0"
            label_color = "#9ffaff"
        elif bubble_type == "assistant":
            align = "left"
            bg = "#072b26"
            border = "#17856b"
            label_color = "#8ef0bf"
        else:
            align = "center"
            bg = "#07161b"
            border = "#205263"
            label_color = "#ffd166"

        html = f"""
        <div style="text-align:{align}; margin: 10px 0 14px 0;">
            <div style="
                display:inline-block;
                max-width:78%;
                background:{bg};
                border:1px solid {border};
                border-radius:16px;
                padding:10px 12px;
                text-align:left;
            ">
                <div style="font-size:9pt; color:{label_color}; font-weight:700; margin-bottom:6px;">
                    {sender}
                </div>
                <div style="font-size:10pt; line-height:1.45; color:#f5f9ff;">
                    {safe_message}
                </div>
            </div>
        </div>
        """
        self.text_area.append(html)
        scrollbar = self.text_area.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def append_system_message(self, message):
        self.append_chat_bubble("SYSTEM", message, "system")

    def update_status_theme(self, state_text, mic_text, accent_color, hero_text):
        self.state_pill.setText(f"STATE: {state_text.upper()}")
        self.mic_label.setText(mic_text)
        self.status_label.setText(hero_text)
        self.status_label.setStyleSheet(f"font-size: 9.5pt; color: {accent_color};")
        self.hero_status.setText(state_text.upper())
        self.hero_status.setStyleSheet(
            f"""
            background-color: rgba(0, 229, 255, 0.08);
            border: 1px solid {accent_color};
            border-radius: 14px;
            color: {accent_color};
            padding: 7px 12px;
            font-size: 9pt;
            font-weight: 600;
            """
        )

    def update_voice_badge(self):
        self.voice_pill.setText("VOICE: ENABLED" if self.voice_check.isChecked() else "VOICE: MUTED")

    def stop_talking_and_listen(self):
        stop_speaking()
        self.is_speaking = False
        self.is_busy = self.is_listen_thread_running
        self.is_listening = True
        self.update_status_theme("Listening", "Listening for your voice...", "#16f2b3", "Microphone active.")
        QTimer.singleShot(100, self.start_autonomous_listening)

    def export_activity_report(self):
        days = self.report_period_select.currentData()
        file_type = self.report_format_select.currentData()
        extension = "pdf" if file_type == "pdf" else "doc"
        default_name = f"study_assistant_activities_{days}_days.{extension}"
        file_filter = "PDF Files (*.pdf)" if file_type == "pdf" else "Word Files (*.doc)"

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Activity Report",
            str(Path.home() / default_name),
            file_filter,
        )
        if not file_path:
            return

        path = Path(file_path)
        if path.suffix.lower() != f".{extension}":
            path = path.with_suffix(f".{extension}")

        html = build_study_sessions_report_html(days)

        try:
            if file_type == "pdf":
                document = QTextDocument()
                document.setHtml(html)
                printer = QPrinter(QPrinter.HighResolution)
                printer.setOutputFormat(QPrinter.PdfFormat)
                printer.setOutputFileName(str(path))
                document.print_(printer)
            else:
                path.write_text(html, encoding="utf-8")
        except Exception as exc:
            QMessageBox.critical(self, "Export Failed", f"Could not save the activity report:\n{exc}")
            return

        self.append_system_message(f"Activity report saved to {path}")
        QMessageBox.information(self, "Export Complete", f"Activity report saved:\n{path}")

    def save_html_as_pdf(self, html, path):
        document = QTextDocument()
        document.setDefaultFont(QFont("Arial", 14))
        document.setHtml(html)
        printer = QPrinter(QPrinter.HighResolution)
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(str(path))
        document.print_(printer)

    def export_last_reply_pdf(self):
        if not self.last_assistant_response:
            QMessageBox.information(self, "Nothing to Save", "Ask Study Assistant for a plan first, then save the reply.")
            return

        default_name = "study_assistant_saved_reply.pdf"

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Last Reply",
            str(Path.home() / default_name),
            "PDF Files (*.pdf)",
        )
        if not file_path:
            return

        path = Path(file_path)
        if path.suffix.lower() != ".pdf":
            path = path.with_suffix(".pdf")

        html = build_text_export_html("Saved Study Assistant Reply", self.last_assistant_response, self.last_user_command)
        try:
            self.save_html_as_pdf(html, path)
        except Exception as exc:
            QMessageBox.critical(self, "Save Failed", f"Could not save the PDF:\n{exc}")
            return

        self.append_system_message(f"Last reply saved to {path}")
        QMessageBox.information(self, "Saved", f"Last reply saved:\n{path}")

    def start_autonomous_listening(self):
        if self.is_listening and not self.is_busy and not self.is_listen_thread_running:
            self.is_busy = True
            self.is_listen_thread_running = True
            self.update_status_theme("Listening", "Listening for your voice...", "#89f0a7", "Microphone active.")
            threading.Thread(target=self.listen_and_respond, daemon=True).start()

    def listen_and_respond(self):
        try:
            command = listen()
            if command and command.lower() != "exit":
                self.command_signal.emit(command)
            elif command and command.lower() == "exit":
                self.quit_signal.emit()
            else:
                self.finish_signal.emit()
        finally:
            self.listen_finished_signal.emit()

    def process_user_command(self, command):
        command = command.strip()
        now = time.monotonic()
        if command == self.last_processed_command and now - self.last_processed_at < 3:
            self.finish_signal.emit()
            return

        self.last_processed_command = command
        self.last_processed_at = now
        self.update_status_theme("Thinking", "Understanding your request...", "#ffd166", "Processing your message.")

        response = process_command(command)
        add_conversation(command, response)
        self.last_user_command = command
        self.last_assistant_response = response
        self.append_chat_bubble("YOU", command, "user")
        self.append_chat_bubble("STUDY ASSISTANT", response, "assistant")

        if self.voice_check.isChecked() and response != "exit":
            threading.Thread(target=self.speak_response, args=(response,), daemon=True).start()
        else:
            self.finish_signal.emit()

    def speak_response(self, response):
        try:
            speak(
                response,
                on_start=lambda: self.speaking_signal.emit(),
                on_end=lambda: self.finish_signal.emit(),
            )
        except Exception as exc:
            self.speech_failed_signal.emit(str(exc))

    def start_speaking(self):
        self.is_speaking = True
        self.update_status_theme("Speaking", "Speaking out loud...", "#61d9ff", "Delivering voice response.")

    def handle_speech_failure(self, error_message):
        self.append_system_message(f"Voice error: {error_message}")
        self.finish_cycle()

    def finish_listening(self):
        self.is_listen_thread_running = False

    def finish_cycle(self):
        self.is_busy = False
        self.is_speaking = False
        self.update_status_theme("Ready", "Waiting for your voice...", "#7dd3fc", "Standing by for the next command.")

    def quit_app(self):
        self.is_listening = False
        self.append_system_message("Goodbye. Shutting down the assistant.")
        QTimer.singleShot(1000, QApplication.instance().quit)


def run_gui():
    app = QApplication.instance() or QApplication([])
    gui = GUI()
    gui.show()
    app.exec_()
