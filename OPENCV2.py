import cv2
import numpy as np
import serial
import time
from picamera2 import Picamera2
import libcamera

# Serial setup for communication with micro:bit
port = "/dev/ttyACM0"
BAUD = 115200
s = serial.Serial(port, BAUD, timeout=4)
s.parity = serial.PARITY_NONE
s.databits = serial.EIGHTBITS
s.stopbits = serial.STOPBITS_ONE

# Servo control functions
def Servo1(color,angle, distance):
    print(f"Servo1 angle: {angle}")
    x = "S1:"
    #if len(str(angle)) == 2:
    #    x = "S1:_" 
    command = x + str(angle)+ color + str(distance) + "\n\r"
    print(command)
    s.write(command.encode("UTF8"))
    

def Servo2(color, angle, distance):
    print(f"Servo2 angle: {angle}")
    y = "S2:"
    #if len(str(angle)) == 2:
    #    y = "S2:_" 
    command = y + str(angle)+ color + str(distance) + "\n\r"
    print(command)
    s.write(command.encode("UTF8"))
	
#Servo1(20)
#Servo2(20)

# PiCamera setup
picam = Picamera2()
picam.configure(picam.create_preview_configuration(main={"size": (640, 480)}))
picam.start()

# Allow the camera to warm up
time.sleep(0.1)

# Define color ranges in HSV
color_ranges = {
    'g': ([36, 0, 0], [75, 255, 255]),  # Green in HSV
    'r': ([165, 150, 150], [190, 255, 255]),   # Red in HSV (lower range) was originally 0, 10
    'b': ([95, 150, 150], [105, 255, 255]) # Blue in HSV
}
rect_colors = {
    'g': (0, 255, 0),    # Green
    'r': (0, 0, 255),    # Red
    'b': (255, 0, 0)     # Blue
}

# Known object width (for example, the width of the color block in real life, in cm)
KNOWN_WIDTH = 5.0  # Adjust this based on the actual width of the object

# Focal length of the camera (in the same units as KNOWN_WIDTH)
FOCAL_LENGTH = 25  # Example value; you should experimentally determine this and it was 300 originally

# Function to calculate distance
def calculate_distance(known_width, focal_length, width_in_pixels):
    return (known_width * focal_length) / width_in_pixels

# Adjust servo based on color detection and calculate distance
def adjust_servo_and_calculate_distance(color_key):
    lower_bound, upper_bound = color_ranges[color_key]
    lower_bound = np.array(lower_bound, dtype="uint8")
    upper_bound = np.array(upper_bound, dtype="uint8")
    while True:
        # Capture the current frame
        image = picam.capture_array()

        # Apply the horizontal and vertical flips
        image = cv2.flip(image, -1)  # Flips both horizontally and vertically
	
        # Convert the image to HSV for color detection
        hsv_image = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        image_RGB = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        cv2.imshow("RGB_ image", image_RGB)
        cv2.imshow("HSV image", hsv_image)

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
            (frame_height, frame_width) = image_RGB.shape[:2]

            # Calculate the error between the center of the screen and the color block
            error_x = cx - frame_width // 2
            error_y = cy - frame_height // 2

            # Adjust the servos based on the error
            servo1_angle = max(0, min(180, 90 + (error_x // 10)))
            servo2_angle = max(0, min(180, 90 + (error_y // 10)))
            
            #servo1_angle = max(0, min(180, 90 + (error_x // 10)))
            #servo2_angle = max(0, min(180, 90 + (error_y // 10)))            
            

            # Calculate the distance to the object
            distance = calculate_distance(KNOWN_WIDTH, FOCAL_LENGTH, w)
            print(f"Distance to object: {distance:.2f} feet")
            
            Servo1(color_key, servo1_angle, distance)
            Servo2(color_key, servo2_angle, distance)

            # Optionally show the result on a window
            cv2.rectangle(image_RGB, (x, y), (x + w, y + h), (0, 255, 0), 2)  #Change
            cv2.imshow("Frame", image_RGB)

            # Break the loop when a key is pressed
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        else:
            print("No color detected")

        # Small delay to prevent overloading
        time.sleep(0.1)

# Main loop
try:
    adjust_servo_and_calculate_distance('r')  # Looking for green color block
finally:
    picam.stop()
    cv2.destroyAllWindows()
