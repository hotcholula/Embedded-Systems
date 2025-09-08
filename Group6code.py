import cv2
import numpy as np
from gpiozero import Motor, Robot
import RPi.GPIO as GPIO
from time import sleep

# Initialize motors
left_motor = Motor(27, 17)
right_motor = Motor(24, 23)
robot = Robot(left=left_motor, right=right_motor)

# Servo control
current_servo_angle = 90  # Default angle
servo_increment = 5  # Change in angle per movement
max_distance = 200  # Max distance at angle 90
min_distance = 5    # Min distance at angle 0

# Micro:bit GPIO configuration
pin_13 = 13
pin_19 = 19
GPIO.setmode(GPIO.BCM)
GPIO.setup(pin_13, GPIO.OUT)
GPIO.setup(pin_19, GPIO.OUT)

def calculate_distance_by_ratio(width, height):
    """Calculate distance based on the width-to-height ratio of the detected color disk."""
    max_distance_ratio = 1.5  
    min_distance_ratio = 2.5
    ratio = width / height if height != 0 else 1
    estimated_distance = (max_distance_ratio / ratio) * 100
    return estimated_distance

def load_hsv_range_from_image(image_path):
    """Load an image and calculate the average HSV values, returning a range."""
    image = cv2.imread(image_path)
    hsv_image = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    
    # Calculate the mean HSV values across the entire image
    mean_hsv = cv2.mean(hsv_image)[:3]
    
    # Set a range based on the mean value, +/- a fixed tolerance
    tolerance = 20  # Adjust tolerance for more or less flexibility
    lower_bound = np.array([max(mean_hsv[0] - tolerance, 0), max(mean_hsv[1] - tolerance, 0), max(mean_hsv[2] - tolerance, 0)])
    upper_bound = np.array([min(mean_hsv[0] + tolerance, 179), min(mean_hsv[1] + tolerance, 255), min(mean_hsv[2] + tolerance, 255)])
    
    return lower_bound, upper_bound

def detect_color(image, color_range):
    """Detect a specific color in the image using the provided HSV range."""
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, color_range[0], color_range[1])
    
    contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    
    if len(contours) > 0:
        largest_contour = max(contours, key=cv2.contourArea)
        x, y, w, h = cv2.boundingRect(largest_contour)
        cv2.rectangle(image, (x, y), (x+w, y+h), (0, 255, 0), 2)
        return (x, y, w, h), mask
    return None, mask

def center_on_color(image, color_range):
    """Center the camera on the detected color and control motors."""
    global current_servo_angle, servo_increment
    
    result, mask = detect_color(image, color_range)
    
    if result is not None:
        x, y, w, h = result
        center_x = x + w // 2
        center_y = y + h // 2
        offset_x = center_x - image.shape[1] // 2
        offset_y = center_y - image.shape[0] // 2

        if offset_x < -30:  
            left_motor.backward()
            right_motor.forward()
        elif offset_x > 30:  
            left_motor.forward()
            right_motor.backward()
        else:  
            left_motor.stop()
            right_motor.stop()

        if offset_y < -30:  
            current_servo_angle = max(0, current_servo_angle - servo_increment)
            GPIO.output(pin_13, GPIO.HIGH)
            GPIO.output(pin_19, GPIO.LOW)
        elif offset_y > 30:  
            current_servo_angle = min(180, current_servo_angle + servo_increment)
            GPIO.output(pin_13, GPIO.LOW)
            GPIO.output(pin_19, GPIO.HIGH)
        
        distance_by_ratio = calculate_distance_by_ratio(w, h)
        print(f"Distance by ratio: {distance_by_ratio} cm")
        
        if distance_by_ratio <= min_distance:
            left_motor.stop()
            right_motor.stop()
            print("Color detected and centered.")
    else:
        print("Color not detected.")

# Main loop
cap = cv2.VideoCapture(0)  # Open the camera

# Load HSV ranges from images
red_hsv_range = load_hsv_range_from_image('FinalRed0.jpg')
green_hsv_range = load_hsv_range_from_image('FinalGreen0.jpg')
blue_hsv_range = load_hsv_range_from_image('FinalBlue0.jpg')

color_ranges = {
    "red": red_hsv_range,
    "green": green_hsv_range,
    "blue": blue_hsv_range
}

while True:
    ret, frame = cap.read()
    
    if not ret:
        print("Failed to capture image")
        break
    
    user_color = input("Enter color to find (red, green, blue): ").lower()
    if user_color in color_ranges:
        center_on_color(frame, color_ranges[user_color])
    else:
        print("Invalid color. Try again.")
    
    cv2.imshow('Camera Feed', frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
