from picamera2 import Picamera2, Preview
import numpy as np 
from gpiozero import Motor, Robot
from time import sleep
import libcamera
from PIL import Image
#Set up motors
left_motor = Motor(27,17)
right_motor = Motor(24,23)

#setting up picamera and Robot
robot = Robot(left = left_motor, right = right_motor)
picam = Picamera2()
picam.start_preview(Preview.QTGL)
previewConfig = picam.create_preview_configuration()
previewConfig["transform"] = libcamera.Transform(hflip=1, vflip=1)
stillConfig = picam.create_still_configuration()
stillConfig["transform"] = libcamera.Transform(hflip=1, vflip=1)
picam.configure(previewConfig)

picam.start()

def capture_file():
    picam.capture_file("image.jpg")
    image = Image.open("image.jpg")
    return image
def process_image(image):
    imageArray = np.array(image)[430:460, 190:440]
    left_half = np.mean(imageArray[:, :125]) #originally mean
    right_half = np.mean(imageArray[:,125:]) #originally mean
    difference = right_half-left_half
    return difference, right_half, left_half
def adjust_motors(difference, right_half, left_half):
    if difference > 15:
        left_motor.backward(0.5)
        right_motor.forward(0.75)
    elif difference < -15:
        left_motor.forward(0.75)
        right_motor.backward(0.5)
    elif left_half + right_half > 200:
        left_motor.forward(0.5)
        right_motor.forward(0.5)
    else:
        robot.forward(0.5)
    

"""while True:
    picam.capture_file("image.jpg")
    image = Image.open("image.jpg")
    imageArray = np.array(image)[430:460, 190:440]
    leftHalf = np.mean(imageArray[:, :125]) #originally mean
    rightHalf = np.mean(imageArray[:,125:]) #originally mean
    difference = rightHalf-leftHalf
    
    if difference > 15:
        motor1.backward(0.5)
        motor2.forward(0.75)
    elif difference < -15:
        motor1.forward(0.75)
        motor2.backward(0.5)
    elif leftHalf + rightHalf > 200:
        motor1.forward(0.5)
        motor2.forward(0.5)
    else:
        robot.forward(0.5) """
    

#Create the robot object
robot
#Mutators    
"""Image = Image.fromarray(imageArray)
Image.save("new_Image.jpg")
picam2.close() """

Image = capture_file()
difference, lefth, righth = process_image(Image)
adjust_motors(difference, lefth, righth)
Image.save("new_image.jpg")
picam.close()
