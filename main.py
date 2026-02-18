# Library for treating images, video and camera
import cv2

# Python's Mathematical Library
import numpy as np

# Library to sending Serial Signal
import serial

# Initialize the variable connecting to the Arduino Hub
ser = serial.Serial('/dev/cu.usbmodemB43A45B4E0302', 9600)

# Library for counting the time of sending signal to Arduino System
import time
time.sleep(2) # Waiting Arduino for reset

# Opening laptop's default camera
cap = cv2.VideoCapture(0)

# Sending Serial signals function
def send_to_arduino(mode):
    ser.write((str(mode) + '\n').encode('utf-8')) # Convert string datatype into the byte one

# Status variable that just send signal if there is a transformation
last_sent = -1

# The loop for reading camera
while True:
    # Checking if reading camera is successful or not
    ret, frame = cap.read()

    # Logging out if the camera has any problems
    if not ret:
        break

    # Horizontal Flip the image
    frame = cv2.flip(frame, 1)

    # Region of Interest based on the size of camera
    h, w, _ = frame.shape
    roi = frame[int(0.05*h):int(0.5*h), int(0.6*w):int(0.95*w)]

    # Convert to HSV - Color dimension for differentiate information about color from brightness details
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)

    # Skin color range
    lower_skin = np.array([0, 30, 60])
    upper_skin = np.array([20, 150, 255])

    # Filter the color and create a binary mask to differentiate human skin from the image template
    mask = cv2.inRange(hsv, lower_skin, upper_skin)

    # Morphological Image Processing Filter to clean mask
    kernel = np.ones((7, 7), np.uint8)
    # Remove small objects to distinguish two seperating things
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    # Smooth
    blur = cv2.GaussianBlur(mask, (7, 7), 0)

    # Find contours
    countours, _ = cv2.findContours(
        blur, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )

    # Counting the number of fingers
    finger_count = 0
    
    # Checking if there are fingers or not
    if countours:
        # Choosing the maximum contour
        cnt = max(countours, key = cv2.contourArea)
        # Calculate the object's area and check if it is big enough to be a hand or not
        area = cv2.contourArea(cnt)

        # Default Value
        solidity = 0

        # Size of Contour:
        # Condition for big enough contour
        if area > 8000:
            # Calculating the convex hull (the rubber covering the hand)
            hull = cv2.convexHull(cnt)
            # Calculating the hull's area
            hull_area = cv2.contourArea(hull)
            # Calculating the solidity
            # Condition for hull_area to calculate solidity
            if hull_area != 0:
                solidity = area/hull_area
            else:
                solidity = 0
        # Range of solidity for hand
        # Condition to check if that object is hand or not based on the solidity
        if 0.4 < solidity < 0.9:
            # Taking hull as index
            hull_idx = cv2.convexHull(cnt, returnPoints=False)
            # Finding convexity defect (misconducts of contour comparing to convex hull)
            defects = cv2.convexityDefects(cnt, hull_idx)
            # Condition to check if there are convexity defects or not
            if defects is not None:
                # Counting one more finger if the answer is no
                finger_count = 0
                # The loop for every defect
                for i in range(defects.shape[0]):
                    # Solving each defect detail including start, ending, furthest and the depth
                    s, e, f, d = defects[i, 0]
                    # Coordinate of three points to create the triangle of gaps between fingers
                    start = tuple(cnt[s][0])
                    end = tuple(cnt[e][0])
                    far = tuple(cnt[f][0])

                    # Cosine rule to calculate the lenght of three triangle's side
                    a = np.linalg.norm(np.array(end) - np.array(start))
                    b = np.linalg.norm(np.array(far) - np.array(start))
                    c = np.linalg.norm(np.array(end) - np.array(far))

                    # Avoid divide by 0
                    if b*c == 0:
                        continue
                    # Angle of the triangle
                    angle = np.arccos((b**2 + c**2 - a**2)/(2*b*c))
                    # Condition to ensure if it is the finger or not
                    if angle < np.pi/2 and d > 10000:
                        finger_count += 1
            # Adding one more finger
            finger_count += 1
        # Drawing hand's contour
        cv2.drawContours(roi,[cnt], -1, (0, 255, 0), 2)
    
    # Limit max of counting finger
    finger_count = min(finger_count, 5)

    # Serial Communication
    mode = str(finger_count)
    
    # Condition to change the status on Arduino
    if mode != str(last_sent):
        print(f"SEND TO ARDUINO: MODE {mode}")
        send_to_arduino(mode)
        last_sent = mode

    # Writing the number of fingers on the counting browser
    cv2.putText(frame, f"Fingers: {finger_count}", (30, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)
    # Logic controlling flow
    if finger_count == 0:
        print("SIGNAL: STOP") # Default Mode
    elif finger_count == 1:
        print("SIGNAL: MODE 1") # Approaching Mode
    elif finger_count == 2:
        print("SIGNAL: MODE 2") # Preparing Mode
    elif finger_count == 3:
        print("SIGNAL: MODE 3") # Picking Mode
    elif finger_count == 4:
        print("SIGNAL: MODE 4") # Lifting Mode
    elif finger_count == 5:
        print("SIGNAL: MODE 5") # Placing Mode

    # Showing the video
    cv2.rectangle(frame, (int(0.6*w), int(0.05*h)), (int(0.95*w), int(0.5*h)),  (255, 0, 0), 2)
    # Showing the image
    cv2.imshow("Finger Counter", frame)
    # Stop program in one milisecond to pause from the loop by ESC button
    if cv2.waitKey(1) & 0xFF == 27:
        break
# Release all camera or video file that cap is capturing
cap.release()
# Closing all browser showing imaging create by cv2 on the screen
cv2.destroyAllWindows()