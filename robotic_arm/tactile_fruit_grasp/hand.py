from motion import ArmHand


class Robot:
    def __init__(self):
        self.left_arm_hand = None
        self.right_arm_hand = None
        self.robot_init()

    def robot_init(self):
        # self.left_arm_hand = ArmHand('Left')
        self.right_arm_hand = ArmHand('Right')

    def dual_arm_pinch_paper(self):
        # 1. left hand and right hand move initial and loose
        #抓纸巾案例
        # self.right_arm_hand.set_release_pose()
        # self.right_arm_hand.move_initial()
        # input("按回车键右手开始伸长")
        self.right_arm_hand.finger_clash()
        self.right_arm_hand.move_initial()
        input("按回车键右手开始抓纸巾")
        self.right_arm_hand.finger_clash2()
        input("按回车键右手开始抓纸巾")
        while True:
            self.right_arm_hand.finger_clash3()
            self.right_arm_hand.finger_clash4()
        # input("按回车键右手开始向上")
        # self.left_arm_hand.move_next()
        # self.left_arm_hand.move_then()
        # input("按回车键右手开始放纸巾")
        # self.left_arm_hand.getclose()

        # self.left_arm_hand.move_then1()
        # input("按回车键右手开始捏纸巾")
        # self.left_arm_hand.pinchclose()
        # # self.left_arm_hand.move_end()
        # self.left_arm_hand.move_then2()
        # input("按回车键开始捏纸巾")
        # self.left_arm_hand.pinch2close()

        # self.left_arm_hand.move_end()

    def dual_arm_pinch_dumbbell2(self):
        #举哑铃案例
        # self.right_arm_hand.move_dumbbell1()
        # self.left_arm_hand.post23()
        # # self.left_arm_hand.move_then()
        self.right_arm_hand.finger_control([100, 0, 100, 100, 100, 100])

    # def dual_arm_pinch_paper2(self):
    #     # 1. left hand and right hand move initial and loose
    #     self.right_arm_hand.move_paper1()
    #     self.right_arm_hand.pinchpaperclose()
    #     input("按回车键右手开始捏纸")
    #     self.right_arm_hand.move_paper2()
    #     self.right_arm_hand.pinchpaperclose2()
    #     # # self.right_arm_hand.move_end()
    #     input("按回车键右手开始捏纸")
    #     self.right_arm_hand.move_paper3()
    #     self.right_arm_hand.pinchpaperclose3()

    #     input("按回车键右手开始捏纸")

    #     self.right_arm_hand.pinchpaperclose4()
    #     self.right_arm_hand.move_paper4()
    #     self.right_arm_hand.pinchpaperclose4()
    #     input("按回车键开始捏纸巾")
    #     self.right_arm_hand.pinch2close()



if __name__ == '__main__':
    robot = Robot()
    # robot.pinch2close()
    # robot.pinchclose()
    # input("按回车键右手开始抓哑铃")
    # robot.getclose()
    # robot.getclose2()
    # robot.pinchclose()
    # robot.pinchclose2()
    # input("按回车键右手开始抓哑铃")
    robot.dual_arm_pinch_paper()
    # robot.getclose()
    # robot.getclose()
    # robot.getclose()
    # robot.getclose()
    # robot.getclose()
    # robot.pinchclose()
    