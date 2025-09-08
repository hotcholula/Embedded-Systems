#This program captures an image, processes it, determines where the line is, adjusts the robots direction
#Library Imports
from picamera2 import Picamera2, Preview
import numpy as np 
from gpiozero import Motor, Robot
from time import sleep
import libcamera
from PIL import Image

#Set up motors
left_motor = Motor(5,6)
right_motor = Motor(13,19)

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

"""def capture_picture():
    picam.capture_file("image.jpg")
    image = Image.open("image.jpg")
    imageArray = np.array(image)[430:460, 190:440]
    return imageArray
    
def process_image(imageArray):
    left_half = np.mean(imageArray[:, :125])
    right_half = np.mean(imageArray[:,125:]) 
    difference = right_half-left_half
    return difference
    
def adjust_motors(difference):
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
        robot.forward(0.5) """
    

while True:
	picam.capture_file("image.jpg")
	image = Image.open("image.jpg")
	#convert to numpy array
	imageArray = np.array(image)[430:460, 170:460] #captures specific region of interest
	leftHalf = np.mean(imageArray[:, :125]) 
	rightHalf = np.mean(imageArray[:,125:])
    
	# print(rightHalf, leftHalf)
  
	difference = rightHalf-leftHalf
    
	if difference > 15:
		left_motor.backward(0.35)
		right_motor.forward(0.5)     
       
	elif difference < -15:
		left_motor.forward(0.5)
		right_motor.backward(0.35)        
	elif (leftHalf > 170) and (rightHalf < 50):
		left_motor.forward(0.5)
		right_motor.backward(0.5)
	elif (leftHalf < 50) and (rightHalf > 170):
		left_motor.backward(0.5)
		right_motor.forward(0.5)
		
	elif leftHalf + rightHalf > 300:
		left_motor.backward(0.4)
		right_motor.forward(0.4)
		
	else:
		left_motor.forward(0.8)
		right_motor.forward(0.8)
        
        
    
#Create the robot object
robot



