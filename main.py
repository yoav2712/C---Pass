import threading
from multiprocessing import Process, Queue
from face_tracker import FaceTracker
from constants import pitch_constants, yaw_constants, shooter_constansts
from shooter_class import shooter
from stepper_class import stepper

def vision(q):
    tr = FaceTracker(index = 0)
    q.get()
    try:
        while True:
            frame = tr.get_face_coords()
            #if frame[0] != None:
            q.put(frame, block = False)
            #print(frame)
    except:
        print("vision disabled")
  


def motor_control(specs_pitch, specs_yaw, specs_shooter, kp_pitch, kp_yaw, corr_rad, shooting_rad, shooting_force, q):
    #instance creation:
    pitch = stepper(specs = specs_pitch)
    yaw = stepper(specs = specs_yaw)
    shoter = shooter(specs = specs_shooter)

    #calibration & arming:
    pitch.cali()
    yaw.cali()
    pitch.move(specs_pitch["top_limit"]/2, 1)
    yaw.move(specs_yaw["top_limit"]/2, 1)
    shoter.arm()
    q.put("armed & ready")

    #motion planning helper:
    def axis_move(axis,kp,coord, corr):
        step = corr * -1000 if coord > 0 else corr * 1000
        speed =max(kp * abs(coord) , 0.2)
        return threading.Thread(target  = axis.n_move, args = (step, speed, q))
    coord = None
    shooter_state = 0
    #main loop:
    try:
        while True:
            #flush old data
            while not q.empty():
                coord = q.get()
            
            #move motors & shoot:
            pitch_move, yaw_move = None, None
            if coord != None:
                #check if detected
                if coord[0] == None:
                    shooter_state = shoter.off()
                    continue
                
                #assign coords:
                pitch_pos = coord[1]
                yaw_pos = coord[0]

                #shooting logic:
                if abs(yaw_pos) < shooting_rad and abs(pitch_pos) < shooting_rad and shooter_state == 0:
                    shooter_state = shoter.shoot(shooting_force)
                elif abs(yaw_pos) > shooting_rad or abs(pitch_pos) > shooting_rad and shooter_state == 1:
                    shooter_state = shoter.off()
                
                #plan motion:
                if  abs(pitch_pos) > corr_rad:
                    pitch_move = axis_move(pitch, kp_pitch, pitch_pos, -1)
                if  abs(yaw_pos) > corr_rad:
                    yaw_move = axis_move(yaw, kp_yaw, yaw_pos, 1)      

                #activate which movments are relvent:
                if pitch_move:
                    pitch_move.start()
                if yaw_move:
                    yaw_move.start()
                if pitch_move:
                    pitch_move.join()
                if yaw_move:
                    yaw_move.join()    
    except :
        print('motor disabled')
    finally:
        if pitch_move:
            pitch_move.join()
        if yaw_move:
            yaw_move.join()  
        shoter.off()
        shoter.fin()
 
       
if __name__  == "__main__":
    queue = Queue(maxsize  = 200)
    p1 = Process(target = motor_control, args = (pitch_constants,yaw_constants,shooter_constansts,0.025,0.01,10,45,0.5,queue))
    p2 = Process(target = vision, args = (queue,))
    p1.start()
    p2.start()
    
    try:
        p1.join()
        p2.join()
    except:
        print("exiting")
    finally:
        p1.terminate()
        p2.terminate()
        p1.join()
        p2.join()

