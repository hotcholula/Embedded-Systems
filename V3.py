import serial
import time
from gpiozero import Motor, Robot
import RPi.GPIO as GPIO
# trigger and echo when we make multiple we need multiple of these 
GPIO.setmode(GPIO.BCM)

#Micro:bit setup
port = "/dev/ttyACM0"
BAUD = 115200
s = serial.Serial(port, BAUD, timeout=4)
s.parity = serial.PARITY_NONE
s.databits = serial.EIGHTBITS
s.stopbits = serial.STOPBITS_ONE

#Instance Variables 21left and 20right 
l_photo_PIN = 19
r_photo_PIN = 21

x = GPIO.setup(l_photo_PIN, GPIO.IN)
y = GPIO.setup(r_photo_PIN, GPIO.IN)

right_motor = Motor(27,17)
left_motor = Motor(12,23)

#Setting up Robot from previous pins
robot = Robot(left = left_motor, right = right_motor)

l_track_pos = 0
r_track_pos = 0
last_l_photo_val = GPIO.input(l_photo_PIN)
last_r_photo_val = GPIO.input(r_photo_PIN)

	
def get_photo_val():
	left_photo_val = GPIO.input(l_photo_PIN)
	right_photo_val = GPIO.input(r_photo_PIN)
	print(left_photo_val, right_photo_val)
	
	return left_photo_val, right_photo_val
	
	
def get_distance(left_photo_val, right_photo_val, left_speed, right_speed):
	global l_track_pos, r_track_pos, last_l_photo_val, last_r_photo_val
	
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
	
	distance_coords = (l_track_pos, r_track_pos)
	print(f"Track Positions -> Left: {l_track_pos}, Right: {r_track_pos}")
	
	return distance_coords
		
	    
    	
def control_motors(left_speed,right_speed):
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
		
while True:
	left_photo_val, right_photo_val = get_photo_val()
	left_speed = 0.4
	right_speed = 0.4
	
	left_dist, right_dist = get_distance(left_photo_val, right_photo_val, left_speed, right_speed)
	
	control_motors(left_speed, right_speed)
	time.sleep(0.1)

	"""get_photo_val()
	left_motor.forward(0.5)
	right_motor.forward(0.5)"""
