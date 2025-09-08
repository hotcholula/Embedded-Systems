'''Pin Guide 

Photo resistors:  
27 pi -> resistor (O,B,G)
17 pi -> resistor (O,B,R)

Motor Control:
n1 MC -> 6
n2 MC -> 5
n3 MC -> 13
n4 MC -> 19

Servos:
14 MB -> Servo on cam 
15 MB -> Servo on base
16 MB -> Servo on crane

Direcional LEDs:
13 pi -> Led 
5 pi -> Led

Magnet:
26 pi

ULTRASONIC:
24 TRIG PIN
23 ECHOPIN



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
l_photo_PIN = 17 
r_photo_PIN = 27 
GPIO.setup(l_photo_PIN, GPIO.IN)  # Set as input

GPIO.setup(r_photo_PIN, GPIO.IN)  # Set as input

# Motor setup
left_motor = Motor(13, 19) #  was 12 and 23
right_motor = Motor(6, 5) # was 27 and 17 

############################GPIO setup for Ultrasonic Sensors
TRIG_PIN_0 = 24
ECHO_PIN_0 = 23

GPIO.setup(TRIG_PIN_0, GPIO.OUT)
GPIO.setup(ECHO_PIN_0, GPIO.IN)


############################GPIO setup for the stepper motor
MAGNET_PIN = 26
IN1 = 12
IN2 = 16
IN3 = 20
IN4 = 21
GPIO.setup(IN1, GPIO.OUT)
GPIO.setup(IN2, GPIO.OUT)
GPIO.setup(IN3, GPIO.OUT)
GPIO.setup(IN4, GPIO.OUT)
GPIO.setup(MAGNET_PIN, GPIO.OUT)

# Define the half-step sequence for the stepper motor
halfstep_seq = [
    [1, 0, 0, 0],
    [1, 1, 0, 0],
    [0, 1, 0, 0],
    [0, 1, 1, 0],
    [0, 0, 1, 0],
    [0, 0, 1, 1],
    [0, 0, 0, 1],
    [1, 0, 0, 1]
]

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
    
# make the bot do a 180-degree turn if am obj is too close on the sides ultra 
def turn_around():
    print("Object too close! Turning 180 degrees.")
    
    # turning 180 degree
    left_motor.backward(0.5)
    right_motor.forward(0.5)
    
    time.sleep(1.5)  #180degree turn (tweak as needed)
    
    left_motor.stop()
    right_motor.stop()

    print("Turn complete.")


# Constants
WHEEL_BASE = 0.2  # Distance between the left and right wheels (in meters, for example)
SPEED_FACTOR = 0.1  # Scaling factor to convert motor steps to distance moved (tune this as needed)
KNOWN_WIDTH = 2.5  # Known object width for distance calculation (cm)
FOCAL_LENGTH = 621.94  # Focal length of the camera (in the same units as KNOWN_WIDTH)
STOP_DISTANCE = 9.35;  # Stop when object is less than or equal to this distance (cm)
STOP_DISTANCE_SQUARE = 3;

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
time.sleep(1)

# Define color ranges in HSV
color_ranges = {
	'g' : ([115, 145, 50], [150,200, 50]),
	'b' : ([0, 130, 60], [37, 190, 255]),
	'r' : ([108, 0, 15], [255, 30, 130]),
	'y' : ([160, 125, 0], [255,230, 100]),
	'b_square' : ([0, 145, 185], [80, 220, 255])
}
dict_ranges = {
	'g': (0 , 255, 0),
	'r': (255, 0, 0),                                  
	'b': (0, 0, 255)
}
# Servo control functions
def Servo1(angle):
    #print(f"Servo1 angle: {angle}")
    command = f"S1:{angle}\n"
    s.write(command.encode("UTF8"))
    #time.sleep(0.05)

def Servo2(angle):
    #print(f"Servo2 angle: {angle}")
    command = f"S2:{angle}\n"
    s.write(command.encode("UTF8"))
    #time.sleep(0.05)

def Servo4(angle):
    #print(f"Servo2 angle: {angle}")
    command = f"S4:{angle}\n"
    s.write(command.encode("UTF8"))
    #time.sleep(0.05)

def Servo3(target_angle,current_angle):  
    step = 2  
    while current_angle != target_angle:
        if current_angle < target_angle:
            current_angle += step
            if current_angle > target_angle:  
                current_angle = target_angle
        else:
            current_angle -= step
            if current_angle < target_angle:  
                current_angle = target_angle
        command = f"S3:{current_angle}\n"
        s.write(command.encode("UTF8"))
        time.sleep(0.05)  

def rotate_stepper(duration, counter_clockwise=True):
    start_time = time.time()
    sequence = halfstep_seq if counter_clockwise else halfstep_seq[::-1]
    
    while time.time() - start_time < duration:
        for step in sequence:
            GPIO.output(IN1, step[0])
            GPIO.output(IN2, step[1])
            GPIO.output(IN3, step[2])
            GPIO.output(IN4, step[3])
            time.sleep(0.001) 

def activate_electromagnet():
    GPIO.output(MAGNET_PIN, GPIO.HIGH)
    
def deactivate_electromagnet():
    GPIO.output(MAGNET_PIN, GPIO.LOW)


# Function to calculate general distance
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
def control_motors_based_on_servo(servo1_angle):
    # Adjust motor speeds based on servo angles
    '''if servo1_angle < 90:
        left_speed = -0.3
        right_speed = 0.5
    elif servo1_angle > 90:
        left_speed = 0.5
        right_speed = -0.3'''
    
    if servo1_angle < 90 and servo1_angle > 45:
        left_speed = -0.4
        right_speed = 0.6
    elif servo1_angle <= 45:
        left_speed = -0.5
        right_speed = 0.7
    elif servo1_angle > 90 and servo1_angle < 135:
        left_speed = 0.6
        right_speed = -0.4
    elif servo1_angle >= 135:
        left_speed = 0.7
        right_speed = -0.5
    else:
        left_speed = right_speed = 0.6

    return left_speed, right_speed

def control_motors(left_speed, right_speed):
    #time.sleep(0.1)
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
        image_RGB = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        image_RGB = cv2.cvtColor(image_RGB, cv2.COLOR_BGR2RGB)
        
        mask = cv2.inRange(image_RGB, lower_bound, upper_bound)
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

            print(f"Distance to object: {distance:.2f} cm")
            #Servo1(servo1_angle)
            #Servo2(servo2_angle)

            # Control motors based on servo angles
            left_speed, right_speed = control_motors_based_on_servo(servo1_angle) 
            control_motors(left_speed, right_speed)
            '''if distance == 11.5:
                control_motors(0.2, 0.2)'''
            if distance <= STOP_DISTANCE and servo1_angle == 90:
                left_motor.stop()
                '''right_motor.forward(0.5)
                time.sleep(1)'''
                right_motor.stop()
                print("Block found, stopping motors")
                break
            if distance <= STOP_DISTANCE and servo1_angle != 90:
                control_motors(-0.5,0)
                time.sleep(0.2)
                
            #update_position(GPIO.input(l_photo_PIN), GPIO.input(r_photo_PIN), left_speed, right_speed)

            # Display the result
            cv2.rectangle(image_RGB, (x, y), (x + w, y + h), (0, 255, 0), 2)
            image_RGB = cv2.cvtColor(image_RGB, cv2.COLOR_RGB2BGR)
            cv2.imshow("Frame", image_RGB)
            cv2.imshow("Mask", mask)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        if len(contours) <= 0:
            print("No color detected but searching for one")
            control_motors(-0.6,0.6)
           


        time.sleep(0.1)

def move_to_square(color_key):
    lower_bound, upper_bound = color_ranges[color_key]
    lower_bound = np.array(lower_bound, dtype="uint8")
    upper_bound = np.array(upper_bound, dtype="uint8")

    while True:
        # Capture the current frame
        image = picam.capture_array()
        image = cv2.flip(image, -1)  # Flip image horizontally and vertically
        image_RGB = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        image_RGB = cv2.cvtColor(image_RGB, cv2.COLOR_BGR2RGB)
        mask = cv2.inRange(image_RGB, lower_bound, upper_bound)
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
            print(f"Distance to object: {distance:.2f} cm")
            # Control motors based on servo angles
            left_speed, right_speed = control_motors_based_on_servo(servo1_angle) 
            control_motors(left_speed, right_speed)
            if distance <= STOP_DISTANCE_SQUARE:
                left_motor.stop()
                right_motor.stop()
                print("Block found, stopping motors")
                break
            #update_position(GPIO.input(l_photo_PIN), GPIO.input(r_photo_PIN), left_speed, right_speed)

            # Display the result
            cv2.rectangle(image_RGB, (x, y), (x + w, y + h), (0, 255, 0), 2)
            image_RGB = cv2.cvtColor(image_RGB, cv2.COLOR_RGB2BGR)
            cv2.imshow("Frame", image_RGB)
            cv2.imshow("Mask", mask)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        if len(contours) <= 0:
            print("No color detected but searching for one")
            control_motors(-0.6,0.6)

        time.sleep(0.1)

def control_crane():
    activate_electromagnet()
    rotate_stepper(duration=14.87, counter_clockwise=False)
    time.sleep(1)
    #rotate_stepper(duration=0.05, counter_clockwise=True)
    #time.sleep(1)
    Servo3(90,105)
    time.sleep(1)
    Servo3(130,90)
    time.sleep(1)
    Servo3(105,130)
    time.sleep(1)
    rotate_stepper(duration=14.87, counter_clockwise=True)
    Servo3(20,105) 
    rotate_stepper(duration=2, counter_clockwise=False) #2 seconds
    deactivate_electromagnet()
    rotate_stepper(duration=2, counter_clockwise=True)
    Servo3(105, 20)


# Main loop
try:
    '''adjust_servo_and_move('y')  
    control_crane()
    adjust_servo_and_move('y')
    control_crane()
    adjust_servo_and_move('y')
    control_crane()
    adjust_servo_and_move('y')
    control_crane()
    adjust_servo_and_move('y')
    control_crane()
    adjust_servo_and_move('y')
    control_crane()
    adjust_servo_and_move('y')
    control_crane()'''
    
    move_to_square('b_square')
    time.sleep(0.5)
    control_motors(1,1)
    time.sleep(0.5)
    #left_motor.forward(0.5)
    control_motors(0.8,-0.5)
    time.sleep(3)
    left_motor.stop()
    right_motor.stop()
    #Unload the blocks
    Servo2(20)
    time.sleep(1)
    Servo2(50)
    time.sleep(1)
    Servo2(95)
    time.sleep(1)
    Servo4(180)
    time.sleep(10)
    control_motors(0.7, 0.7)
    time.sleep(2)
    Servo4(65)
    time.sleep(1)
    Servo2(10)

finally:
	picam.stop()
	cv2.destroyAllWindows()
	GPIO.cleanup()
