import time
import RPi.GPIO as GPIO
import serial
GPIO.setmode(GPIO.BCM)


# GPIO Pins for the stepper motor connected to the ULN2003 driver
MAGNET_PIN = 5 
IN1 = 12
IN2 = 16
IN3 = 20
IN4 = 21

# Serial setup for communication with micro:bit (for the servo motor)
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
GPIO.setup(MAGNET_PIN, GPIO.OUT)

# Define the half-step sequence for the stepper motor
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


def Servo2(angle):
    #print(f"Servo2 angle: {angle}")
    command = f"S2:{angle}\n"
    #print(command)
    s.write(command.encode("UTF8"))
    #time.sleep(0.05)

def Servo3(target_angle,current_angle):  
    step = 2  
    while current_angle != target_angle:
        if current_angle < target_angle:
            current_angle += step
            if current_angle > target_angle:  
                current_angle = target_angle
        else:
            current_angle -= step
            if current_angle < target_angle:  
                current_angle = target_angle
        command = f"S3:{current_angle}\n"
        s.write(command.encode("UTF8"))
        time.sleep(0.05)  

def Servo4(angle):
    #print(f"Servo2 angle: {angle}")
    command = f"S4:{angle}\n"
    s.write(command.encode("UTF8"))
    #time.sleep(0.05)

def rotate_stepper(duration, counter_clockwise=True):
    start_time = time.time()
    sequence = halfstep_seq if counter_clockwise else halfstep_seq[::-1]
    
    while time.time() - start_time < duration:
        for step in sequence:
            GPIO.output(IN1, step[0])
            GPIO.output(IN2, step[1])
            GPIO.output(IN3, step[2])
            GPIO.output(IN4, step[3])
            time.sleep(0.001) 


def activate_electromagnet():
    GPIO.output(MAGNET_PIN, GPIO.HIGH)

    
def deactivate_electromagnet():
    GPIO.output(MAGNET_PIN, GPIO.LOW)


try:
    '''activate_electromagnet()
    rotate_stepper(duration=15.3, counter_clockwise=False)
    time.sleep(2)
    rotate_stepper(duration=15.3, counter_clockwise=True)
    Servo3(20,100) 
    rotate_stepper(duration=2, counter_clockwise=False) #2 seconds
    deactivate_electromagnet()
    rotate_stepper(duration=2, counter_clockwise=True)
    Servo3(100, 20)'''
    Servo2(20)
    time.sleep(1)
    Servo2(50)
    time.sleep(1)
    #Servo2(70)
    #time.sleep(1)
    #Servo2(80)
    #time.sleep(1)
    Servo2(95)
    time.sleep(5)
    Servo4(180)
    time.sleep(1)
    Servo4(65)
    time.sleep(2)
    Servo2(10)

finally:
    GPIO.cleanup()

