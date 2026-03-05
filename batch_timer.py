#source: github.com/zeittresor

import os
import sys
import subprocess
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QSlider, QLineEdit, QLabel, QPushButton, 
    QVBoxLayout, QWidget, QFileDialog, QGroupBox, QFrame
)
from PyQt6.QtCore import QTimer, Qt, QSize
from PyQt6.QtGui import QIcon

class BatchTimerApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Batch Timer")
        self.setGeometry(100, 100, 500, 350)
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Create main layout
        main_layout = QVBoxLayout(central_widget)
        
        # Create group box for batch path
        path_group = QGroupBox("Batch File Path")
        path_layout = QVBoxLayout(path_group)
        
        # Create path input
        self.path_edit = QLineEdit()
        self.path_edit.setPlaceholderText("Enter batch file path")
        self.path_edit.setFixedHeight(30)
        path_layout.addWidget(self.path_edit)
        
        # Create path selection button
        self.path_button = QPushButton("Select File")
        self.path_button.setFixedHeight(30)
        self.path_button.clicked.connect(self.select_file)
        path_layout.addWidget(self.path_button)
        
        # Create time control section
        time_group = QGroupBox("Time Control")
        time_layout = QVBoxLayout(time_group)
        
        # Create slider
        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setRange(1, 60)
        self.slider.setValue(5)
        self.slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.slider.setTickInterval(1)
        
        # Create value label
        self.time_value = QLabel("5 minutes")
        self.time_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Create time control layout
        time_layout.addWidget(QLabel("Time Interval (minutes):"))
        time_layout.addWidget(self.slider)
        time_layout.addWidget(self.time_value)
        
        # Create start button
        self.start_button = QPushButton("Start Timer")
        self.start_button.setFixedHeight(35)
        self.start_button.clicked.connect(self.start_timer)
        
        # Create status section
        status_group = QGroupBox("Status")
        status_layout = QVBoxLayout(status_group)
        
        # Create countdown label
        self.countdown_label = QLabel("Countdown: 00:00")
        self.countdown_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Create status label
        self.status_label = QLabel("Ready")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Add to status layout
        status_layout.addWidget(self.countdown_label)
        status_layout.addWidget(self.status_label)
        
        # Add all sections to main layout
        main_layout.addWidget(path_group)
        main_layout.addWidget(time_group)
        main_layout.addWidget(self.start_button)
        main_layout.addWidget(status_group)
        
        # Initialize timer
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_countdown)
        self.next_run_time = 0  # in seconds
        self.time_in_minutes = 5  # default
        
        # Connect slider signal to update function (CRITICAL FIX)
        self.slider.valueChanged.connect(self.update_time_label)
        
        # Load last path
        self.load_last_path()
        
        # Set icon
        self.setWindowIcon(self.create_icon())

    def create_icon(self):
        """Create or get icon for the application"""
        try:
            icon = QIcon()
            icon.addFile("icon.png", QSize(16, 16))
            return icon
        except:
            with open("icon.png", "wb") as f:
                f.write(b'\x00' * 256)
            return QIcon("icon.png")

    def load_last_path(self):
        """Load last path from file if exists"""
        app_dir = os.path.dirname(os.path.abspath(__file__))
        last_path_file = os.path.join(app_dir, "last_batch_path.txt")
        
        if os.path.exists(last_path_file):
            try:
                with open(last_path_file, "r") as f:
                    self.path_edit.setText(f.read().strip())
            except Exception:
                pass

    def save_last_path(self):
        """Save current path to file"""
        app_dir = os.path.dirname(os.path.abspath(__file__))
        last_path_file = os.path.join(app_dir, "last_batch_path.txt")
        
        try:
            with open(last_path_file, "w") as f:
                f.write(self.path_edit.text().strip())
        except Exception:
            pass

    def select_file(self):
        """Open file dialog to select batch file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, 
            "Select Batch File", 
            "",
            "Batch Files (*.bat *.cmd)"
        )
        
        if file_path:
            self.path_edit.setText(file_path)
            self.save_last_path()

    def start_timer(self):
        """Start the timer with current settings"""
        self.time_in_minutes = self.slider.value()
        self.next_run_time = self.time_in_minutes * 60
        self.status_label.setText("Running...")
        self.timer.start(1000)
        self.update_time_label()  # Update label with new value
        self.countdown_label.setText(f"Countdown: {self.time_in_minutes}:00")

    def update_time_label(self):
        """Update time label with current slider value"""
        minutes = self.slider.value()
        self.time_value.setText(f"{minutes} minutes")

    def update_countdown(self):
        """Update countdown display and check for completion"""
        self.next_run_time -= 1
        
        minutes = self.next_run_time // 60
        seconds = self.next_run_time % 60
        
        # Format time with leading zeros
        self.countdown_label.setText(f"Countdown: {minutes}:{seconds:02d}")
        
        if self.next_run_time <= 0:
            try:
                # Execute batch file
                subprocess.run(self.path_edit.text(), shell=True, check=True)
                self.status_label.setText(f"Batch executed. Next run in {self.time_in_minutes} minutes")
                self.next_run_time = self.time_in_minutes * 60
            except subprocess.CalledProcessError as e:
                self.status_label.setText(f"Error: {e}")
                self.next_run_time = 0
            except Exception as e:
                self.status_label.setText(f"Error: {str(e)}")
                self.next_run_time = 0

    def closeEvent(self, event):
        """Save last path when closing application"""
        self.save_last_path()
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Create window
    window = BatchTimerApp()
    
    # Check if icon exists, create if needed
    if not os.path.exists("icon.png"):
        with open("icon.png", "wb") as f:
            f.write(b'\x00' * 256)
    
    window.show()
    sys.exit(app.exec())
