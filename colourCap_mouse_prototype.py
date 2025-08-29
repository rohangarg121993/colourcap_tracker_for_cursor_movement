import cv2
import numpy as np
import ctypes

# Windows screen
user32 = ctypes.windll.user32
screen_w, screen_h = user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)

# Webcam
cap = cv2.VideoCapture(0)

# Cursor position initialized at screen center
cursor_x, cursor_y = screen_w // 2, screen_h // 2

# Smoothing factor
smooth_factor = 0.5  # 0-1, higher = smoother/slower movement

# Motion acceleration factor
motion_multiplier = 3.0  # higher = faster cursor movement for large finger motions

# Blue color HSV range
lower_blue = np.array([100, 150, 50])
upper_blue = np.array([140, 255, 255])

prev_finger = None

def find_blue_finger(hsv):
    """Return the center of the largest blue object in the frame"""
    mask = cv2.inRange(hsv, lower_blue, upper_blue)
    mask = cv2.medianBlur(mask, 5)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        largest = max(contours, key=cv2.contourArea)
        if cv2.contourArea(largest) > 200:
            M = cv2.moments(largest)
            if M["m00"] != 0:
                cx = int(M["m10"] / M["m00"])
                cy = int(M["m01"] / M["m00"])
                return cx, cy
    return None

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    finger_center = find_blue_finger(hsv)

    if finger_center:
        if prev_finger is not None:
            # Compute relative movement
            dx = finger_center[0] - prev_finger[0]
            dy = finger_center[1] - prev_finger[1]

            # Apply motion multiplier based on finger speed/distance
            move_x = int(dx / frame.shape[1] * screen_w * motion_multiplier)
            move_y = int(dy / frame.shape[0] * screen_h * motion_multiplier)

            # Apply smoothing
            cursor_x += int(move_x * smooth_factor)
            cursor_y += int(move_y * smooth_factor)

            # Clamp to screen boundaries
            cursor_x = max(0, min(screen_w - 1, cursor_x))
            cursor_y = max(0, min(screen_h - 1, cursor_y))

            # Move cursor
            user32.SetCursorPos(cursor_x, cursor_y)

        prev_finger = finger_center

        # Visualization
        cv2.circle(frame, finger_center, 10, (255, 0, 0), -1)
    else:
        prev_finger = None  # reset if finger is lost

    cv2.imshow("Virtual Mouse - Accelerated Relative Movement", frame)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()