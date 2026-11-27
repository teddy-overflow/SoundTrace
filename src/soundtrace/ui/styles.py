"""Стили графического интерфейса SoundTrace."""


APP_STYLES = """
QMainWindow {
    background-color: #0F172A;
}

QWidget {
    color: #E5E7EB;
    font-family: "Segoe UI";
    font-size: 14px;
}

QLabel#logo {
    color: #60A5FA;
    font-size: 40px;
    font-weight: bold;
}

QLabel#subtitle {
    color: #94A3B8;
    font-size: 13px;
}

QFrame#panel {
    background-color: #1E293B;
    border: 1px solid #334155;
    border-radius: 16px;
}

QLabel#sectionTitle {
    color: #93C5FD;
    font-size: 12px;
    font-weight: bold;
}

QLabel#fileName {
    color: #F1F5F9;
    font-size: 15px;
}

QLabel#trackTitle {
    color: #FFFFFF;
    font-size: 27px;
    font-weight: bold;
}

QLabel#artistName {
    color: #94A3B8;
    font-size: 17px;
}

QLabel#statusSuccess {
    color: #4ADE80;
    font-size: 13px;
    font-weight: bold;
}

QLabel#statusWaiting {
    color: #94A3B8;
    font-size: 13px;
    font-weight: bold;
}

QLabel#statusError {
    color: #F87171;
    font-size: 13px;
    font-weight: bold;
}

QLabel#score {
    color: #4ADE80;
    font-size: 27px;
    font-weight: bold;
}

QLabel#message {
    color: #94A3B8;
    font-size: 13px;
}

QLabel#footer {
    color: #64748B;
    font-size: 12px;
}

QPushButton {
    color: white;
    border: none;
    border-radius: 10px;
    padding: 14px;
    font-size: 14px;
    font-weight: bold;
}

QPushButton:disabled {
    background-color: #273449;
    color: #64748B;
}

QProgressBar {
    background-color: #334155;
    border: none;
    border-radius: 5px;
    height: 10px;
}

QProgressBar::chunk {
    background-color: #4ADE80;
    border-radius: 5px;
}
"""