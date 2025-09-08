import cv2
import numpy as np
import serial
import time
from picamera2 import Picamera2, Preview
import libcamera 

# Serial setup for Micro:bit
port = "/dev/ttyACM0"
BAUD = 115200
s = serial.Serial(port, BAUD, timeout=4)
s.parity = serial.PARITY_NONE
s.databits = serial.EIGHTBITS
s.stopbits = serial.STOPBITS_ONE

# Servo control functions
def Servo1(angle):
    command = "S1:" + str(angle) + "\n\r"
    s.write(command.encode("UTF8"))

def Servo2(angle):
    command = "S2:" + str(angle) + "\n\r"
    s.write(command.encode("UTF8"))

# PiCamera setup
picam = Picamera2()
picam.framerate = 32
previewConfig = picam.create_preview_configuration()
previewConfig["transform"] = libcamera.Transform(hflip=1, vflip=1)
stillConfig = picam.create_still_configuration()
stillConfig["transform"] = libcamera.Transform(hflip=1, vflip=1)
#Array_Of_Colors = picam.create_buffers({"size": (640, 480)})

# Allow the camera to warm up
time.sleep(0.1)

# Define color ranges in HSV
color_ranges = {
    'g': ([36, 25, 25], [86, 255, 255]),   # Green in HSV
    'r': ([0, 50, 50], [10, 255, 255]),    # Red in HSV (lower range)
    'b': ([100, 150, 0], [140, 255, 255])  # Blue in HSV
}

# Known width of the object in real-world units (e.g., inches or cm)
KNOWN_WIDTH = 5.08  # Adjust based on the object

# Focal length of the camera (this must be determined experimentally or from camera specs)
FOCAL_LENGTH = 400  # You can compute this from known objects

def calculate_distance_to_camera(known_width, focal_length, pixel_width):
    # Formula: distance = (known_width * focal_length) / pixel_width
    return (known_width * focal_length) / pixel_width

# Adjust servo based on color detection and calculate distance
def adjust_servo_based_on_color(color_key):
    lower_bound, upper_bound = color_ranges[color_key]   
    lower_bound = np.array(lower_bound, dtype="uint8")
    upper_bound = np.array(upper_bound, dtype="uint8")
    
    for frame in picam.capture_continuous(Array_Of_Colors, format="bgr", use_video_port=True):
        image = frame.array
        
        # Convert the image to HSV for color detection
        hsv_image = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        
        # Create a mask for the selected color
        mask = cv2.inRange(hsv_image, lower_bound, upper_bound)
        mask = cv2.GaussianBlur(mask, (5, 5), 0)
        
        # Find contours in the mask
        contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        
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
            servo1_angle = 90 + (error_x // 10)
            servo2_angle = 90 + (error_y // 10)
            
            Servo1(servo1_angle)
            Servo2(servo2_angle)
            
            # Calculate the distance to the object
            distance = calculate_distance_to_camera(KNOWN_WIDTH, FOCAL_LENGTH, w)
            print(f"Distance to object: {distance:.2f} units")
            
            # Optionally show the result on a window
            cv2.rectangle(image, (x, y), (x + w, y + h), (0, 255, 0), 2) #In BGR form keep in mind
            cv2.putText(image, f"Distance: {distance:.2f}", (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
            cv2.imshow("Frame", image)
            
            # Break the loop when a key is pressed
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        else:
            print("No color detected")
        
        # Clear the stream for the next frame
        Array_Of_Colors.truncate(0)
        
        time.sleep(0.1)

# Main loop
try:
    adjust_servo_based_on_color('g')  # Looking for green color block
finally:
    # Release the camera and close windows
    picam.close()
    cv2.destroyAllWindows()
