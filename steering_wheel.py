"""
Virtual Steering Wheel
----------------------
Use both hands like a steering wheel in front of a webcam to drive any
arrow-key based browser/PC game (Chrome Dino, Hill Climb Racing, TORCS...).

How it works:
  - MediaPipe Hands tracks both hands in real time.
  - The angle of the line joining the two wrist landmarks is treated as
    "wheel tilt".
  - Tilt left / right beyond a dead-zone -> LEFT / RIGHT arrow key held down
    via pynput.
  - Hands removed from frame -> all keys released.

Author: Darthi A
"""

import platform
import time

import cv2
import mediapipe as mp
from pynput.keyboard import Controller, Key

# --------------------------- Config -----------------------------------
CAMERA_INDEX = 0            # 0 = built-in webcam, try 1/2 for external
DEAD_ZONE_DEG = 12          # degrees of tilt to ignore near center
GRACE_FRAMES = 8            # frames to wait before releasing keys
FLIP_CAMERA = True          # mirror the feed (selfie view)
MIN_DETECTION_CONFIDENCE = 0.7
MIN_TRACKING_CONFIDENCE = 0.6

# --------------------------- Setup --------------------------------------
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
keyboard = Controller()

backend = cv2.CAP_AVFOUNDATION if platform.system() == "Darwin" else cv2.CAP_ANY
cap = cv2.VideoCapture(CAMERA_INDEX, backend)

if not cap.isOpened():
    print("[ERROR] Cannot open camera. Try changing CAMERA_INDEX.")
    raise SystemExit(1)

hands = mp_hands.Hands(
    max_num_hands=2,
    min_detection_confidence=MIN_DETECTION_CONFIDENCE,
    min_tracking_confidence=MIN_TRACKING_CONFIDENCE,
)

current_key = None
missing_frames = 0


def release_key():
    global current_key
    if current_key is not None:
        keyboard.release(current_key)
        current_key = None


def press_key(key):
    global current_key
    if current_key != key:
        release_key()
        keyboard.press(key)
        current_key = key


print("Virtual Steering Wheel running. Press Q in the camera window to quit.")

while True:
    ok, frame = cap.read()
    if not ok:
        break

    if FLIP_CAMERA:
        frame = cv2.flip(frame, 1)

    h, w, _ = frame.shape
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    tilt_deg = None

    if result.multi_hand_landmarks and len(result.multi_hand_landmarks) == 2:
        missing_frames = 0
        wrists = []
        for hand_landmarks in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            wrist = hand_landmarks.landmark[mp_hands.HandLandmark.WRIST]
            wrists.append((wrist.x * w, wrist.y * h))

        # Sort so wrists[0] is the left-most hand on screen
        wrists.sort(key=lambda p: p[0])
        (x1, y1), (x2, y2) = wrists
        dx, dy = (x2 - x1), (y2 - y1)

        import math
        tilt_deg = math.degrees(math.atan2(dy, dx))

        cv2.line(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 3)

        if tilt_deg > DEAD_ZONE_DEG:
            press_key(Key.right if not FLIP_CAMERA else Key.left)
            label = "STEER RIGHT" if not FLIP_CAMERA else "STEER LEFT"
        elif tilt_deg < -DEAD_ZONE_DEG:
            press_key(Key.left if not FLIP_CAMERA else Key.right)
            label = "STEER LEFT" if not FLIP_CAMERA else "STEER RIGHT"
        else:
            release_key()
            label = "STRAIGHT"

        cv2.putText(frame, f"{label} ({tilt_deg:.1f} deg)", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    else:
        missing_frames += 1
        if missing_frames >= GRACE_FRAMES:
            release_key()
        cv2.putText(frame, "Show both hands to steer", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

    cv2.imshow("Virtual Steering Wheel", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

release_key()
cap.release()
cv2.destroyAllWindows()
