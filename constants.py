#system constants:


#yaw axis constansts:
yaw_constants= {
    # pin location:
    "step_pin" : 3,
    "dir_pin" : 2,
    "switch_pin": 4,

    # pysical propraties:
    "stps_per_rev" : 200,
    "microstepping" : 8,
    "top_limit" : 1780
}

#pitch axis constansts:
pitch_constants = {
    # pin location:
    "step_pin" : 15,
    "dir_pin" : 14,
    "switch_pin": 18,

    # pysical propraties:
    "stps_per_rev" : 200,
    "microstepping" : 8,
    "top_limit" : 1636
}


shooter_constansts = {
    #writing format
    #if dc motor  ->dc_name =  (pin, 0-active low/ 1-active high)
    #if bldc motor ->bldc_name = (pin, nim val, max val)
    "bldc_flywheel1": (12, 1000, 2000),
    "bldc_flywheel2": (13, 1500, 2000),
    "bldc_blower": (19, 1000, 2000),
    "dc_spindexer": (17, 1)

}