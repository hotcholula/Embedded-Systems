'''Pin Guide 

Photo resistors:  
27 pi -> resistor (O,B,G)
17 pi -> resistor (O,B,R)

Motor Control:
n1 MC -> 5
n2 MC -> 19
n3 MC -> 13
n4 MC -> 6

Servos:
14 MB -> Servo on cam 
15 MB -> Servo on base

Direcional LEDs:
13 pi -> Led 
5 pi -> Led



'''
import time
import RPi.GPIO as GPIO
from gpiozero import Motor
import math
import cv2
import numpy as np
import serial
from picamera2 import Picamera2
import libcamera

# GPIO setup
GPIO.setmode(GPIO.BCM)

# Pins for photoresistors
l_photo_PIN = 17 # was 19
r_photo_PIN = 27 # was 26
GPIO.setup(l_photo_PIN, GPIO.IN)  # Set as input
GPIO.setup(r_photo_PIN, GPIO.IN)  # Set as input


# Motor setup
left_motor = Motor(13, 19) #  was 12 and 23
right_motor = Motor(5, 6) # was 27 and 17 

# Servos
servo_cam_PIN = 14  # Pin 14 for servo on the camera
servo_base_PIN = 15  # Pin 15 for servo on the base

# Directional LEDs
left_led_PIN = 13  # Pin 13 for left directional LED
right_led_PIN = 5  # Pin 5 for right directional LED
GPIO.setup(left_led_PIN, GPIO.OUT)
GPIO.setup(right_led_PIN, GPIO.OUT)

############################GPIO setup for Ultrasonic Sensors
TRIG_PIN_0 = 23
ECHO_PIN_0 = 24
TRIG_PIN_1 = 4
ECHO_PIN_1 = 18

GPIO.setup(TRIG_PIN_0, GPIO.OUT)
GPIO.setup(ECHO_PIN_0, GPIO.IN)
GPIO.setup(TRIG_PIN_1, GPIO.OUT)
GPIO.setup(ECHO_PIN_1, GPIO.IN)

# Function to calculate distance from ultrasonic sensor
def get_distance(trig_pin, echo_pin):
    GPIO.output(trig_pin, False)
    time.sleep(0.1)

    GPIO.output(trig_pin, True)
    time.sleep(0.00001)
    GPIO.output(trig_pin, False)

    while GPIO.input(echo_pin) == 0:
        pulse_start = time.time()
    while GPIO.input(echo_pin) == 1:
        pulse_end = time.time()

    pulse_duration = pulse_end - pulse_start
    distance = pulse_duration * 17150  # Speed of sound / 2
    return distance
    
# make the bot do a 180-degree turn if an obj is too close on the sides ultra 
def turn_around():
    print("Object too close! Turning 180 degrees.")
    
    # Turn on the left LED (indicating left turn)
    GPIO.output(left_led_PIN, True)
    
    # turning 180 degree
    left_motor.backward(0.5)
    right_motor.forward(0.5)
    
    time.sleep(1.5)  #180 degree turn (tweak as needed)
    
    left_motor.stop()
    right_motor.stop()

    # Turn off the LED after completing the turn
    GPIO.output(left_led_PIN, False)

    print("Turn complete.")

# Constants
WHEEL_BASE = 0.2  # Distance between the left and right wheels (in meters, for example)
SPEED_FACTOR = 0.1  # Scaling factor to convert motor steps to distance moved (tune this as needed)
KNOWN_WIDTH = 5.0  # Known object width for distance calculation (cm)
FOCAL_LENGTH = 943  # Focal length of the camera (in the same units as KNOWN_WIDTH)
STOP_DISTANCE = 3  
STOP_DISTANCE_ULTRA = 1 # Stop when object is less than or equal to this distance (cm) for the ULTRs#########

# Initial robot position and heading
x_pos = 0.0
y_pos = 0.0
heading = 0.0  # In radians (0 means facing forward along the Y-axis)

# Last known photoresistor values
last_l_photo_val = GPIO.input(l_photo_PIN)
last_r_photo_val = GPIO.input(r_photo_PIN)

# Track positions for distance calculation
l_track_pos = 0
r_track_pos = 0

# Serial setup for communication with micro:bit
port = "/dev/ttyACM0"
BAUD = 115200
s = serial.Serial(port, BAUD, timeout=4)
s.parity = serial.PARITY_NONE
s.databits = serial.EIGHTBITS
s.stopbits = serial.STOPBITS_ONE

# PiCamera setup
picam = Picamera2()
picam.configure(picam.create_preview_configuration(main={"size": (640, 480)}))
picam.start()

# Allow the camera to warm up
time.sleep(0.1)

# Define color ranges in HSV
color_ranges = {
    'g': ([36, 110, 65], [75, 255, 255]),  # Green in HSV
    'r': ([155, 0, 100], [180, 255, 255]),   # Red in HSV DOES NOT WORK
    'b': ([100, 0, 100], [120, 255, 255])   # Blue in HSV DOES NOT WORK
}
dict_ranges = {
	'g': (0 , 255, 0),
	'r': (255, 0, 0),                                  
	'b': (0, 0, 255)
}
# Servo control functions
def Servo1(color, angle, distance):
    #print(f"Servo1 angle: {angle}")
    command = f"S1:{angle}{color}{distance}\n"
    #print(command)
    s.write(command.encode("UTF8"))
    #time.sleep(0.05)

def Servo2(color, angle, distance):
    #print(f"Servo2 angle: {angle}")
    command = f"S2:{angle}{color}{distance}\n"
    #print(command)
    s.write(command.encode("UTF8"))
    #time.sleep(0.05)
    
