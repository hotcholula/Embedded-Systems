
import cv2    #PIL IMAGES NO WORK

import numpy as np

import serial   #Ensures Micro:bit connection

import time

from picamera2 import Picamera2

import libcamera




# These are general setup commands for the serial class on the micro:bit, I am unsure if they work 'especially port'

port = "/dev/ttyACM0"

BAUD = 115200

s = serial.Serial(port, BAUD, timeout=4)

s.parity = serial.PARITY_NONE

s.databits = serial.EIGHTBITS

s.stopbits = serial.STOPBITS_ONE




# Servo control functions, these are simply defined here and use the UTF8 command to communicate between the pi and the bit

def Servo1(angle):   # Moves the horizontal servo to the specified angle.

    command = "S1:" + str(angle) + "\n\r"

    s.write(command.encode("UTF8"))




def Servo2(angle):  # Moves the vertical servo to the specified angle

    command = "S2:" + str(angle) + "\n\r"

    s.write(command.encode("UTF8"))




# PiCamera setup

picam = Picamera2()

picam.configure(picam.create_preview_configuration(main={"size": (640, 480)}))

previewConfig = picam.create_preview_configuration()

previewConfig["transform"] = libcamera.Transform(hflip=1, vflip=1)

stillConfig = picam.create_still_configuration()

stillConfig["transform"] = libcamera.Transform(hflip=1, vflip=1)

picam.start()




# Allow the camera to warm up

time.sleep(0.1)




# Define color ranges in HSV

color_ranges = {

    'g': ([36, 25, 25], [86, 255, 255]),  # Green in HSV

    'r': ([0, 50, 50], [10, 255, 255]),   # Red in HSV (lower range)

    'b': ([100, 150, 0], [140, 255, 255]) # Blue in HSV

}




# Adjust servo based on color detection

def adjust_servo_based_on_color(color_key):

    # This part simply sets the Hue values of the color ranges from the above dictionary

    lower_bound, upper_bound = color_ranges[color_key]  

    lower_bound = np.array(lower_bound, dtype="uint8")

    upper_bound = np.array(upper_bound, dtype="uint8")

   

    while True:

        # Capture the current frame

        image = picam.capture_array()




        # Convert the image to HSV for color detection

        hsv_image = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

       

        # Create a mask for the selected color (essentially it blacks out everything that isn't that color)

        mask = cv2.inRange(hsv_image, lower_bound, upper_bound)

        mask = cv2.GaussianBlur(mask, (5, 5), 0)

       

        # Find contours in the mask, which means the outline of the detected color areas in the mask

        contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

       

        # We now measure the len of the contours since the mask will leave us with the area of most wiggle room

        if len(contours) > 0:

            # Find the largest contour and its bounding box

            largest_contour = max(contours, key=cv2.contourArea)

            (x, y, w, h) = cv2.boundingRect(largest_contour)

           

            # Calculate the center of the bounding box

            cx = x + w // 2

            cy = y + h // 2

           

            # Get the image dimensions

            (frame_height, frame_width) = image.shape[:2]

           

            # Calculate the error between the center of the screen and the color block

            error_x = cx - frame_width // 2

            error_y = cy - frame_height // 2

           

            # Adjust the servos based on the error

            # Assuming the servos start at 90 degrees and adjust based on error

            servo1_angle = 90 + (error_x // 10)

            servo2_angle = 90 + (error_y // 10)

           

            Servo1(servo1_angle)

            Servo2(servo2_angle)

           

            # Optionally show the result on a window

            cv2.rectangle(image, (x, y), (x + w, y + h), (0, 255, 0), 2)

            cv2.imshow("Frame", image)

           

            # Break the loop when a key is pressed

            if cv2.waitKey(1) & 0xFF == ord('q'):

                break

        else:

            print("No color detected")

       

        # Small delay to prevent overloading

        time.sleep(0.1)




# Main loop

try:

    adjust_servo_based_on_color('g')  # Looking for green color block

finally:

    # Release the camera and close windows

    picam.stop()

    cv2.destroyAllWindows()



