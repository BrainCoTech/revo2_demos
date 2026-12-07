"""眼在手上"""

import threading
import shutil
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

import cv2
import numpy as np
import yaml

from robotic_arm_package.robotic_arm import *
import pyrealsense2 as rs
import random
from compute_matrix import compute
from utils import get_device_id

import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


with open(os.path.join(os.path.dirname(__file__), '../settings.yaml'), 'r') as f:
    settings_config = yaml.load(f, Loader=yaml.FullLoader)
HandSide = settings_config['HandSide']
RoboticArmIP = settings_config['RoboticArmIP']
ZeroJoint = settings_config['ZeroJoint']
InitialJoint = settings_config['InitialJoint']

move_range = [0.015, 0.015, 0.015, 0.15, 0.15, 0.15]

cam_path = os.path.join(os.path.dirname(__file__), 'images')

pipeline = rs.pipeline()
config = rs.config()
x, y, fps = 1280, 720, 30
config.enable_stream(rs.stream.color, x, y, rs.format.bgr8, fps)
pipeline.start(config)

arm = Arm(RM65, RoboticArmIP)
move_velocity = 10


def arm_hand_initialization():
    device_id = get_device_id(HandSide)

    arm.Close_Modbus_Mode(port=1, block=True)
    arm.Set_Modbus_Mode(port=1, baudrate=460800, timeout=20, block=True)

    initial_finger = [30, 100, 100, 100, 100, 100]
    finger_data_revo2 = [initial_finger[1], initial_finger[0], initial_finger[3], initial_finger[2], initial_finger[5], initial_finger[4]]
    arm.Write_Registers(port=1, address=1070, num=3, single_data=finger_data_revo2, device=device_id, block=True)

    arm.Movej_Cmd(joint=ZeroJoint, v=move_velocity, r=0, trajectory_connect=0, block=True)
    arm.Movej_Cmd(joint=InitialJoint, v=move_velocity, r=0, trajectory_connect=0, block=True)


def create_folder(folder_path):
    # 判断文件夹是否存在
    if os.path.exists(folder_path):
        # 清空文件夹内容
        for filename in os.listdir(folder_path):
            file_path = os.path.join(folder_path, filename)
            try:
                if os.path.isfile(file_path) or os.path.islink(file_path):
                    os.unlink(file_path)
                elif os.path.isdir(file_path):
                    shutil.rmtree(file_path)
            except Exception as e:
                print(f'Failed to delete {file_path}. Reason: {e}')
    else:
        # 创建文件夹
        os.makedirs(folder_path)


def callback(frame):
    global save_photo, image_count

    # define picture to_down coefficient of ratio
    scaling_factor = 1

    cv_img = cv2.resize(frame, None, fx=scaling_factor, fy=scaling_factor, interpolation=cv2.INTER_AREA)
    cv2.imshow("Capture_Video", cv_img)  # 窗口显示，显示名为 Capture_Video

    key = cv2.waitKey(1)

    if save_photo:  # 若检测到运动结束标志位，打印字符串
        pose_ = arm.Get_Current_Arm_State()[2]  # 获取当前机械臂状态
        with open(f'{cam_path}\poses.txt', 'a+') as f:
            # 将列表中的元素用空格连接成一行
            pose_ = [str(i) for i in pose_]
            new_line = f'{",".join(pose_)}\n'
            # 将新行附加到文件的末尾
            f.write(new_line)
        cv2.imwrite(f"{cam_path}\\{str(image_count)}.jpg", cv_img)

        save_photo = False
        image_count += 1
    elif key == ord('q'):
        cv2.destroyAllWindows()
    else:
        pass


def auto_take_photos():
    global image_count, calibration_end

    while True:
        frames = pipeline.wait_for_frames()
        color_frame = frames.get_color_frame()
        if not color_frame:
            continue

        color_image = np.asanyarray(color_frame.get_data())
        callback(color_image)

        if calibration_end:
            pipeline.stop()
            cv2.destroyAllWindows()
            break


def move_robot():

    global save_photo

    initial_pose = arm.Get_Current_Arm_State()[2].copy()
    save_photo = True
    time.sleep(0.2)

    # randomly move multiple times
    for i in range(20 - 1):
        random_pose = []
        for index, range_ in enumerate(move_range):
            random_pose.append(initial_pose[index]+random.uniform(-range_, range_))

        arm.Movel_Cmd(pose=random_pose, v=move_velocity, r=0, trajectory_connect=0, block=True)
        time.sleep(0.2)
        save_photo = True
        time.sleep(0.2)

    arm.Movej_Cmd(joint=InitialJoint, v=move_velocity, r=0, trajectory_connect=0, block=True)
    time.sleep(0.2)


if __name__ == '__main__':
    arm_hand_initialization()

    calibration_end = False
    thread_1 = threading.Thread(target=lambda: auto_take_photos())
    thread_1.start()

    create_folder(cam_path)

    image_count = 1
    save_photo = False

    thread_2 = threading.Thread(target=lambda: move_robot())
    thread_2.start()
    thread_2.join()

    calibration_end = True

    rotation_matrix, translation_vector = compute(cam_path)

    settings_config['eye_hand_rotation_matrix'] = rotation_matrix.tolist()
    settings_config['eye_hand_translation_vector'] = translation_vector.T.tolist()

    with open(os.path.join(os.path.dirname(__file__), '../settings.yaml'), 'w') as file:
        yaml.dump(settings_config, file)