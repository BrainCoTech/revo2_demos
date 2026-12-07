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
        # self.right_arm_hand.loose_ball()
        # self.right_arm_hand.move_initial()
        # input("按回车键右手开始伸长")
        self.right_arm_hand.finger_clash()
        self.right_arm_hand.move_initial()
        input("按回车键右手准备开始捏")
        self.right_arm_hand.finger_clash2()
        input("按回车键右手开始捏")
        while True:
            self.right_arm_hand.finger_clash3()
            self.right_arm_hand.finger_clash4()


if __name__ == '__main__':
    robot = Robot()
    robot.dual_arm_pinch_paper()

    