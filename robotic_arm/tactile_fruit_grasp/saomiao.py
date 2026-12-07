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
    def saomiao(self):
        # self.right_arm_hand.loose_ball()
        self.right_arm_hand.loose_ball()
        self.right_arm_hand.saomiao1()
        # self.right_arm_hand.saomiao3()
        # self.right_arm_hand.saomiao2()
        input("111")
        self.right_arm_hand.finger_saomiao()
        input("111")
        self.right_arm_hand.saomiao2()
        self.right_arm_hand.finger_saomiao1()
        while True:
            self.right_arm_hand.saomiao2()
            self.right_arm_hand.finger_saomiao1()
            time.sleep(1)
            self.right_arm_hand.finger_saomiao()
            self.right_arm_hand.saomiao3()
            self.right_arm_hand.finger_saomiao1()
            time.sleep(1)
            self.right_arm_hand.finger_saomiao()
            self.right_arm_hand.saomiao4()
            self.right_arm_hand.finger_saomiao1()
            time.sleep(1)
            self.right_arm_hand.finger_saomiao()
        # self.right_arm_hand.saomiao2()
        # self.right_arm_hand.saomiao3()

    def saomiao666(self):
        # self.right_arm_hand.loose_ball()
        # self.right_arm_hand.loose_ball()
        self.right_arm_hand.clash1111()
        input("111")
        self.right_arm_hand.clash2222()
        self.right_arm_hand.xuan()
        # self.right_arm_hand.saomiao3()
        # self.right_arm_hand.saomiao2()
        # input("111")
        # self.right_arm_hand.finger_close()
        # input("111")
        # self.right_arm_hand.saomiao2()
        # self.right_arm_hand.finger_saomiao1()
        # while True:
        #     self.right_arm_hand.saomiao2()
        #     self.right_arm_hand.finger_saomiao1()
        #     time.sleep(1)
        #     self.right_arm_hand.finger_saomiao()
        #     self.right_arm_hand.saomiao3()
        #     self.right_arm_hand.finger_saomiao1()
        #     time.sleep(1)
        #     self.right_arm_hand.finger_saomiao()
        #     self.right_arm_hand.saomiao4()
        #     self.right_arm_hand.finger_saomiao1()
        #     time.sleep(1)
        #     self.right_arm_hand.finger_saomiao()
        # self.right_arm_hand.saomiao2()
        # self.right_arm_hand.saomiao3()

    def saomiao2(self):

        thread_left_move_initial = threading.Thread(target=lambda: self.left_arm_hand.loose_ball())
        thread_left_move_initial.start()
        thread_right_move_initial = threading.Thread(target=lambda: self.right_arm_hand.loose_ball())
        thread_right_move_initial.start()
        thread_left_move_initial.join()
        thread_right_move_initial.join()

        # thread_left_move_initial = threading.Thread(target=lambda: self.left_arm_hand.saomiao1())
        # thread_left_move_initial.start()
        # thread_right_move_initial = threading.Thread(target=lambda: self.right_arm_hand.saomiao1())
        # thread_right_move_initial.start()
        # thread_left_move_initial.join()
        # thread_right_move_initial.join()

        thread_left_move_initial = threading.Thread(target=lambda: self.left_arm_hand.saomiao2())
        thread_left_move_initial.start()
        # thread_right_move_initial = threading.Thread(target=lambda: self.right_arm_hand.saomiao2())
        # thread_right_move_initial.start()
        thread_left_move_initial.join()
        # thread_right_move_initial.join()

        thread_left_move_initial = threading.Thread(target=lambda: self.left_arm_hand.saomiao3())
        thread_left_move_initial.start()
        thread_right_move_initial = threading.Thread(target=lambda: self.right_arm_hand.saomiao3())
        thread_right_move_initial.start()
        thread_left_move_initial.join()
        thread_right_move_initial.join()
        input("111")
        thread_left_move_initial = threading.Thread(target=lambda: self.left_arm_hand.finger_saomiao())
        thread_left_move_initial.start()
        thread_right_move_initial = threading.Thread(target=lambda: self.right_arm_hand.finger_saomiao1())
        thread_right_move_initial.start()
        thread_left_move_initial.join()
        thread_right_move_initial.join()


        thread_left_move_initial = threading.Thread(target=lambda: self.left_arm_hand.saomiao35())
        thread_left_move_initial.start()
        thread_right_move_initial = threading.Thread(target=lambda: self.right_arm_hand.saomiao35())
        thread_right_move_initial.start()
        thread_left_move_initial.join()
        thread_right_move_initial.join()
        self.left_arm_hand.finger_saomiao1()
        time.sleep(1)
        self.left_arm_hand.finger_saomiao()
        # self.right_arm_hand.saomiao4()

if __name__ == "__main__":
    robot = Robot()
    robot.saomiao()
