# test code for the pin output pin 5 and 6

import RPi.GPIO as GPIO
import time

GPIO.setmode(GPIO.BOARD)

GPIO.setwarnings(False)
GPIO.setup(5,GPIO.OUT)
#GPIO.setup(6,GPIO.OUT)

while True:
	GPIO.output(5,True)
	#GPIO.output(6,True)

'''
GPIO.setup(5,GPIO.OUT)
GPIO.setup(6,GPIO.OUT)

GPIO.output(5,GPIO.HIGH)
GPIO.output(6,GPIO.HIGH)

time.sleep(50)

GPIO.cleanup()
'''
