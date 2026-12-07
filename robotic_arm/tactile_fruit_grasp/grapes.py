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
    def grapes(self):
        self.right_arm_hand.grapes1()
        # self.left_arm_hand.grapes2()
        # self.left_arm_hand.grapes3()
        # self.left_arm_hand.grapes4()

        
if __name__ == "__main__":
    robot = Robot()
    robot.grapes()
