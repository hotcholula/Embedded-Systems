import RPi.GPIO as GPIO
import time

# Set up GPIO
GPIO.setmode(GPIO.BCM)
MAGNET_PIN = 5  # Connect the negative lead of the electromagnet here

GPIO.setup(MAGNET_PIN, GPIO.OUT)

# Function to turn on the electromagnet
def activate_electromagnet():
    GPIO.output(MAGNET_PIN, GPIO.LOW)  # Complete the circuit to 5V
    print("Electromagnet activated")

# Function to turn off the electromagnet
def deactivate_electromagnet():
    GPIO.output(MAGNET_PIN, GPIO.HIGH)  # Break the circuit
    print("Electromagnet deactivated")

while True:
    activate_electromagnet()
    time.sleep(15)  # Keep electromagnet on for 2 seconds
    deactivate_electromagnet()
    GPIO.cleanup()
    print("GPIO cleaned up.")
