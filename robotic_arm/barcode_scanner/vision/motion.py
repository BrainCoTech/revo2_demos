import time
import os
import numpy as np
from robotic_arm_package.robotic_arm import *
from scipy.spatial.transform import Rotation as R
import yaml
import copy

from utils import get_device_id

import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(BASE_DIR, 'settings.yaml'), 'r', encoding='utf-8') as f:
    settings_config = yaml.load(f, Loader=yaml.FullLoader)
RoboticArmIP = settings_config['RoboticArmIP']
HandSide = settings_config['HandSide']
eye_hand_rotation_matrix = settings_config['eye_hand_rotation_matrix']
eye_hand_translation_vector = settings_config['eye_hand_translation_vector']
RecognizeObjPose = settings_config['RecognizeObjPose']
GrabBottleArmOrientation = settings_config['GrabBottleArmOrientation']
GrabCupArmOrientation = settings_config['GrabCupArmOrientation']
GrabAppleArmOrientation = settings_config['GrabAppleArmOrientation']

BottleApproachPositionBias = settings_config['BottleApproachPositionBias']
BottleGrabPositionBias = settings_config['BottleGrabPositionBias']
BottlePourPositionBias = settings_config['BottlePourPositionBias']
BottleGrabFingerData = settings_config['BottleGrabFingerData']
CupApproachPositionBias = settings_config['CupApproachPositionBias']
CupGrabPositionBias = settings_config['CupGrabPositionBias']
CupMouthPositionBias = settings_config['CupMouthPositionBias']
CupGrabFingerData = settings_config['CupGrabFingerData']
AppleApproachPositionBias = settings_config['AppleApproachPositionBias']
AppleGrabPositionBias = settings_config['AppleGrabPositionBias']
AppleUpPositionBias = settings_config['AppleUpPositionBias']
AppleMouthPositionBias = settings_config['AppleMouthPositionBias']
AppleGrabFingerData = settings_config['AppleGrabFingerData']

ZeroJoint = settings_config['ZeroJoint']
ArmVelocity = settings_config['ArmVelocity']

# ==========================================================
# 眼在手上，相机坐标系物体到机械臂基坐标系转换函数
# ==========================================================
def convert_eyeinhand(eye_coordinate, end_effector_pose):
    """
    我们需要将旋转向量和平移向量转换为齐次变换矩阵，然后使用深度相机识别到的物体坐标（x, y, z）和
    机械臂末端的位姿（x1,y1,z1,rx,ry,rz）来计算物体相对于机械臂基座的位姿（x, y, z, rx, ry, rz）
    """
    x, y, z = eye_coordinate[0], eye_coordinate[1], eye_coordinate[2]
    rx, ry, rz = end_effector_pose[3], end_effector_pose[4], end_effector_pose[5]
    # 相机坐标系到机械臂末端坐标系的旋转矩阵和平移向量
    rotation_matrix = np.array(eye_hand_rotation_matrix)
    translation_vector = np.array(eye_hand_translation_vector)
    # 深度相机识别物体返回的坐标
    obj_camera_coordinates = np.array([x, y, z])

    # 将旋转矩阵和平移向量转换为齐次变换矩阵
    T_camera_to_end_effector = np.eye(4)
    T_camera_to_end_effector[:3, :3] = rotation_matrix
    T_camera_to_end_effector[:3, 3] = translation_vector
    # 机械臂末端的位姿转换为齐次变换矩阵
    position = end_effector_pose[:3]
    orientation = R.from_euler('xyz', end_effector_pose[3:], degrees=False).as_matrix()
    T_base_to_end_effector = np.eye(4)
    T_base_to_end_effector[:3, :3] = orientation
    T_base_to_end_effector[:3, 3] = position
    # 计算物体相对于机械臂基座的位姿
    obj_camera_coordinates_homo = np.append(obj_camera_coordinates, [1])  # 将物体坐标转换为齐次坐标
    # obj_end_effector_coordinates_homo = np.linalg.inv(T_camera_to_end_effector).dot(obj_camera_coordinates_homo)
    obj_end_effector_coordinates_homo = T_camera_to_end_effector.dot(obj_camera_coordinates_homo)
    obj_base_coordinates_homo = T_base_to_end_effector.dot(obj_end_effector_coordinates_homo)
    obj_base_coordinates = obj_base_coordinates_homo[:3]  # 从齐次坐标中提取物体的x, y, z坐标
    # 计算物体的旋转
    obj_orientation_matrix = T_base_to_end_effector[:3, :3].dot(rotation_matrix)
    obj_orientation_euler = R.from_matrix(obj_orientation_matrix).as_euler('xyz', degrees=False)
    # 组合结果
    obj_base_pose = np.hstack((obj_base_coordinates, obj_orientation_euler))
    obj_base_pose[3:] = rx, ry, rz
    return obj_base_coordinates.tolist()


