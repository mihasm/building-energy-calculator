#!/usr/bin/env python3
"""
PyQt5 GUI application for the Building Energy Calculator.
"""

import sys
import os
import signal
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtCore import QUrl, QThread, pyqtSignal
from server import app
import threading
import time


class FlaskThread(QThread):
    """Thread to run the Flask server."""
    started = pyqtSignal(str)  # Signal emitted when server starts with URL

    def __init__(self, port=8000):
        super().__init__()
        self.port = port
        self.server = None

    def run(self):
        """Run the Flask server in a separate thread."""
        try:
            # Configure Flask for local access
            self.server = threading.Thread(
                target=lambda: app.run(
                    host='127.0.0.1',
                    port=self.port,
                    debug=False,
                    use_reloader=False,
                    threaded=True
                )
            )
            self.server.daemon = True
            self.server.start()

            # Wait a moment for server to start
            time.sleep(1)

            # Emit signal with the URL
            url = f"http://127.0.0.1:{self.port}"
            self.started.emit(url)

        except Exception as e:
            print(f"Error starting Flask server: {e}")


class MainWindow(QMainWindow):
    """Main application window with embedded web view."""

    def __init__(self):
        super().__init__()
        self.flask_thread = None
        self.init_ui()

    def init_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("Building Energy Calculator")
        self.setGeometry(100, 100, 1200, 800)

        # Create central widget and layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        # Create web view
        self.web_view = QWebEngineView()
        layout.addWidget(self.web_view)

        # Start Flask server in background thread
        self.start_flask_server()

    def start_flask_server(self):
        """Start the Flask server in a background thread."""
        self.flask_thread = FlaskThread(port=8001)  # Use port 8001 to avoid conflicts
        self.flask_thread.started.connect(self.load_web_page)
        self.flask_thread.start()

    def load_web_page(self, url):
        """Load the web page in the embedded browser."""
        self.web_view.load(QUrl(url))

    def closeEvent(self, event):
        """Handle application close event."""
        if self.flask_thread and self.flask_thread.isRunning():
            self.flask_thread.terminate()
            self.flask_thread.wait()
        event.accept()


def main():
    """Main application entry point."""
    # Handle Ctrl+C gracefully
    signal.signal(signal.SIGINT, signal.SIG_DFL)

    app = QApplication(sys.argv)
    app.setApplicationName("Building Energy Calculator")
    app.setApplicationVersion("1.0")

    window = MainWindow()
    window.show()

    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())