import time
import RPi.GPIO as GPIO
import serial
GPIO.setmode(GPIO.BCM)

port = "/dev/ttyACM0"
BAUD = 115200
s = serial.Serial(port, BAUD, timeout=4)
s.parity = serial.PARITY_NONE
s.databits = serial.EIGHTBITS
s.stopbits = serial.STOPBITS_ONE

def Servo2(angle):
    #print(f"Servo2 angle: {angle}")
    command = f"S2:{angle}\n"
    #print(command)
    s.write(command.encode("UTF8"))
    #time.sleep(0.05)
    
    

while True:
	Servo2(90)
	time.sleep(1)
	#Servo2(0)
