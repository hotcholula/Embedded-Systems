# Thomas Pisano ultra sonic sensor code made for 1 sensor now but can be expanded easily 
import RPi.GPIO as GPIO
import time

# GPIO setup
GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)

# trigger and echo when we make multiple we need multiple of these 
TRIG_PIN_0 = 23
ECHO_PIN_0 = 24

TRIG_PIN_1 = 4
ECHO_PIN_1 = 18

GPIO.setup(TRIG_PIN_0, GPIO.OUT)
GPIO.setup(ECHO_PIN_0, GPIO.IN)

GPIO.setup(TRIG_PIN_1, GPIO.OUT)
GPIO.setup(ECHO_PIN_1, GPIO.IN)

# Set the trigger pin to low
def get_distance(trig_pin, echo_pin):
    # Send a pulse to the trigger pin this keeps a tx for our sensors to read 
    GPIO.output(trig_pin, False)
    time.sleep(0.1)

    # Send a pulse to the trigger pin
    GPIO.output(trig_pin, True)
    time.sleep(0.00001)
    GPIO.output(trig_pin, False)

   # echo pin high 
    while GPIO.input(echo_pin) == 0:
        pulse_start = time.time()
    # echo pin low 
    while GPIO.input(echo_pin) == 1:
        pulse_end = time.time()

   # I got this idea from the internet here #################
	# Speed of sound is 34300 cm/s, so distance is (pulse_duration * speed_of_sound) / 2
    pulse_duration = pulse_end - pulse_start
    distance = pulse_duration * 17150  # Speed of sound divide by 2 for round trip
    
    return distance

# Main loop to print the distance
try:
    while True:
        dist0 = get_distance(TRIG_PIN_0, ECHO_PIN_0)
        dist1 = get_distance(TRIG_PIN_1, ECHO_PIN_1)
        
        print(f"Distance 0: {dist0:.2f} cm")
        print(f"Distance 1: {dist1:.2f} cm")
        
        time.sleep(1)

except KeyboardInterrupt: # control c  to killll code 
    print("Measurement stopped by user")
    GPIO.cleanup()

