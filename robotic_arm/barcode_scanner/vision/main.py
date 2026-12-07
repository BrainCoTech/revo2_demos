from vision import DetectClasses, Eye
from motion import ArmHand
import time

class Robot:

    def __init__(self):
        missing = {"bottle", "cup"}.difference(DetectClasses)
        if missing:
            raise ValueError(f"Pouring requires these missing target classes: {sorted(missing)}")
        self.arm_hand = None
        self.eye = None

        self.robot_init()
        self.vision_init()

    def robot_init(self):
        self.arm_hand = ArmHand()
        # move arm to obj recognize pose
        self.arm_hand.move_destination_obj_recognize()

    def vision_init(self):
        self.eye = Eye()

    def calculate_obj_hand(self, timeout=30):
        # initialize obj coordinate
        self.eye.initialize_obj_coordinate(self.eye.classes)
        # obj detection
        self.eye.obj_detect = True

        deadline = time.monotonic() + timeout
        while True:
            if self.eye.shutdown.is_set():
                raise RuntimeError("Camera stream stopped")
            get_obj_coordinate = 0
            for class_name in self.eye.classes:
                if class_name in self.eye.obj_coordinate_camera_avg.keys():
                    if self.eye.obj_coordinate_camera_avg[class_name]:
                        get_obj_coordinate += 1
            if get_obj_coordinate == len(self.eye.classes):
                # only when all the obj coordinates are got, code move on
                break
            if time.monotonic() >= deadline:
                self.eye.obj_detect = False
                raise TimeoutError("Timed out waiting for configured objects")
            time.sleep(1. / 30)
        # calculate_obj_coordinate_hand
        self.arm_hand.calculate_obj_coordinate_hand(self.eye.obj_coordinate_camera_avg)
        time.sleep(1)
        self.eye.obj_detect = False
        print(self.arm_hand.obj_coordinate_hand_avg)


if __name__ == '__main__':
    robot = Robot()

    try:
        # 每隔10秒无限循环执行倒水
        while True:
            # 1. 通过视觉获取当前物体坐标
            robot.calculate_obj_hand()
            # 2. 执行倒水动作（内部会使用最新坐标）
            robot.arm_hand.pour_water()
            # 3. 等待10秒后进入下一轮
            time.sleep(10)
    finally:
        robot.eye.close()
