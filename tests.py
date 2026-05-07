from time import sleep
from shooter_class import shooter
from constants import shooter_constansts

shoter = shooter(specs = shooter_constansts)
try:
    shoter.arm()
    #assign coords:
    pitch_pos = 20
    yaw_pos = 20
    rad = 30
    shooter_state = 0


    #shooting logic:
    if abs(yaw_pos) < rad and abs(pitch_pos) < rad and shooter_state == 0:
            print("on")
            shooter_state = shoter.shoot(0.5)
            print(shooter_state)
    elif abs(yaw_pos) > rad or abs(pitch_pos) > rad and shooter_state == 1:
            print("off")
            shooter_state = shoter.off()
    while True:
        sleep(1)
except:
   print("error accured, turning off")
finally:
    shoter.off()
    shoter.fin()