from picamera2 import Picamera2
from PIL import Image
import numpy as np
import time

    # Create a Picamera2 object
picam2 = Picamera2()

    # Configure the camera for a preview and capture
    # You can adjust the resolution as needed
camera_config = picam2.create_still_configuration(main={"size": (1920, 1080)})
                                                                 
picam2.configure(camera_config)

    # Start the camera (and optionally a preview)
    # If you want a preview window, uncomment the line below:
    # from picamera2 import Preview
    # picam2.start_preview(Preview.QTGL)
picam2.start()

    # Wait for the camera to initialize (adjust as needed)
time.sleep(2)

    # Capture the image and save it
picam2.capture_file("my_picture2.jpg")

image_array = picam2.capture_array()

    # Stop the camera
picam2.stop()

print("Picture taken and saved as my_picture.jpg")

print(f"caputred image array shape:{image_array.shape}")

for i in range (200,230):
    print(image_array[i,20,0])
    image_array[i,200]=[0,0,0]
img=Image.fromarray(image_array)
img.save("my_picture2b.jpg")

img2=Image.open("my_picture2.jpg")