"""def Left_Motor(speed):
	command = f"LM:{speed}\n"
	s.write(command.encode("UTF8"))

def Right_Motor(speed):
	command = f"RM:{speed}\n"
	s.write(command.encode("UTF8"))"""

# Function to calculate distance
def calculate_distance(known_width, focal_length, width_in_pixels):
    return (known_width * focal_length) / width_in_pixels

# Function to get photoresistor values
def get_photo_val():
    left_photo_val = GPIO.input(l_photo_PIN)
    right_photo_val = GPIO.input(r_photo_PIN)
    print(f"Left: {left_photo_val}, Right: {right_photo_val}")
    return left_photo_val, right_photo_val

# Function to update position based on motor movements
def update_position(left_photo_val, right_photo_val, left_speed, right_speed):
    global l_track_pos, r_track_pos, last_l_photo_val, last_r_photo_val, x_pos, y_pos, heading
    
    # Update motor movement tracking based on photoresistor changes
    if left_photo_val != last_l_photo_val:
        if left_speed > 0:
            l_track_pos += 1
        elif left_speed < 0:
            l_track_pos -= 1
    last_l_photo_val = left_photo_val

    if right_photo_val != last_r_photo_val:
        if right_speed > 0:
            r_track_pos += 1
        elif right_speed < 0:
            r_track_pos -= 1
    last_r_photo_val = right_photo_val

    # Calculate distance moved by each track
    left_dist = l_track_pos * SPEED_FACTOR
    right_dist = r_track_pos * SPEED_FACTOR

    # Forward movement and rotation
    forward_dist = (left_dist + right_dist) / 2
    rotation = (right_dist - left_dist) / (WHEEL_BASE/2)

    # Update heading and position
    heading = rotation
    x_pos = forward_dist * math.cos(heading)
    y_pos = forward_dist * math.sin(heading)

    #print(f"Position -> X: {x_pos:.2f}, Y: {y_pos:.2f}, Heading: {math.degrees(heading):.2f}°")
    #print(f"Polar distance for vector -> LM: {left_dist}, RM{right_dist}")
    print(f"Position -> X: {x_pos:.2f}, Y: {y_pos:.2f} ")
    return x_pos, y_pos, heading

# Motor control function to adjust based on servo angle
def control_motors_based_on_servo(servo1_angle, servo2_angle):
    # Adjust motor speeds based on servo angles
    if servo1_angle < 90:
        left_speed = 0.3
        right_speed = 0.5
    elif servo1_angle > 90:
        left_speed = 0.5
        right_speed = 0.3
    else:
        left_speed = right_speed = 0.5

    return left_speed, right_speed

def control_motors(left_speed, right_speed):
    if left_speed > 0:
        left_motor.forward(left_speed)
    elif left_speed < 0:
        left_motor.backward(-left_speed)
    else:
        left_motor.stop()

    if right_speed > 0:
        right_motor.forward(right_speed)
    elif right_speed < 0:
        right_motor.backward(-right_speed)
    else:
        right_motor.stop()

# Function to adjust servos and control motors
def adjust_servo_and_move(color_key):
    lower_bound, upper_bound = color_ranges[color_key]
    lower_bound = np.array(lower_bound, dtype="uint8")
    upper_bound = np.array(upper_bound, dtype="uint8")

    while True:
        # Capture the current frame
        image = picam.capture_array()
        image = cv2.flip(image, -1)  # Flip image horizontally and vertically

        hsv_image = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        image_RGB = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        mask = cv2.inRange(hsv_image, lower_bound, upper_bound)
        mask = cv2.GaussianBlur(mask, (5, 5), 0)

        contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

        if len(contours) > 0:
            largest_contour = max(contours, key=cv2.contourArea)
            (x, y, w, h) = cv2.boundingRect(largest_contour)

            cx = x + w // 2
            cy = y + h // 2
            (frame_height, frame_width) = image_RGB.shape[:2]

            error_x = cx - frame_width // 2
            error_y = cy - frame_height // 2

            servo1_angle = max(0, min(180, 90 + (error_x // 10)))
            servo2_angle = max(0, min(180, 90 + (error_y // 10)))
            
            distance = calculate_distance(KNOWN_WIDTH, FOCAL_LENGTH, w)
            distance_0 = get_distance(TRIG_PIN_0, ECHO_PIN_0)  #Ultras go here
            distance_1 = get_distance(TRIG_PIN_1, ECHO_PIN_1) 
			
            print(f"Distance to object: {distance:.2f} cm")
            Servo1(color_key, servo1_angle, distance)
            Servo2(color_key, servo2_angle, distance)

            # Control motors based on servo angles
            left_speed, right_speed = control_motors_based_on_servo(servo1_angle, servo2_angle) #Originally servo1_angle
            control_motors(left_speed, right_speed)
            
            if distance <= STOP_DISTANCE:
                left_speed = right_speed = 0
                print("Block found, stopping motors")
            
            if distance_0 < STOP_DISTANCE_ULTRA or distance_1 < STOP_DISTANCE_ULTRA: # turn around if too close to the STOPPPPP 
				turn_around()
				
            update_position(GPIO.input(l_photo_PIN), GPIO.input(r_photo_PIN), left_speed, right_speed)

            # Display the result
            cv2.rectangle(image_RGB, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.imshow("Frame", image_RGB)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        else:
            print("No color detected")

        time.sleep(0.1)

# Main control loop I need alex to combine with with the color follower its the last thin gthey are all in 1 code but its a loop level problem 
def main_loop():
    while True:
        left_photo_val, right_photo_val = get_photo_val()
        adjust_servo_and_move('g')

# Start the main loop
main_loop()
