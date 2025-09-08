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

# PiCamera setup
picam = Picamera2()
picam.configure(picam.create_preview_configuration(main={"size": (640, 480)}))
picam.start()

# Allow the camera to warm up
time.sleep(0.1)

while True:
	image = picam.capture_array()
	
	image = cv2.flip(image, -1)  # Flips both horizontally and vertically
	hsv_image = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
	cv2.imshow("HSV image", hsv_image)
