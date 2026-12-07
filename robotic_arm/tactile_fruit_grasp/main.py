import time
from robotic_arm_package.robotic_arm import *
from motion import ArmHand


class Robot:
    def __init__(self):
        self.left_arm_hand = None
        self.right_arm_hand = None
        self.robot_init()
    def robot_init(self):
        self.right_arm_hand = ArmHand('Right')
        # self.left_arm_hand = ArmHand('Left')

    def gesture(self):
        self.right_arm_hand.stop_all_fingers()
        # print(self.right_arm_hand.get_tactile_feedback())

if __name__ == "__main__":
    robot = Robot()
    # robot.handshake()
    robot.gesture()
