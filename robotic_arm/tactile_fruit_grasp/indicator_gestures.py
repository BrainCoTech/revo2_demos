import time
from robotic_arm_package.robotic_arm import *
from motion import ArmHand
import threading

class Robot:
    def __init__(self):
        self.left_arm_hand = None
        self.right_arm_hand = None
        self.robot_init()
    def robot_init(self):
        # self.left_arm_hand = ArmHand('Left')
        self.right_arm_hand = ArmHand('Right')
    def show_indicator_gestures(self):
        # self.right_arm_hand.finger_led4()
        self.right_arm_hand.finger_led1()
        # self.right_arm_hand.finger_led1()
        # self.right_arm_hand.finger_led1()
        # self.right_arm_hand.finger_led1()
        # self.right_arm_hand.finger_led1()
        # self.right_arm_hand.finger_led1()
        # self.right_arm_hand.finger_led1()
        # input("111")
        # self.right_arm_hand.led0()
        # # time.sleep(4)
        # self.right_arm_hand.led1()
        # input("111")
        self.right_arm_hand.led2()
        # input("111")
        self.right_arm_hand.finger_led2()
        # self.right_arm_hand.finger_led2()
        # self.right_arm_hand.finger_led2()
        # self.right_arm_hand.finger_led2()
        # self.right_arm_hand.finger_led2()
        # self.right_arm_hand.finger_led2()
        # self.right_arm_hand.finger_led2()
        # input("111")
        self.right_arm_hand.led3()
        # input("111")
        self.right_arm_hand.finger_led3()
        # self.right_arm_hand.finger_led3()
        # self.right_arm_hand.finger_led3()
        # self.right_arm_hand.finger_led3()
        # self.right_arm_hand.finger_led3()
        # self.right_arm_hand.finger_led3()
        # self.right_arm_hand.finger_led3()
        # input("111")
        self.right_arm_hand.led4()
        time.sleep(4)
        # input("111")
        self.right_arm_hand.led3()
        # input("111")
        # input("111")
        self.right_arm_hand.finger_led1()
        # self.right_arm_hand.finger_led1()
        # self.right_arm_hand.finger_led1()
        # self.right_arm_hand.finger_led1()
        # self.right_arm_hand.finger_led1()
        # self.right_arm_hand.finger_led1()
        # self.right_arm_hand.finger_led1()
        self.right_arm_hand.led5()
        # input("111")
        # self.right_arm_hand.finger_led4()
        self.right_arm_hand.led0()
        time.sleep(4)
        # self.right_arm_hand.led1()
        
        
if __name__ == "__main__":
    robot = Robot()
    while True:
        robot.show_indicator_gestures()
