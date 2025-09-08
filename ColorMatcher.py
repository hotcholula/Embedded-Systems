from picamera2 import Picamera2, Preview
from time import sleep
from PIL import Image
import numpy as np
#import serial 
from gpiozero import Motor, Robot
import libcamera # Added tpflips the cam 

#Set up motors
left_motor = Motor(27,17)
right_motor = Motor(24,23)

#setting up picamera and Robot
robot = Robot(left = left_motor, right = right_motor)
picam = Picamera2()
picam.start_preview(Preview.QTGL)
previewConfig = picam.create_preview_configuration()
previewConfig["transform"] = libcamera.Transform(hflip=1, vflip=1)
stillConfig = picam.create_still_configuration()
stillConfig["transform"] = libcamera.Transform(hflip=1, vflip=1)
picam.configure(previewConfig)

#Begin camera initialization and motor initialization
picam = Picamera2()
camera_config = picam.create_preview_configuration()
picam.configure(camera_config)
left_motor = Motor(27,17) # mobile motors 
right_motor = Motor(24,23) # mobile motors 
robot = Robot(left = left_motor, right = right_motor) # intililiza 

previewConfig = picam.create_preview_configuration() # flip cam
previewConfig["transform"] = libcamera.Transform(hflip=1, vflip=1)
stillConfig = picam.create_still_configuration()
stillConfig["transform"] = libcamera.Transform(hflip=1, vflip=1)

#ser = serial.Serial('/dev/ttyUSB0',115200)

def GetPix():
    sleep(2)
    picam.capture_file('image.jpg')
    image = Image.open('image.jpg')
    return image
    
#untouched function, does what it's supposed to do perfectly
def COLOR(PictureArray):
    CRange=[[0,254],[0,254],[0,254]]    # max and min values for each of the three camera colors
    for i in range (PictureArray.shape[0]):
        for j in range (PictureArray.shape[1]):
            if PictureArray[i][j][0] > CRange[0][0]:
                CRange[0][0]=PictureArray[i][j][0]
            elif PictureArray[i][j][0] < CRange[0][1]:
                CRange[0][1]=PictureArray[i][j][0]
            if PictureArray[i][j][1] > CRange[1][0]:
                CRange[1][0]=PictureArray[i][j][1]
            elif PictureArray[i][j][1] < CRange[1][1]:
                CRange[1][1]=PictureArray[i][j][1]
            if PictureArray[i][j][2] > CRange[2][0]:
                CRange[2][0]=PictureArray[i][j][2]
            elif PictureArray[i][j][2] < CRange[2][1]:
                CRange[2][1]=PictureArray[i][j][2]
    return CRange

def ELIMINATE(PicArray,CR):
    for i in range (PicArray.shape[0]):
        for j in range (PicArray.shape[1]):
            if PicArray[i][j][0] < CR[0][0] and PicArray[i][j][1] > CR[0][1]:
                if PicArray[i][j][1] < CR[1][0] and PicArray[i][j][1] > CR[1][1]:
                    if PicArray[i][j][2] <CR[1][0] and PicArray[i][j][2] > CR[2][1]:
                        PicArray[i][j]=[254,254,254] # white max color vale 
    return PicArray
    


def center_camera(PicArray):
	#Accessing the original global variables so that it resets camera's position after it centers 
	global original_x, original_y
	#Gets the actual whitened coordinates
	white_coordinate = np.argwhere(PicArray == [254, 254, 254])
	
	if original_x is None or original_y is None:
		original_x = PicArray.shape[1] // 2
		original_y = PicArray.shape[0] // 2
		
	if white_coordinate.size > 0:
		center_x = np.mean(white_coordinate[:, 1])
		center_y = np.mean(white_coordinate[:, 0]) # was ; expected : -tp 
		offset_x = center_x - original_x
		offset_y = center_y - original_y
		
		if offset_x < 0: #Whitened area is to the left 
			ser.write(b'L')
			right_motor.forward() # if the white space is to the left, it needs to adjust by moving right
		elif offset_x > 0: #Whitened area is to the right (was _ expected : -tp)
			ser.write(b'R')
			left_motor.forward()
			
## I haven't done horizontal yet
	
	sleep(1)


def main():
	while True:
		image = GetPix()
		print('Image captured')
		user_color = input("enter color to find: " ).lower()
	
		if user_color == "green":
			target = Image.open("InitialGreen0.jpg")
		elif user_color == "red":
			target = Image.open("InitialRed0.jpg")
		elif user_color == "blue":
			target = Image.open("InitialBlue0.jpg")
		#Convert the desired image into a numpy array
		target_array = np.array(target)
		#Retrieves the actual color ranges of the picture
		CR = COLOR(target_array)
		image_arr = np.array(image)
		processed_image = ELIMINATE(image_arr, CR)
	
		#Save the whitened image
		whitened_image = Image.fromarray(processed_image)
		whitened_image.save('whitened_output.jpg')
	
		center_camera(processed_image)
	
	
	
	
