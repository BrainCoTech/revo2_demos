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
        self.left_arm_hand = ArmHand('Left')
        # self.right_arm_hand = ArmHand('Right')
    def text(self):
        # self.left_arm_hand.text15()
        # print("1")
        # self.left_arm_hand.finger_text1()
        # self.left_arm_hand.text1()
        # print("2")
        # self.left_arm_hand.text15()
        # self.left_arm_hand.text2()
        # # self.left_arm_hand.text3()
        # self.right_arm_hand.enable_turbo_mode()
        # input("111")



        # self.left_arm_hand.finger_text1()
        # # self.left_arm_hand.text1()
        # # input("222")
        # # self.right_arm_hand.text1()
        # input("222")
        # self.left_arm_hand.text2()
        # # input("222")
        # # self.right_arm_hand.text1()
        # input("222")
        # self.left_arm_hand.text3()
        # input("222")
        # self.left_arm_hand.finger_text2()
        # input("222")
        # self.left_arm_hand.text4()
        # input("222")
        # self.left_arm_hand.text5()
        # input("222")
        # self.left_arm_hand.text6()
        # input("222")
        # self.left_arm_hand.finger_text1()


        self.left_arm_hand.finger_text1()
        input("222")
        self.left_arm_hand.text11()
        # input("222")
        # self.right_arm_hand.text1()
        input("222")
        self.left_arm_hand.text22()
        input("222")
        self.left_arm_hand.finger_text2()
        # self.right_arm_hand.text1()
        input("222")
        self.left_arm_hand.text33()
        input("222")
        self.left_arm_hand.text44()
        input("222")
        self.left_arm_hand.text55()
        input("222")
        self.left_arm_hand.text66()
        input("222")
        self.left_arm_hand.finger_text1()



        # self.left_arm_hand.finger_text3()
        # input("222")
        # self.left_arm_hand.text111()
        # # input("222")
        # # self.right_arm_hand.text1()
        # input("222")
        # self.left_arm_hand.text222()
        # input("222")
        # self.left_arm_hand.text333()

if __name__ == "__main__":
    robot = Robot()
    robot.text()
