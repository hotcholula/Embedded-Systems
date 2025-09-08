#Importing of the libraries, cv2 is used as a different method
import cv2
from picamera2 import Picamera2, Preview
import numpy as np 
from gpiozero import Motor
from time import sleep

#Constructors
picamera = Picamera2()
#picamera.configure(picamera.create_still_configuration(main = {"size": (640, 480)})) # sets camera resolution

camera_config = picamera.create_preview_configuration()
picamera.configure(camera_config)
picamera.start_preview(Preview.QTGL)
picamera.start()
sleep(2)

right_motor = Motor(24,23)
left_motor = Motor(27,17) 

print('test')

"""while True:
	left_motor.forward()
	right_motor.forward()"""

#Methods

#Captures the image and uses cv2 which is a vision library used for image processing (converts images to grayscale and binary)
def capture_image():
	image = picamera.capture_array()
	if image is None:
		print('no image captured')
	else:
		print('Image captured')
		cv2.imwrite("captured_image.jpg", image)
	return image  


def process_image(image):
	gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
	_, binary = cv2.threshold(gray, 95, 255, cv2.THRESH_BINARY)
	height,width = binary.shape
	left_half = binary[:, :width//2]
	right_half = binary[:, :width//2]
	
	left_white = np.sum(left_half == 255)
	right_white = np.sum(right_half == 255)
	return left_white, right_white
	
def auto_correct(left_white, right_white):
	if(left_white > right_white):
		left_motor.forward(0.5)
		right_motor.backward(0.3)
		sleep(5)
	elif(right_white > left_white):
		left_motor.backward(0.3)
		right_motor.forward(0.5)
		sleep(5)
	else:
		left_motor.forward(0.5)
		right_motor.forward(0.5)

while True:		
	img = capture_image()
	whiteL, whiteR = process_image(img)
	auto_correct(whiteL,whiteR)  
	sleep(0.1) 

