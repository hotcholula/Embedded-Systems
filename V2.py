from picamera2 import Picamera2, Preview
from time import sleep
from PIL import Image
import numpy as np
import serial
from gpiozero import Motor, Robot
import RPi.GPIO as GPIO
GPIO.setwarnings(False) # pin warning -tp

# Initialize the PiCamera
picam = Picamera2()

def GetPix():
    """Capture an image using PiCamera."""
    sleep(2) #Sleep timer from Dr. Spalletta
    picam.capture_file('image.jpg')
    image = Image.open('image.jpg')   
    return image

def COLOR(PictureArray):
    """Calculate the color range in the image (R, G, B)."""
    CRange = [[0, 254], [0, 254], [0, 254]]  # Max and min values for each of the three camera colors
    for i in range(PictureArray.shape[0]):
        for j in range(PictureArray.shape[1]):
            if PictureArray[i][j][0] > CRange[0][0]:
                CRange[0][0] = PictureArray[i][j][0]
            elif PictureArray[i][j][0] < CRange[0][1]:
                CRange[0][1] = PictureArray[i][j][0]
            if PictureArray[i][j][1] > CRange[1][0]:
                CRange[1][0] = PictureArray[i][j][1]
            elif PictureArray[i][j][1] < CRange[1][1]:
                CRange[1][1] = PictureArray[i][j][1]
            if PictureArray[i][j][2] > CRange[2][0]:
                CRange[2][0] = PictureArray[i][j][2]
            elif PictureArray[i][j][2] < CRange[2][1]:
                CRange[2][1] = PictureArray[i][j][2]
    return CRange

def ELIMINATE(PicArray, CR):
    """White out the pixels that belong to the specific color range."""
    for i in range(PicArray.shape[0]):
        for j in range(PicArray.shape[1]):
            if PicArray[i][j][0] < CR[0][0] and PicArray[i][j][1] > CR[0][1]:
                if PicArray[i][j][1] < CR[1][0] and PicArray[i][j][1] > CR[1][1]:
                    if PicArray[i][j][2] < CR[2][0] and PicArray[i][j][2] > CR[2][1]:
                        PicArray[i][j] = [254, 254, 254]
    return PicArray
#These functions are AI
#########################################################################
def calculate_distance_by_angle(servo_angle):
    """Calculate an estimated distance based on the servo angle."""
    # Linear relationship between servo angle and distance
    distance = max_distance - (servo_angle / 180) * (max_distance - min_distance)
    return distance

def calculate_distance_by_ratio(width, height):
    """Calculate the distance based on the ratio of the width to height of the detected color disk."""
    max_distance_ratio = 1.5  # Far objects, near 1:1 ratio
    min_distance_ratio = 2.5  # Close objects, wide aspect ratio
    ratio = width / height if height != 0 else 1  # Prevent division by zero
    estimated_distance = (max_distance_ratio / ratio) * 100  # Adjust scale factor based on calibration
    return estimated_distance
#########################################################################
def center_camera(PicArray):
    """Center the camera on the detected white area, and adjust motors based on the position."""
    global current_servo_angle, servo_increment

    # Get the coordinates of the white pixels
    white_coordinate = np.argwhere(PicArray == [254, 254, 254])
    
    if white_coordinate.size > 0:
        center_x = np.mean(white_coordinate[:, 1])
        center_y = np.mean(white_coordinate[:, 0])
        width = np.max(white_coordinate[:, 1]) - np.min(white_coordinate[:, 1])
        height = np.max(white_coordinate[:, 0]) - np.min(white_coordinate[:, 0])
        
        # Offset from center (assuming camera center is in the middle of the image)
        offset_x = center_x - PicArray.shape[1] // 2
        offset_y = center_y - PicArray.shape[0] // 2

        # Adjust motors based on the offset
        if offset_x < 0:  # White area is to the left
            GPIO.output(pin_13, GPIO.HIGH)
            GPIO.output(pin_19, GPIO.LOW)
            left_motor.forward()
        elif offset_x > 0:  # White area is to the right
            GPIO.output(pin_13, GPIO.LOW)
            GPIO.output(pin_19, GPIO.HIGH)
            right_motor.forward()
            
        if offset_y < 0:
            current_servo_angle -= servo_increment  # Move servo up
            current_servo_angle = max(current_servo_angle, 0)
        elif offset_y > 0:
            current_servo_angle += servo_increment  # Move servo down
            current_servo_angle = min(current_servo_angle, 180)

        # Calculate distances
        distance_by_angle = calculate_distance_by_angle(current_servo_angle)
        distance_by_ratio = calculate_distance_by_ratio(width, height)

        print(f"Distance by angle: {distance_by_angle} cm")
        print(f"Distance by ratio: {distance_by_ratio} cm")

        # If the distance is within a close range, stop the bot
        if distance_by_angle <= min_distance or distance_by_ratio <= min_distance:
            print("Object detected at close range. Stopping bot.")
            left_motor.stop()
            right_motor.stop()


def main():
    picam = Picamera2()
    camera_config = picam.create_preview_configuration()
    picam.configure(camera_config)
    left_motor = Motor(27,17)
    right_motor = Motor(24,23)
    robot = Robot(left = left_motor, right = right_motor)

# Servo angle tracking variables
    current_servo_angle = 90  # Default angle, assuming a 180-degree range
    servo_increment = 5  # Change in angle per movement

# Distance parameters
    max_distance = 200  # Max distance (in cm) at servo angle = 90 degrees
    min_distance = 5    # Min distance (in cm) at servo angle = 0 or 180 degrees

    pin_13 = 13
    pin_19 = 19

#Micro:bit configuration
    GPIO.setmode(GPIO.BCM)  # numbering
    GPIO.setup(pin_13, GPIO.OUT)  # Set pin 13 as output on pi 
    GPIO.setup(pin_19, GPIO.OUT)  # Set pin 19 as output on pi 
    while True:
        image = GetPix()
        print('Image captured')
        user_color = input("Enter color to find: ").lower()

        if user_color == "green":
            target = Image.open("InitialGreen0.jpg")
        elif user_color == "red":
            target = Image.open("InitialRed0.jpg")
        elif user_color == "blue":
            target = Image.open("InitialBlue0.jpg")

        target_array = np.array(target)
        CR = COLOR(target_array)
        image_arr = np.array(image)
        processed_image = ELIMINATE(image_arr, CR)

        # Save the whitened image
        whitened_image = Image.fromarray(processed_image)
        whitened_image.save('whitened_output.jpg')

        # Center the camera and move the motors
        center_camera(processed_image)

if __name__ == "__main__":
    main()

