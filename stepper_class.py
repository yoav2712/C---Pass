from gpiozero import DigitalOutputDevice, Button
from time import sleep
import math


"""
obj: create a generalized class for operatin and easelly contorlling and calibrating steppers
"""

class stepper:
    def __init__(self, specs):

        self.stp = DigitalOutputDevice(specs.get("step_pin"))
        self.dr = DigitalOutputDevice(specs.get("dir_pin"))
        self.sw = Button(specs.get("switch_pin"))

        self.microstepping = specs.get("microstepping")
        self.stps_per_rev = specs.get("stps_per_rev")
        self.top_limit = specs.get("top_limit")
        self.pos = 0
            
    def find_top(self):
        #obj: find the top pos of an axis| prints final pos in terminal
        print("top limit calibration:")
        while True:
            signal = input("move up(+ key) down(- key) or confirm(press ok): ")
            if signal == "+":
                self.move(100,20)
            elif signal == "-":
                self.move(-100,20)
            elif signal.lower() == "ok":
                break
    
        print(self.pos)  
        self.move(-self.pos / 2, 150)

    def cali(self):
        #obj: get the axis to the lowest pos, and sets 0
        self.move(-10000,1)
    
    def get_pos(self):
        #obj: returns the current pos of the axis
        print("current pos is", self.pos)
        return self.pos

    def t_curve(self, steps, top_speed, accel):
        """
        obj: move x steps without skipping (t_curve motion generator)

        inputs: steps to move, top_speed(RPS, positive), acceleration(RPS^2, positive)
        output: moves the motor, does not stop until target is reached
        """

        #boundry hangling: 
        print(self.pos)
        if self.pos + steps >= self.top_limit:
            steps = self.top_limit - self.pos
            print(steps, self.pos)
        elif self.pos + steps < 0:
            steps =  - self.pos
        #set direction:
        self.dr.on() if steps < 0 else self.dr.off()
        st_dr = steps
        steps = abs(steps)

        #step allocation:
        acs = int((top_speed ** 2 / (accel*2)) * (self.stps_per_rev * self.microstepping))
        print(acs)
        if acs >= steps / 2:
            acs = int(steps / 2 if steps % 2 == 0 else (steps - 1)/2)
        const = steps - 2*acs

        #motion planning(delay list):
        s_n = 1 / math.sqrt(self.stps_per_rev * self.microstepping * accel)
        d_lst = [s_n]
        for i in range(acs - 1):
            d_n = (math.sqrt(s_n**2 + 4/(self.stps_per_rev * self.microstepping * accel)) - s_n) / 4
            d_lst += [d_n]
            s_n += d_n

        if const == 1:
            if steps == 1:
                const_d = 60 / (2 * self.microstepping * self.stps_per_rev * 20) 
            else:
                const_d = d_lst[-1]
        else:
            const_d = 1 / (self.stps_per_rev * self.microstepping * top_speed)
        d_lst  = d_lst + [const_d] * const + d_lst[::-1]
        #print(d_lst)
        
        #executing:
        for delay in d_lst: 
            #position handling:
            self.pos  +=  1 if st_dr > 0 else - 1
            if self.sw.is_pressed and self.pos + st_dr < 0:
                self.pos = 0
            
            #movement handling:
            self.stp.on()
            sleep(delay)
            self.stp.off()
            sleep(delay)
        print(self.pos)

    def move(self, steps, speed):
        #set direction:
        delay = 1 / (2 * self.microstepping * self.stps_per_rev * speed) 
        self.dr.on() if steps < 0 else self.dr.off()

        for _ in range(int(abs(steps))):
            #position handling:
            if self.pos == self.top_limit and self.pos + steps > self.top_limit:
                print("top reached")
                break
            elif self.sw.is_pressed and self.pos + steps < 0:
                self.pos = 0
                print("bottom reached")
                break
            self.pos  = self.pos + 1 if steps > 0 else self.pos - 1

            #movement handling:
            self.stp.on()
            sleep(delay)
            self.stp.off()
            sleep(delay)

    def n_move(self, steps, speed, q):
        #set direction:
        delay = 1 / (2 * self.microstepping * self.stps_per_rev * speed) 
        self.dr.on() if steps < 0 else self.dr.off()

        for _ in range(int(abs(steps))):
            #position handling:
            if not q.empty():
                break
            elif self.pos == self.top_limit and self.pos + steps > self.top_limit:
                #print("top reached")
                break
            elif self.sw.is_pressed and self.pos + steps < 0:
                self.pos = 0
                #print("bottom reached")
                break
            self.pos  = self.pos + 1 if steps > 0 else self.pos - 1

            #movement handling:
            self.stp.on()
            sleep(delay)
            self.stp.off()
            sleep(delay)



        
