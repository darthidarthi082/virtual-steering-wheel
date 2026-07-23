# 🎮 Virtual Steering Wheel — MediaPipe + Python

Control any arrow-key based car game using your hands as a steering wheel — no hardware needed, just your webcam.

## How It Works
Hold both fists toward the camera like you're gripping a steering wheel. Tilt your hands to steer.

```
Both hands level  →  Straight (no key pressed)
Tilt LEFT         →  ← LEFT arrow key
Tilt RIGHT        →  → RIGHT arrow key
Remove hands      →  All keys released instantly
```

Under the hood: MediaPipe Hands detects both wrist landmarks each frame, computes the tilt angle of the line joining them, and maps that angle to a held-down arrow key via `pynput` — with a dead-zone to prevent jitter and a grace-frame buffer so keys don't stick when hands briefly leave the frame.

## Requirements
- Python 3.9+
- Webcam

## Install & Run
```powershell
pip install -r requirements.txt
python steering_wheel.py
```
Press **Q** in the camera window to quit.

## Config (top of `steering_wheel.py`)
| Setting | Default | Description |
|---|---|---|
| `CAMERA_INDEX` | `0` | `0` = built-in webcam, `1` = external USB camera |
| `DEAD_ZONE_DEG` | `12` | Degrees of tilt to ignore at center (prevents jitter) |
| `FLIP_CAMERA` | `True` | Mirror the feed (selfie view) |
| `GRACE_FRAMES` | `8` | Frames to wait before releasing keys when hands disappear |

## Works With Any Game That Uses Arrow Keys
- Chrome Dinosaur game
- Hill Climb Racing (browser)
- TORCS
- Any browser/PC racing game using arrow keys

## Tech Stack
Python, OpenCV, MediaPipe (hand landmark detection), pynput (OS-level key events), NumPy
