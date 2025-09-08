import serial
import time
from gpiozero import Motor, Robot

port = "/dev/ttyACM0"
BAUD = 115200
s = serial.Serial(port, BAUD, timeout=4)
s.parity = serial.PARITY_NONE
s.databits = serial.EIGHTBITS
s.stopbits = serial.STOPBITS_ONE

left_motor = Motor(17,27)
right_motor = Motor(12,23)

#setting up Robot from previous pins
robot = Robot(left = left_motor, right = right_motor)
    
def send_command(command):
	print(command)
	s.write(command.encode("UTF8"))

def read_track_positions():
	while True:
		if s.in_waiting:
			data = s.readline().decode().strip()
			process_data(data)

def process_data(data):
	if data.startswith("TR"):
		right_position = int(data[3:])
		print(f"Right Track Position: {right_position}")
	elif data.startswith("TL"):
		left_position = int(data[3:])
		print(f"Left Track Position: {left_position}")
	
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

def control_loop():
	while True:
		send_command("TL")
		send_command("TR")
		
		left_speed = 0.5
		right_speed = 0.5
		
		control_motors(left_speed, right_speed)
		
		time.sleep(2)
		

control_loop()
read_track_positions()

	
	
