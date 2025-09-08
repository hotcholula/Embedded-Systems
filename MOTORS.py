from gpiozero import Motor

#right_motor = Motor(6,5) #  was 12 and 23
left_motor = Motor(13, 19) # was 27 and 17 



while True:
	left_motor.forward(0.8)


