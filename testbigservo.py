import time
import RPi.GPIO as GPIO
from gpiozero import Motor
import math
import cv2
import numpy as np
import serial
from picamera2 import Picamera2
import libcamera

# Serial setup for communication with micro:bit
port = "/dev/ttyACM0"
BAUD = 115200
s = serial.Serial(port, BAUD, timeout=4)
s.parity = serial.PARITY_NONE
s.databits = serial.EIGHTBITS
s.stopbits = serial.STOPBITS_ONE

def Servo3(angle):
    #print(f"Servo3 angle: {angle}")
    command = f"S3:{angle}\n"
    #print(command)
    s.write(command.encode("UTF8"))
    #time.sleep(0.05)
    
def move_big_servo():
	Servo3(20)
	

while True:
	move_big_servo()
