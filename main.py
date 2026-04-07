import cv2
import mediapipe as mp
import pyautogui
import math
import time

cap = cv2.VideoCapture(0)

screen_w, screen_h = pyautogui.size()
pyautogui.FAILSAFE = False

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

prev_x = 0
prev_y = 0
smoothening = 6

last_left_click_time = 0
last_right_click_time = 0
last_scroll_time = 0

click_delay = 0.8
scroll_delay = 0.25

prev_scroll_y = None
dragging = False
pinch_start_time = None
drag_hold_time = 0.5

while True:
    success, frame = cap.read()

    if not success:
        print("Failed to read from webcam")
        break

    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    results = hands.process(rgb_frame)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            thumb_tip = hand_landmarks.landmark[4]
            index_tip = hand_landmarks.landmark[8]
            middle_tip = hand_landmarks.landmark[12]
            index_pip = hand_landmarks.landmark[6]
            middle_pip = hand_landmarks.landmark[10]

            thumb_x = int(thumb_tip.x * w)
            thumb_y = int(thumb_tip.y * h)

            index_x = int(index_tip.x * w)
            index_y = int(index_tip.y * h)

            middle_x = int(middle_tip.x * w)
            middle_y = int(middle_tip.y * h)

            target_x = int(index_tip.x * screen_w)
            target_y = int(index_tip.y * screen_h)

            curr_x = prev_x + (target_x - prev_x) / smoothening
            curr_y = prev_y + (target_y - prev_y) / smoothening

            pyautogui.moveTo(curr_x, curr_y)
            prev_x, prev_y = curr_x, curr_y

            left_distance = math.hypot(thumb_x - index_x, thumb_y - index_y)
            right_distance = math.hypot(thumb_x - middle_x, thumb_y - middle_y)

            index_up = index_tip.y < index_pip.y
            middle_up = middle_tip.y < middle_pip.y

            gesture_text = "MOVE"
            current_time = time.time()

            if left_distance < 25:
                if pinch_start_time is None:
                    pinch_start_time = current_time
                elif not dragging and (current_time - pinch_start_time) > drag_hold_time:
                    pyautogui.mouseDown()
                    dragging = True
                    gesture_text = "DRAG START"
            else:
                pinch_start_time = None
                if dragging:
                    pyautogui.mouseUp()
                    dragging = False
                    gesture_text = "DRAG END"

            if not dragging:
                if left_distance < 35 and (current_time - last_left_click_time) > click_delay:
                    pyautogui.click()
                    last_left_click_time = current_time
                    gesture_text = "LEFT CLICK"

                elif right_distance < 35 and (current_time - last_right_click_time) > click_delay:
                    pyautogui.click(button="right")
                    last_right_click_time = current_time
                    gesture_text = "RIGHT CLICK"

                elif index_up and middle_up:
                    avg_y = (index_y + middle_y) // 2

                    if prev_scroll_y is not None and (current_time - last_scroll_time) > scroll_delay:
                        if avg_y < prev_scroll_y - 15:
                            pyautogui.scroll(50)
                            gesture_text = "SCROLL UP"
                            last_scroll_time = current_time
                        elif avg_y > prev_scroll_y + 15:
                            pyautogui.scroll(-50)
                            gesture_text = "SCROLL DOWN"
                            last_scroll_time = current_time

                    prev_scroll_y = avg_y
                else:
                    prev_scroll_y = None

            if dragging:
                gesture_text = "DRAGGING"

            cv2.circle(frame, (thumb_x, thumb_y), 10, (255, 0, 0), -1)
            cv2.circle(frame, (index_x, index_y), 10, (0, 255, 0), -1)
            cv2.circle(frame, (middle_x, middle_y), 10, (0, 0, 255), -1)

            cv2.putText(frame, gesture_text, (10, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            cv2.putText(frame, f"LDist: {int(left_distance)}", (10, 80),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

            cv2.putText(frame, f"RDist: {int(right_distance)}", (10, 110),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    else:
        if dragging:
            pyautogui.mouseUp()
            dragging = False
        prev_scroll_y = None
        pinch_start_time = None

    cv2.imshow("Virtual Mouse", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

if dragging:
    pyautogui.mouseUp()

cap.release()
cv2.destroyAllWindows()