from motion import ArmHand


class Robot:
    def __init__(self):
        self.left_arm_hand = None
        self.left_arm_hand = None
        self.robot_init()

    def robot_init(self):
        self.left_arm_hand = ArmHand('Left')

    def dual_arm_pinch_paper(self):
        self.left_arm_hand.loose_ball()

        self.left_arm_hand.move_paper1()
        input("按回车键右手开始抓纸巾")
        self.left_arm_hand.move_paper2()
        input("按回车键右手开始抓纸巾")
        self.left_arm_hand.finger_paper()
        
        self.left_arm_hand.move_paper1()
        self.left_arm_hand.move_paper3()
        self.left_arm_hand.move_paper4()
        self.left_arm_hand.loose_ball()


if __name__ == '__main__':
    robot = Robot()
    robot.dual_arm_pinch_paper()