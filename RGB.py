from picamera2 import Picamera2, Preview
import numpy as np
from gpiozero import Motor, Robot
from time import sleep
import libcamera
from PIL import Image

picamera = Picamera2()
picamera.start_preview(Preview.QTGL)
previewConfig = picamera.create_preview_configuration()
stillConfig = picamera.create_still_configuration()
picamera.configure(previewConfig)
picamera.start()



"""def determine_color():
	while True:
		picamera.capture_file("color.jpg")
		image = Image.open("color.jpg")
		#Create an image array using numpy
		image_array = picamera.capture_array()
		image = Image.fromarray(image_array)
		rgb_image = image.convert("RGB")
		r, g, b = rgb_image.getpixel((100,100))
		if (r > b) and (r > g):
			print('This color is red')
			break
		elif (b > g) and (b > g):
			print('This color is blue')
			break
		elif(g > r) and (g > b):
			print('This color is green')
			break"""

"""def color_matched(color):
	#Accept user input
	if (userinput == "Green"):
		return green
	if(userinput == "Red"):
		return red
	if(userinput == "Blue"):
		return blue  """

#def color_matched(color, val):
#	if color == "red":

def find_color(r, g, b):
	color = np.NaN
	if (r > b) and (r > g) and (r > 160):
		print('This color is red')
		color = "r"
		return color
	elif (b > g) and (b > g) and (b > 170):
		print('This color is blue')
		color = "b"
		return color
	elif(g > r) and (g > b) and (g > 170):
		print('This color is green')
		color = "g"
		return color
	
		
	
color = input("Enter Color: \n")
x = True

while x:
	picamera.capture_file("color.jpg")
	image = Image.open("color.jpg")
	image_array = picamera.capture_array()
	image = Image.fromarray(image_array)
	rgb_image = image.convert("RGB")
	r, g, b = rgb_image.getpixel((100,100))
	print(f"Red = {r}, Green = {g}, Blue={b}")
		
	if (color == 'r'):
		RGB = find_color(r, g, b)
		if (RGB == color):
			break
			
	if (color == 'b'):
		RGB = find_color(r, g, b)
		if (RGB == color):
			break
	
	if (color == 'g'):
		RGB = find_color(r, g, b)
		if (RGB == color):
			break


		

 
