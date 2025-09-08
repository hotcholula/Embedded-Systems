import RPi.GPIO as GPIO
from time import sleep

# Pin numbers
pin_13 = 13
pin_19 = 19

# Setup
GPIO.setmode(GPIO.BCM)  # Use BCM numbering
GPIO.setup(pin_13, GPIO.OUT)  # Set pin 13 as output
GPIO.setup(pin_19, GPIO.OUT)  # Set pin 19 as output

while True:
# Set both pins HIGH
	# search 
	GPIO.output(pin_13, GPIO.LOW)
	GPIO.output(pin_19, GPIO.LOW)
	print("SEARCH GPIO 13 and 19 are set to HIGH.")
	sleep(10)
	
	# center 
	GPIO.output(pin_13, GPIO.HIGH)
	GPIO.output(pin_19, GPIO.HIGH)
	print("CENTER GPIO 13 and 19 are set to LOW.")
	sleep(10)
	
	# right 
	GPIO.output(pin_13, GPIO.HIGH)
	GPIO.output(pin_19, GPIO.LOW)
	print(" RIGHT 19 high 13 LOW.")
	sleep(10)
	
	# left 
	GPIO.output(pin_13, GPIO.LOW)
	GPIO.output(pin_19, GPIO.HIGH)
	sleep(10)
	print(" LEFT 19 LOW 13 HIGH")

	# right 
	GPIO.output(pin_13, GPIO.HIGH)
	GPIO.output(pin_19, GPIO.LOW)
	print(" RIGHT 19 high 13 LOW.")
	sleep(10)
	
	# left 
	GPIO.output(pin_13, GPIO.LOW)
	GPIO.output(pin_19, GPIO.HIGH)
	sleep(10)
	print(" LEFT 19 LOW 13 HIGH")
	
	# center 
	GPIO.output(pin_13, GPIO.HIGH)
	GPIO.output(pin_19, GPIO.HIGH)
	print("CENTER GPIO 13 and 19 are set to LOW.")
	sleep(10)
