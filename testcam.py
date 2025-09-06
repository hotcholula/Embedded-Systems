from picamera2 import Picamera2
from PIL import Image
import numpy as np
import time
from datetime import datetime
import argparse

# Create a Picamera2 object
picam2 = Picamera2()

# Configure the camera for a preview and capture
# You can adjust the resolution as needed
camera_config = picam2.create_still_configuration(main={"size": (1920, 1080)})
picam2.configure(camera_config)

# CLI args to control capture behavior
parser = argparse.ArgumentParser(description="Capture one or more still images without overwriting files.")
parser.add_argument("--count", type=int, default=1, help="Number of photos to take")
parser.add_argument("--interval", type=float, default=0.5, help="Seconds between photos")
parser.add_argument("--prefix", type=str, default="my_picture2", help="Filename prefix")
args, _ = parser.parse_known_args()

# Start the camera (and optionally a preview)
# If you want a preview window, uncomment the line below:
# from picamera2 import Preview
# picam2.start_preview(Preview.QTGL)
picam2.start()

# Wait for the camera to initialize (adjust as needed)
time.sleep(2)

for n in range(args.count):
    # Create a unique timestamped filename
    ts = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    base_name = f"{args.prefix}_{ts}"

    # Capture the image to file
    out_path = f"{base_name}.jpg"
    picam2.capture_file(out_path)

    # Also capture the array for basic manipulation and save a variant
    image_array = picam2.capture_array()
    print(f"captured image array shape: {image_array.shape}")

    # Example: draw a small vertical line and print sample pixels
    for i in range(200, 230):
        print(image_array[i, 20, 0])
        image_array[i, 200] = [0, 0, 0]

    img = Image.fromarray(image_array)
    edited_out_path = f"{base_name}_b.jpg"
    img.save(edited_out_path)

    print(f"Saved: {out_path} and {edited_out_path}")

    # Pause between shots if taking multiple
    if n < args.count - 1:
        time.sleep(args.interval)

# Stop the camera
picam2.stop()

print("Done capturing.")
