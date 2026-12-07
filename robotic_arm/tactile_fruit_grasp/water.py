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
    def water(self):

        self.right_arm_hand.set_release_pose()
        self.right_arm_hand.water()
        self.right_arm_hand.water1()
        input("111")
        self.right_arm_hand.finger_water()
        self.right_arm_hand.water2()
        time.sleep(3)
        self.right_arm_hand.water3()
        input("111")
        self.right_arm_hand.finger_water2()
        self.right_arm_hand.water()

if __name__ == "__main__":
    robot = Robot()
    robot.water()
