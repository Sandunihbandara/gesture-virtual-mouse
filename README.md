# Gesture Virtual Mouse

A gesture-based virtual mouse built with Python, OpenCV, MediaPipe, and PyAutoGUI.

## Features
- Real-time hand tracking using webcam
- Cursor movement using index finger
- Left click using thumb + index finger
- Right click using thumb + middle finger
- Drag functionality using pinch hold

## Technologies Used
- Python
- OpenCV
- MediaPipe
- PyAutoGUI

## How It Works
The system detects hand landmarks from the webcam feed and maps finger positions to mouse actions.

## Run the Project

1. Create and activate a virtual environment
2. Install dependencies
3. Run the Python file

```bash
pip install opencv-python mediapipe pyautogui
python main.py
