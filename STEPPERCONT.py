#Only here to control the stepper motor

import time
import RPi.GPIO as GPIO
import serial
GPIO.setmode(GPIO.BCM)

IN1 = 12
IN2 = 16
IN3 = 20
IN4 = 21

port = "/dev/ttyACM0"
BAUD = 115200
s = serial.Serial(port, BAUD, timeout=4)
s.parity = serial.PARITY_NONE
s.databits = serial.EIGHTBITS
s.stopbits = serial.STOPBITS_ONE

GPIO.setmode(GPIO.BCM)
GPIO.setup(IN1, GPIO.OUT)
GPIO.setup(IN2, GPIO.OUT)
GPIO.setup(IN3, GPIO.OUT)
GPIO.setup(IN4, GPIO.OUT)

halfstep_seq = [
    [1, 0, 0, 0],
    [1, 1, 0, 0],
    [0, 1, 0, 0],
    [0, 1, 1, 0],
    [0, 0, 1, 0],
    [0, 0, 1, 1],
    [0, 0, 0, 1],
    [1, 0, 0, 1]
]

def rotate_stepper(duration, counter_clockwise):
    start_time = time.time()
    sequence = halfstep_seq if counter_clockwise else halfstep_seq[::-1]
    
    while time.time() - start_time < duration:
        for step in sequence:
            GPIO.output(IN1, step[0])
            GPIO.output(IN2, step[1])
            GPIO.output(IN3, step[2])
            GPIO.output(IN4, step[3])
            time.sleep(0.001) 

try:
	rotate_stepper(14.55, True)

finally:
	GPIO.cleanup()

