import time
import RPi.GPIO as GPIO

# GPIO Pins for the stepper motor connected to the ULN2003 driver
IN1 = 12
IN2 = 16
IN3 = 20
IN4 = 21

# Setup GPIO
GPIO.setmode(GPIO.BCM)
GPIO.setup(IN1, GPIO.OUT)
GPIO.setup(IN2, GPIO.OUT)
GPIO.setup(IN3, GPIO.OUT)
GPIO.setup(IN4, GPIO.OUT)

# Define the basic half-step sequence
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

def rotate_motor(clockwise=True):
    """Simple function to rotate the motor forward or backward."""
    sequence = halfstep_seq if clockwise else halfstep_seq[::-1]
    for _ in range(512):  # Adjust number of steps as needed
        for step in sequence:
            GPIO.output(IN1, step[0])
            GPIO.output(IN2, step[1])
            GPIO.output(IN3, step[2])
            GPIO.output(IN4, step[3])
            time.sleep(0.001)  # Delay between steps

try:
    print("Rotating clockwise...")
    rotate_motor(clockwise=True)  # Rotate forward
    time.sleep(1)

    print("Rotating counterclockwise...")
    rotate_motor(clockwise=False)  # Rotate backward
    time.sleep(1)

finally:
    GPIO.cleanup()
    print("GPIO cleaned up.")
