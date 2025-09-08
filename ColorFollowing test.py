# Library Imports
from picamera2 import Picamera2, Preview
import numpy as np
import cv2  # Using OpenCV for color detection
from time import sleep
import libcamera
import RPi.GPIO as GPIO


# GPIO pin setup
IN1 = 17  # Left Motor Direction
IN2 = 27  # Left Motor Direction
IN3 = 23  # Right Motor Direction
IN4 = 24  # Right Motor Direction


# Setup GPIO mode
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

# Set all pins as output
GPIO.setup(IN1, GPIO.OUT)
GPIO.setup(IN2, GPIO.OUT)
GPIO.setup(IN3, GPIO.OUT)
GPIO.setup(IN4, GPIO.OUT)


def move_forward():
    GPIO.output(IN1, GPIO.LOW)
    GPIO.output(IN2, GPIO.HIGH)
    GPIO.output(IN3, GPIO.LOW)
    GPIO.output(IN4, GPIO.HIGH)


def turn_left():
    GPIO.output(IN1, GPIO.HIGH)
    GPIO.output(IN2, GPIO.LOW)
    GPIO.output(IN3, GPIO.LOW)
    GPIO.output(IN4, GPIO.HIGH) 


def turn_right():
    GPIO.output(IN1, GPIO.LOW)
    GPIO.output(IN2, GPIO.HIGH)
    GPIO.output(IN3, GPIO.HIGH)
    GPIO.output(IN4, GPIO.LOW) 


def move_backward():
    GPIO.output(IN1, GPIO.HIGH)
    GPIO.output(IN2, GPIO.LOW)
    GPIO.output(IN3, GPIO.HIGH)
    GPIO.output(IN4, GPIO.LOW)


def stop():
    GPIO.output(IN1, GPIO.LOW)
    GPIO.output(IN2, GPIO.LOW)
    GPIO.output(IN3, GPIO.LOW)
    GPIO.output(IN4, GPIO.LOW)


# Setting up picamera
picam = Picamera2()
picam.start_preview(Preview.QTGL)
previewConfig = picam.create_preview_configuration()
previewConfig["transform"] = libcamera.Transform(hflip=1, vflip=1)
picam.configure(previewConfig)
picam.start()

# Define color ranges in HSV
# Red color ranges
lower_red1 = np.array([0, 120, 70])
upper_red1 = np.array([10, 255, 255])
lower_red2 = np.array([170, 120, 70])
upper_red2 = np.array([180, 255, 255])

# Green color range
lower_green = np.array([40, 100, 100])
upper_green = np.array([70, 255, 255])

# Blue color range
lower_blue = np.array([100, 150, 0])  # Adjust these values if needed
upper_blue = np.array([140, 255, 255])

while True:
    # Capture image
    picam.capture_file("image.jpg")
    image = cv2.imread("image.jpg")

    # Convert to HSV color space for better color detection
    hsv_image = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    # Create masks for the colors
    mask_red1 = cv2.inRange(hsv_image, lower_red1, upper_red1)
    mask_red2 = cv2.inRange(hsv_image, lower_red2, upper_red2)
    mask_green = cv2.inRange(hsv_image, lower_green, upper_green)
    mask_blue = cv2.inRange(hsv_image, lower_blue, upper_blue)

    # Combine all masks
    mask = cv2.bitwise_or(mask_red1, mask_red2)
    mask = cv2.bitwise_or(mask, mask_green)
    mask = cv2.bitwise_or(mask, mask_blue)

    # Find contours of the colored areas
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if contours:
        # Find the largest contour (assumed to be the colored panel)
        largest_contour = max(contours, key=cv2.contourArea)
        M = cv2.moments(largest_contour)
        if M["m00"] != 0:
            # Calculate the center of the contour
            cx = int(M["m10"] / M["m00"])
            cy = int(M["m01"] / M["m00"])

            # Indicate the movement based on the color's horizontal position
            if cx < image.shape[1] // 3:
                # If the color is on the left side, print turning left
                print("Turn left")
                turn_left()
            elif cx > 2 * image.shape[1] // 3:
                # If the color is on the right side, print turning right
                print("Turn right")
                turn_right()
            else:
                # Move forward if the color is relatively centered
                print("Move forward")
                move_forward()
        else:
            print("Stop: No contour found")
    else:
        print("Stop: No color detected")

    sleep(0.1)
    

picam.close()
left_motor.stop()
right_motor.stop()
