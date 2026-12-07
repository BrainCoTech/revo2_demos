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
    def scan_barcode(self):
        # self.right_arm_hand.set_release_pose()
        self.right_arm_hand.set_release_pose()
        self.right_arm_hand.scan_barcode1()
        # self.right_arm_hand.scan_barcode3()
        # self.right_arm_hand.scan_barcode2()
        input("Confirm the workspace is clear and press Enter to continue: ")
        self.right_arm_hand.finger_scan_barcode()
        input("Confirm the workspace is clear and press Enter to continue: ")
        self.right_arm_hand.scan_barcode2()
        self.right_arm_hand.finger_scan_barcode1()
        while True:
            self.right_arm_hand.scan_barcode2()
            self.right_arm_hand.finger_scan_barcode1()
            time.sleep(1)
            self.right_arm_hand.finger_scan_barcode()
            self.right_arm_hand.scan_barcode3()
            self.right_arm_hand.finger_scan_barcode1()
            time.sleep(1)
            self.right_arm_hand.finger_scan_barcode()
            self.right_arm_hand.scan_barcode4()
            self.right_arm_hand.finger_scan_barcode1()
            time.sleep(1)
            self.right_arm_hand.finger_scan_barcode()
        # self.right_arm_hand.scan_barcode2()
        # self.right_arm_hand.scan_barcode3()

    def rotate_after_gripping(self):
        # self.right_arm_hand.set_release_pose()
        # self.right_arm_hand.set_release_pose()
        self.right_arm_hand.clash1111()
        input("Confirm the workspace is clear and press Enter to continue: ")
        self.right_arm_hand.clash2222()
        self.right_arm_hand.xuan()
        # self.right_arm_hand.scan_barcode3()
        # self.right_arm_hand.scan_barcode2()
        # input("Confirm the workspace is clear and press Enter to continue: ")
        # self.right_arm_hand.finger_close()
        # input("Confirm the workspace is clear and press Enter to continue: ")
        # self.right_arm_hand.scan_barcode2()
        # self.right_arm_hand.finger_scan_barcode1()
        # while True:
        #     self.right_arm_hand.scan_barcode2()
        #     self.right_arm_hand.finger_scan_barcode1()
        #     time.sleep(1)
        #     self.right_arm_hand.finger_scan_barcode()
        #     self.right_arm_hand.scan_barcode3()
        #     self.right_arm_hand.finger_scan_barcode1()
        #     time.sleep(1)
        #     self.right_arm_hand.finger_scan_barcode()
        #     self.right_arm_hand.scan_barcode4()
        #     self.right_arm_hand.finger_scan_barcode1()
        #     time.sleep(1)
        #     self.right_arm_hand.finger_scan_barcode()
        # self.right_arm_hand.scan_barcode2()
        # self.right_arm_hand.scan_barcode3()

    def scan_with_both_arms(self):

        thread_left_move_initial = threading.Thread(target=lambda: self.left_arm_hand.set_release_pose())
        thread_left_move_initial.start()
        thread_right_move_initial = threading.Thread(target=lambda: self.right_arm_hand.set_release_pose())
        thread_right_move_initial.start()
        thread_left_move_initial.join()
        thread_right_move_initial.join()

        # thread_left_move_initial = threading.Thread(target=lambda: self.left_arm_hand.scan_barcode1())
        # thread_left_move_initial.start()
        # thread_right_move_initial = threading.Thread(target=lambda: self.right_arm_hand.scan_barcode1())
        # thread_right_move_initial.start()
        # thread_left_move_initial.join()
        # thread_right_move_initial.join()

        thread_left_move_initial = threading.Thread(target=lambda: self.left_arm_hand.scan_barcode2())
        thread_left_move_initial.start()
        # thread_right_move_initial = threading.Thread(target=lambda: self.right_arm_hand.scan_barcode2())
        # thread_right_move_initial.start()
        thread_left_move_initial.join()
        # thread_right_move_initial.join()

        thread_left_move_initial = threading.Thread(target=lambda: self.left_arm_hand.scan_barcode3())
        thread_left_move_initial.start()
        thread_right_move_initial = threading.Thread(target=lambda: self.right_arm_hand.scan_barcode3())
        thread_right_move_initial.start()
        thread_left_move_initial.join()
        thread_right_move_initial.join()
        input("Confirm the workspace is clear and press Enter to continue: ")
        thread_left_move_initial = threading.Thread(target=lambda: self.left_arm_hand.finger_scan_barcode())
        thread_left_move_initial.start()
        thread_right_move_initial = threading.Thread(target=lambda: self.right_arm_hand.finger_scan_barcode1())
        thread_right_move_initial.start()
        thread_left_move_initial.join()
        thread_right_move_initial.join()


        thread_left_move_initial = threading.Thread(target=lambda: self.left_arm_hand.scan_barcode35())
        thread_left_move_initial.start()
        thread_right_move_initial = threading.Thread(target=lambda: self.right_arm_hand.scan_barcode35())
        thread_right_move_initial.start()
        thread_left_move_initial.join()
        thread_right_move_initial.join()
        self.left_arm_hand.finger_scan_barcode1()
        time.sleep(1)
        self.left_arm_hand.finger_scan_barcode()
        # self.right_arm_hand.scan_barcode4()

if __name__ == "__main__":
    robot = Robot()
    robot.scan_barcode()
