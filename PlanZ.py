#Library imports
from picamera2 import Picamera2, Preview
import numpy as np 
from gpiozero import Motor
from time import sleep
import libcamera
from PIL import Image

#Constructing objects
picam = Picamera2()
#picam = start_preview(Preview.QTGL)
camera_config = picam.create_preview_configuration()
camera_config["transform"] = libcamera.Transform(hflip=1,vflip=1)
still_cam_config = picam.create_still_configuration()
still_cam_config["transform"] = libcamera.Transform(hflip=1,vflip=1)
picam.configure(camera_config)
picam.start_preview(Preview.QTGL)
picam.start()
sleep(2)

right_motor = Motor(24,23)
left_motor = Motor(27,17) 

#Methods
def capture_file():
    picam.capture_file("image.jpg")
    img = Image.open("image.jpg")
    return img
def process_image(image):
    Array = np.array(image)[430:460,190:440] #Gerards parameters
    left_half = np.mean(Array[:,:125])
    right_half = np.mean(Array[:,125:])
    difference = right_half - left_half
    return difference, left_half, right_half
def adjust_motors(difference, left_half, right_half):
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
        left_motor.forward(0.5)
        right_motor.forward(0.5)

#Actual Parameters
while True:
    image = capture_file
    difference, leftW, rightW = process_image(image)
    adjust_motors(difference, leftW, rightW)
        