def checked_command(command, **kwargs):
    status = command(**kwargs)
    if status != 0:
        raise RuntimeError(f"{command.__name__} failed with status {status}")


class ArmHand:

    def __init__(self):
        self.obj_coordinate_hand_avg = {}
        
        self.device_id = get_device_id(HandSide)

        self.arm = Arm(RM65, RoboticArmIP)
        checked_command(self.arm.Close_Modbus_Mode, port=1, block=True)
        checked_command(self.arm.Set_Modbus_Mode, port=1, baudrate=460800, timeout=20, block=True)

        self.velocity = ArmVelocity

    def calculate_obj_coordinate_hand(self, obj_coordinate_camera_avg):
        obj_coordinate_hand_avg = copy.deepcopy(obj_coordinate_camera_avg)
        state = self.arm.Get_Current_Arm_State()
        if state[0] != 0:
            raise RuntimeError(f"Get_Current_Arm_State failed with status {state[0]}")
        end_effector_pose = np.array(state[2].copy())
        for obj_name, obj_coordinate_camera in obj_coordinate_camera_avg.items():
            obj_coordinate_hand = convert_eyeinhand(obj_coordinate_camera_avg[obj_name], end_effector_pose)
            obj_coordinate_hand_avg[obj_name] = obj_coordinate_hand

        self.obj_coordinate_hand_avg = obj_coordinate_hand_avg

    def finger_control(self, finger_data: list):
        finger_data_revo2 = [finger_data[1], finger_data[0], finger_data[3], finger_data[2], finger_data[5], finger_data[4]]
        logger.info(f"finger control: {finger_data_revo2}")
        checked_command(self.arm.Write_Registers, port=1, address=1070, num=3, single_data=finger_data_revo2, device=self.device_id, block=True)
        time.sleep(0.5)

    def finger_reset(self):
        # reset finger
        finger_data = [30, 100, 100, 100, 100, 100]
        self.finger_control(finger_data)

    def move_destination_obj_recognize(self):
        # self.arm.Movej_Cmd(joint=ZeroJoint, v=self.velocity, r=0, trajectory_connect=0, block=True)
        checked_command(self.arm.Movej_P_Cmd, pose=RecognizeObjPose, v=self.velocity, r=0, trajectory_connect=0, block=True)
        self.finger_reset()

    def pour_water(self):
        # 1. hand open
        finger_data = [0, 100, 0, 0, 0, 0]
        self.finger_control(finger_data)
        # 2. approach the bottle at an angle
        approach_bias = BottleApproachPositionBias.copy()
        approach_position = list(np.array(self.obj_coordinate_hand_avg['bottle']) + np.array(approach_bias))
        approach_pose = approach_position + GrabBottleArmOrientation
        checked_command(self.arm.Movej_P_Cmd, pose=approach_pose, v=self.velocity, r=0, trajectory_connect=0, block=True)
        # 3. move forward to grab the bottle
        grab_bias = BottleGrabPositionBias.copy()
        grab_position = list(np.array(self.obj_coordinate_hand_avg['bottle']) + np.array(grab_bias))
        grab_pose = grab_position + GrabBottleArmOrientation
        checked_command(self.arm.Movel_Cmd, pose=grab_pose, v=self.velocity, r=0, trajectory_connect=0, block=True)
        finger_data = BottleGrabFingerData.copy()
        self.finger_control(finger_data)
        # 4. move the bottle above the cup
        pour_bias = BottlePourPositionBias.copy()
        pour_position = list(np.array(self.obj_coordinate_hand_avg['cup']) + np.array(pour_bias))
        pour_pose = pour_position + GrabBottleArmOrientation
        checked_command(self.arm.Movel_Cmd, pose=pour_pose, v=self.velocity, r=0, trajectory_connect=0, block=True)
        # 5. rotate the joint to pour water and hold on for a few seconds
        checked_command(self.arm.Joint_Step_Cmd, num=6, step=-100, v=20, block=True)
        time.sleep(4)
        # 6. do the step 5 to 1 reversely
        checked_command(self.arm.Joint_Step_Cmd, num=6, step=100, v=20, block=True)
        time.sleep(3)
        checked_command(self.arm.Movel_Cmd, pose=grab_pose, v=self.velocity, r=0, trajectory_connect=0, block=True)
        finger_data = [0, 100, 0, 0, 0, 0]
        self.finger_control(finger_data)
        checked_command(self.arm.Movel_Cmd, pose=approach_pose, v=self.velocity, r=0, trajectory_connect=0, block=True)
        checked_command(self.arm.Movej_P_Cmd, pose=RecognizeObjPose, v=self.velocity, r=0, trajectory_connect=0, block=True)
        self.finger_reset()

    def drink_water(self):
        # 1. hand open
        finger_data = [0, 100, 0, 0, 0, 0]
        self.finger_control(finger_data)
        # 2. approach the cup straight
        approach_bias = CupApproachPositionBias.copy()
        approach_position = list(np.array(self.obj_coordinate_hand_avg['cup']) + np.array(approach_bias))
        approach_pose = approach_position + GrabCupArmOrientation
        checked_command(self.arm.Movej_P_Cmd, pose=approach_pose, v=self.velocity, r=0, trajectory_connect=0, block=True)
        # 3. move forward to grab the cup
        grab_bias = CupGrabPositionBias.copy()
        grab_position = list(np.array(self.obj_coordinate_hand_avg['cup']) + np.array(grab_bias))
        grab_pose = grab_position + GrabCupArmOrientation
        checked_command(self.arm.Movel_Cmd, pose=grab_pose, v=self.velocity, r=0, trajectory_connect=0, block=True)
        finger_data = CupGrabFingerData.copy()
        self.finger_control(finger_data)
        # 4. move the cup to the mouth
        mouth_bias = CupMouthPositionBias.copy()
        mouth_position = list(np.array(self.obj_coordinate_hand_avg['cup']) + np.array(mouth_bias))
        mouth_pose = mouth_position + GrabCupArmOrientation
        checked_command(self.arm.Movel_Cmd, pose=mouth_pose, v=self.velocity, r=0, trajectory_connect=0, block=True)
        time.sleep(5)
        # 5. do the step 4 to 1 reversely
        checked_command(self.arm.Movel_Cmd, pose=grab_pose, v=self.velocity, r=0, trajectory_connect=0, block=True)
        finger_data = [0, 100, 0, 0, 0, 0]
        self.finger_control(finger_data)
        checked_command(self.arm.Movel_Cmd, pose=approach_pose, v=self.velocity, r=0, trajectory_connect=0, block=True)
        checked_command(self.arm.Movej_P_Cmd, pose=RecognizeObjPose, v=self.velocity, r=0, trajectory_connect=0, block=True)
        self.finger_reset()

    def eat_apple(self):
        # 1. hand open
        finger_data = [0, 100, 0, 0, 0, 0]
        self.finger_control(finger_data)
        # 2. approach the apple at an angle
        approach_bias = AppleApproachPositionBias.copy()
        approach_position = list(np.array(self.obj_coordinate_hand_avg['apple']) + np.array(approach_bias))
        approach_pose = approach_position + GrabAppleArmOrientation
        checked_command(self.arm.Movej_P_Cmd, pose=approach_pose, v=self.velocity, r=0, trajectory_connect=0, block=True)
        # 3.  move forward to grab the apple
        grab_bias = AppleGrabPositionBias.copy()
        grab_position = list(np.array(self.obj_coordinate_hand_avg['apple']) + np.array(grab_bias))
        grab_pose = grab_position + GrabAppleArmOrientation
        checked_command(self.arm.Movel_Cmd, pose=grab_pose, v=self.velocity, r=0, trajectory_connect=0, block=True)
        finger_data = AppleGrabFingerData.copy()
        self.finger_control(finger_data)
        # 4. move the apple to the mouth
        up_bias = AppleUpPositionBias.copy()
        up_position = list(np.array(self.obj_coordinate_hand_avg['apple']) + np.array(up_bias))
        up_pose = up_position + GrabAppleArmOrientation
        checked_command(self.arm.Movel_Cmd, pose=up_pose, v=self.velocity, r=0, trajectory_connect=0, block=True)
        mouth_bias = AppleMouthPositionBias.copy()
        mouth_position = list(np.array(self.obj_coordinate_hand_avg['apple']) + np.array(mouth_bias))
        mouth_pose = mouth_position + GrabAppleArmOrientation
        checked_command(self.arm.Movel_Cmd, pose=mouth_pose, v=self.velocity, r=0, trajectory_connect=0, block=True)
        time.sleep(5)
        # 5. do the step 4 to 1 reversely
        checked_command(self.arm.Movel_Cmd, pose=up_pose, v=self.velocity, r=0, trajectory_connect=0, block=True)
        checked_command(self.arm.Movel_Cmd, pose=grab_pose, v=self.velocity, r=0, trajectory_connect=0, block=True)
        finger_data = [0, 100, 0, 0, 0, 0]
        self.finger_control(finger_data)
        checked_command(self.arm.Movel_Cmd, pose=approach_pose, v=self.velocity, r=0, trajectory_connect=0, block=True)
        checked_command(self.arm.Movej_P_Cmd, pose=RecognizeObjPose, v=self.velocity, r=0, trajectory_connect=0, block=True)
        self.finger_reset()


if __name__ == '__main__':
    arm = ArmHand()

    while True:
        time.sleep(1e-3)