from picamera2 import Picamera2
from PIL import Image
import numpy as np
import time
from datetime import datetime
import argparse

def pbox(ia,x,y,d):
    ix=int(x-(d/2))
    iy=int(y-(d/2))
    # top and bottom line
    for i in range(ix,x+d):
        ia[iy,i]=[0,0,0]
        ia[y+d,i]=[0,0,0]
    for j in range(iy,y+d):
        ia[j,ix]=[0,0,0]
        ia[j,x+d]=[0,0,0]
       
    return ia

# CLI args
parser = argparse.ArgumentParser(description="Capture and annotate images without overwriting.")
parser.add_argument("--count", type=int, default=1, help="Number of photos")
parser.add_argument("--interval", type=float, default=0.5, help="Seconds between photos")
parser.add_argument("--prefix", type=str, default="my_picture3", help="Filename prefix")
args, _ = parser.parse_known_args()

# Create a Picamera2 object
picam2 = Picamera2()

# Configure the camera for a preview and capture
camera_config = picam2.create_still_configuration(main={"size": (1920, 1080)})
picam2.configure(camera_config)

# Start the camera (and optionally a preview)
# from picamera2 import Preview
# picam2.start_preview(Preview.QTGL)
picam2.start()

# Wait for the camera to initialize (adjust as needed)
time.sleep(2)

for n in range(args.count):
    ts = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    base_name = f"{args.prefix}_{ts}"

    # Capture the image and save it
    raw_path = f"{base_name}.jpg"
    picam2.capture_file(raw_path)

    image_array = picam2.capture_array()
    print(f"captured image array shape: {image_array.shape}")

    a, b = 200, 200
    c, d = 50, 90
    for i in range(0, d):
        for j in range(0, c):
            image_array[i + a, j + b] = [0, 0, 0]
            image_array[i + a, j + b + c] = [255, 0, 0]
            image_array[i + a, j + b + 2 * c] = [0, 255, 0]
            image_array[i + a, j + b + 3 * c] = [0, 0, 255]
            image_array[i + a, j + b + 4 * c] = [255, 255, 0]

    image_array = pbox(image_array, 400, 800, 100)

    img = Image.fromarray(image_array)
    edited_path = f"{base_name}_b.jpg"
    img.save(edited_path)

    print(f"Saved: {raw_path} and {edited_path}")

    if n < args.count - 1:
        time.sleep(args.interval)

picam2.stop()
print("Done capturing and annotating.")
