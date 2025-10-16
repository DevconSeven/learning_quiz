#importiere die für die Benutzeroberfläche nötigen module
from PyQt6.QtGui import QPixmap, QPainter
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton,
    QVBoxLayout, QRadioButton, QButtonGroup,
    QMessageBox, QMainWindow
)
#impotriere die Ausgelagerte data.py mit dem Inhalt der Quizfragen
from data import topics

#klasse für das Hauptfenster mit Hintergrundbild
class QuizApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Lern-Quiz")
        self.resize(1000, 800)
        self.background = QPixmap("background.png")
        self.topics = topics
        self.current_topic = None
        self.current_question = 0
        self.score = 0

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)
        self.layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.show_start_screen()

    def paintEvent(self, event):
        painter = QPainter(self)
        if not self.background.isNull():
            scaled = self.background.scaled(self.size(), Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)
            painter.drawPixmap(0, 0, scaled)
        super().paintEvent(event)

    def clear_layout(self):
        while self.layout.count():
            item = self.layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

    #Funktion für den Startscreen mit Willkommensnachricht
    def show_start_screen(self):
        self.clear_layout()

        title1 = QLabel("Willkommen zum IT-Lernquiz für Umschüler!")
        title1.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title1.setStyleSheet("font-family: 'Work Sans', sans-serif; font-size: 32px; font-weight: bold; color: black; margin-bottom: 4px;")

        title2 = QLabel("Wähle ein Thema:")
        title2.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title2.setStyleSheet("font-family: 'Work Sans', sans-serif; font-size: 30px; font-weight: light; color: gray; margin-top: 0;")

        self.layout.addWidget(title1)
        self.layout.addWidget(title2)

        for topic in self.topics.keys():
            btn = QPushButton(topic)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #DDD;
                    color: black;
                    font-family: 'Work Sans';
                    font-size: 20px;
                    padding: 15px 0px;
                    margin: 8px 0;
                    border-radius: 12px;
                    border: 1px solid #AAA;
                    font-weight: normal;
                }
                QPushButton:hover {
                    background-color: #006600;
                    color: white;
                }
            """)
            btn.setMinimumHeight(48)
            btn.clicked.connect(lambda checked, t=topic: self.start_quiz(t))
            self.layout.addWidget(btn)

    def start_quiz(self, topic):
        self.current_topic = topic
        self.current_question = 0
        self.score = 0
        self.show_question()

    def show_question(self):
        self.clear_layout()
        questions = self.topics[self.current_topic]
        if self.current_question >= len(questions):
            self.show_result()
            return

        q = questions[self.current_question]
        question_label = QLabel(q["question"])
        question_label.setWordWrap(True)
        question_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        question_label.setStyleSheet("font-size: 24px; font-weight: bold; color: black; margin-bottom:18px;")
        self.layout.addWidget(question_label)

        self.button_group = QButtonGroup(self)
        for opt in q["options"]:
            rb = QRadioButton(opt)
            rb.setStyleSheet("""
                QRadioButton {
                    font-size: 18px;
                    color: black;
                    padding: 12px;
                    margin: 6px 0;
                    background-color: transparent;
                }
                QRadioButton::indicator {
                    width: 16px;
                    height: 16px;
                    border: 2px solid black;
                    border-radius: 8px;
                    background-color: white;
                    margin-right: 6px;
                }
                QRadioButton::indicator:checked {
                    background-color: #006600;
                    border: 2px solid black;
                    border-radius: 8px;
                }
            """)
            self.layout.addWidget(rb)
            self.button_group.addButton(rb)

        next_btn = QPushButton("Weiter")
        next_btn.setStyleSheet("""
            QPushButton {
                background-color: #cc6600;
                color: white;
                font-size: 20px;
                padding: 12px 0;
                border-radius: 10px;
                font-weight: bold;
                margin-top:18px;
            }
            QPushButton:hover {
                background-color: #006600;
                color: white;
            }
        """)
        next_btn.setMinimumHeight(44)
        next_btn.clicked.connect(self.check_answer)
        self.layout.addWidget(next_btn)

    #Funktion zum Prüfen der ausgewählten Antwort
    def check_answer(self):
        selected = None
        for btn in self.button_group.buttons():
            if btn.isChecked():
                selected = btn.text()

        if not selected:
            QMessageBox.warning(self, "Achtung", "Bitte eine Antwort auswählen!")
            return

        correct = self.topics[self.current_topic][self.current_question]["answer"]
        if selected == correct:
            self.score += 1

        self.current_question += 1
        self.show_question()

    #Funktion zum Anzeigen des Erbenis
    def show_result(self):
        self.clear_layout()
        total = len(self.topics[self.current_topic])
        percent = (self.score / total) * 100

        result_label = QLabel(f"Ergebnis: {self.score}/{total} Fragen richtig")
        result_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        result_label.setStyleSheet("font-size: 22px; font-weight: bold; color: black; margin-bottom: 20px;")
        self.layout.addWidget(result_label)

        if percent >= 80:
            self.show_certificate()
        else:
            fail_label = QLabel("Leider nicht bestanden. Versuch es erneut!")
            fail_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            fail_label.setStyleSheet("font-size: 16px; color: #b71c1c; font-weight:bold;")
            self.layout.addWidget(fail_label)

        back_btn = QPushButton("Zurück zum Start")
        back_btn.setStyleSheet("""
            QPushButton {
                background-color: #cc6600;
                color: white;
                font-size: 18px;
                padding: 10px 0;
                border-radius: 10px;
                font-weight: bold;
                margin-top:14px;
            }
            QPushButton:hover {
                background-color: #006600;
                color: white;
            }
        """)
        back_btn.setMinimumHeight(44)
        back_btn.clicked.connect(self.show_start_screen)
        self.layout.addWidget(back_btn)

    #Funktion die das Zertifikat aufruft
    def show_certificate(self):
        self.cert_window = QWidget()
        self.cert_window.setWindowTitle("Zertifikat")
        self.cert_window.setFixedSize(650, 850)

        geo = self.geometry()
        x = geo.x() + (geo.width() - self.cert_window.width()) // 2
        y = geo.y() + (geo.height() - self.cert_window.height()) // 2
        self.cert_window.move(x, y)

        self.cert_window.setStyleSheet("""
            QWidget {
                background-image: url(certificate_background.png);
                background-repeat: no-repeat;
                background-position: center;
            }
        """)

        main_layout = QVBoxLayout(self.cert_window)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(0)

        # Widget für die Texte, oben im Fenster
        text_widget = QWidget()
        text_layout = QVBoxLayout(text_widget)
        text_layout.setContentsMargins(0, 0, 0, 0)
        text_layout.setSpacing(20)

        lbl_title = QLabel("ZERTIFIKAT")
        lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_title.setStyleSheet("font-family: 'Work Sans', sans-serif; font-size: 55px; font-weight: bold; color: black; background: transparent; margin-top: 40px; margin-bottom: 80px; padding: 0;")
        text_layout.addWidget(lbl_title)

        lbl_congrats = QLabel("Herzlichen Glückwunsch!")
        lbl_congrats.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_congrats.setStyleSheet("font-family: 'Work Sans', sans-serif; font-size: 25px; color: black; background: transparent; margin-bottom: 60px; padding: 0;")
        text_layout.addWidget(lbl_congrats)

        percent = round((self.score / len(self.topics[self.current_topic])) * 100)
        lbl_result = QLabel(f"Du hast das Quiz mit {percent}% bestanden!")
        lbl_result.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_result.setStyleSheet("font-family: 'Work Sans', sans-serif; font-size: 16px; color: black; background: transparent; margin: 0; padding: 0;")
        text_layout.addWidget(lbl_result)

        # Oben: das Textwidget ohne Stretch
        main_layout.addWidget(text_widget)

        # Unten: Spacer um den unteren Bereich frei zu lassen
        main_layout.addStretch(1)

        self.cert_window.show()
        self.cert_window.raise_()
        self.cert_window.activateWindow()