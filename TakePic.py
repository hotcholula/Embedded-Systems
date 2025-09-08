import time
import RPi.GPIO as GPIO
from gpiozero import Motor
import math
import cv2
import numpy as np
import serial
from picamera2 import Picamera2
import libcamera

# PiCamera setup
picam = Picamera2()
picam.configure(picam.create_preview_configuration(main={"size": (640, 480)}))
picam.start()

time.sleep(1)

image = picam.capture_array()
cv2.imwrite('captured_HSV.jpg', image)
image_RGB = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
#hsv_image = cv2.cvtColor(image_RGB, cv2.COLOR_RGB2HSV)
roi = cv2.selectROI("Select Region", image_RGB)

cropped_image = image_RGB[int(roi[1]):int(roi[1] + roi[3]), int(roi[0]): int(roi[0] + roi[2])]

#cropped_hsv = cv2.cvtColor(cropped_image, cv2.COLOR_RGB2HSV)

average_hsv = np.mean(cropped_image, axis = (0,1))

print(f"Average HSV Value: {average_hsv}")

cv2.imshow("Captured Image", image_RGB)

#cv2.imshow("Selected Color (HSV)", cropped_hsv)

cv2.waitKey(0)
cv2.destroyAllWindows()
