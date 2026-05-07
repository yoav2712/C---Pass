from time import sleep
import pigpio


class shooter:
    def __init__(self, specs):
        self.pi = pigpio.pi()
        self.specs = specs
        self.dc_len = 2
        self.bldc_len = 3

    def arm(self):
        #obj: arm all shooter motors
        print("arming pin...")
        for key, val in self.specs.items():
            if len(val) == self.dc_len:
                self.pi.set_mode(val[0],pigpio.OUTPUT)
                self.pi.write(val[0], 1 if val[1] == 0 else 0)
                print(key, "armed!")
            elif len(val) == self.bldc_len:
                self.pi.set_servo_pulsewidth(val[0], 0)
                sleep(1)
                self.pi.set_servo_pulsewidth(val[0], val[1])
                sleep(2)
                print(key, "armed!")
            else:
                print("could not arm", key, ",conf not valid")
    
    def shoot(self, precent = 1):
        #obj: activate all motors acording to precent(where 1 is 100%), return 1 to main
        for val in self.specs.values():
            if len(val) == self.dc_len:
                self.pi.write(val[0], val[1])
            elif len(val) == self.bldc_len:
                self.pi.set_servo_pulsewidth(val[0], val[1] + int((val[2] - val[1]) * precent))
        return 1
    
    def motor_test(motor_name, precent):
        motor = self.specs[motor_name]
        if len(val) == self.dc_len:
            self.pi.write(val[0], val[1])
        elif len(val) == self.bldc_len:
            self.pi.set_servo_pulsewidth(val[0], val[1] + ((val[2] - val[1]) * precent))


    def off(self):
        #obj: turn off all motors, return 0 to main
        for val in self.specs.values():
            if len(val) == self.dc_len:
                self.pi.write(val[0], 1 if val[1] == 0 else 0)
            elif len(val) == self.bldc_len:
                self.pi.set_servo_pulsewidth(val[0], val[1])
        return 0

    def fin(self):
        self.pi.stop()





