import RPi.GPIO as GPIO

# Pin numbers
pin_13 = 13
pin_19 = 19

# Setup
GPIO.setmode(GPIO.BCM)  # Use BCM numbering
GPIO.setup(pin_13, GPIO.OUT)  # Set pin 13 as output
GPIO.setup(pin_19, GPIO.OUT)  # Set pin 19 as output

# Set both pins HIGH
GPIO.output(pin_13, GPIO.LOW)
GPIO.output(pin_19, GPIO.LOW)

print("GPIO 13 and 19 are set to HIGH.")

# Clean up when done (optional, usually at the end of a longer script)
#GPIO.cleanup()
