import argparse

from motion import ArmHand


def pinch_paper(side):
    hand = ArmHand(side.title())
    label = {"left": "左", "right": "右"}[side]
    hand.set_release_pose()
    hand.move_paper1()
    input(f"确认{label}臂预抓取位置后，按回车移动到抓取位：")
    hand.move_paper2()
    input(f"确认纸巾位置后，按回车让{label}手夹取：")
    hand.finger_paper()
    hand.move_paper1()
    hand.move_paper3()
    hand.move_paper4()
    hand.set_release_pose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the single-arm paper grasp demo")
    parser.add_argument("--side", choices=("left", "right"), default="left")
    pinch_paper(parser.parse_args().side)
