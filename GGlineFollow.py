import cv2
import numpy as np
import RPi.GPIO as GPIO
from time import sleep

# Set up GPIO pins for motor control
GPIO.setmode(GPIO.BCM)
# Replace with your actual GPIO pins
motor_left_forward = 17
motor_left_backward = 18
motor_right_forward = 22
motor_right_backward = 23

GPIO.setup(motor_left_forward, GPIO.OUT)
GPIO.setup(motor_left_backward, GPIO.OUT)
GPIO.setup(motor_right_forward, GPIO.OUT)
GPIO.setup(motor_right_backward, GPIO.OUT)

# Initialize PWM for speed control
pwm_left = GPIO.PWM(motor_left_forward, 50)
pwm_right = GPIO.PWM(motor_right_forward, 50)
pwm_left.start(0)
pwm_right.start(0)

# Camera initialization
cap = cv2.VideoCapture(0)

def follow_line():
    ret, frame = cap.read()

    # Convert to grayscale
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Apply Gaussian blur to reduce noise
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    # Thresholding to isolate the black line
    _, thresh = cv2.threshold(blurred, 60, 255, cv2.THRESH_BINARY_INV)

    # Find contours
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if contours:
        # Find the largest contour (the line)
        largest_contour = max(contours, key=cv2.contourArea)

        # Calculate the centroid of the line
        M = cv2.moments(largest_contour)
        if M['m00'] > 0:
            cx = int(M['m10'] / M['m00'])
            cy = int(M['m01'] / M['m00'])

            # Calculate error from center
            error = cx - frame.shape[1] / 2

            # Adjust motor speeds based on error
            if error > 0:
                # Turn right
                pwm_left.ChangeDutyCycle(80)
                pwm_right.ChangeDutyCycle(20)
            elif error < 0:
                # Turn left
                pwm_left.ChangeDutyCycle(20)
                pwm_right.ChangeDutyCycle(80)
            else:
                # Go straight
                pwm_left.ChangeDutyCycle(50)
                pwm_right.ChangeDutyCycle(50)
    else:
        # Stop if no line is detected
        pwm_left.ChangeDutyCycle(0)
        pwm_right.ChangeDutyCycle(0)

try:
    while True:
        follow_line()

except KeyboardInterrupt:
    # Cleanup GPIO on exit
    GPIO.cleanup()
    cap.release()
    cv2.destroyAllWindows()