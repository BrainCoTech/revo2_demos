"""
眼在手上 用已知相机内参和采集到的图片信息，以及机械臂位姿信息计算相机坐标系相对于机械臂末端坐标系的旋转矩阵和平移向量
A2^{-1}*A1*X=X*B2*B1^{−1}
"""

import os.path
import cv2
import numpy as np
from scipy.spatial.transform import Rotation as R
from save_poses import poses_main

np.set_printoptions(precision=8, suppress=True)


def func(cam_path):
    images_path = cam_path  # 手眼标定采集的标定版图片所在路径
    file_path = f'{cam_path}\poses.txt'  # 对应的机械臂末端的位姿文件路径

    path = os.path.dirname(__file__)

    # 角点的个数以及棋盘格间距
    XX = 8  # 标定板的中长度对应的角点的个数
    YY = 5  # 标定板的中宽度对应的角点的个数
    L = 0.01925  # 标定板一格的长度 单位为米

    # 设置寻找亚像素角点的参数
    criteria = (cv2.TERM_CRITERIA_MAX_ITER | cv2.TERM_CRITERIA_EPS, 30, 0.001)

    # 获取标定板角点的位置
    objp = np.zeros((XX * YY, 3), np.float32)
    objp[:, :2] = np.mgrid[0:XX, 0:YY].T.reshape(-1, 2)  # 将世界坐标系建在标定板上，Z坐标为0
    objp = L * objp

    obj_points = []  # 存储3D点
    img_points = []  # 存储2D点
    size = None

    for i in range(0, 50):  # 遍历图片，选择能够读取到的图片
        image = f"{images_path}\\{i}.jpg"

        if os.path.exists(image):
            img = cv2.imread(image)
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

            if size is None:
                size = gray.shape[::-1]
            ret, corners = cv2.findChessboardCorners(gray, (XX, YY), None)

            if ret:
                obj_points.append(objp)
                corners2 = cv2.cornerSubPix(gray, corners, (5, 5), (-1, -1), criteria)  # 在原角点的基础上寻找亚像素角点
                img_points.append(corners2 if corners2 is not None else corners)

    N = len(img_points)

    if N == 0 or size is None:
        raise RuntimeError(f"未在 {images_path} 中找到有效的棋盘格图片，无法进行标定")

    # 标定,得到图案在相机坐标系下的位姿
    ret, mtx, dist, rvecs, tvecs = cv2.calibrateCamera(obj_points, img_points, size, None, None)

    # print("ret:", ret)
    print("内参矩阵:\n", mtx)  # 内参数矩阵
    print("畸变系数:\n", dist)  # 畸变系数   distortion cofficients = (k_1,k_2,p_1,p_2,k_3)

    print("-----------------------------------------------------")

    # 获取机械臂末端在基座标系下的位姿
    poses_main(file_path)
    tool_pose = np.loadtxt(f'{path}/RobotToolPose.csv', delimiter=',')
    R_tool = [tool_pose[0:3, 4 * i:4 * i + 3] for i in range(N)]
    t_tool = [tool_pose[0:3, 4 * i + 3] for i in range(N)]

    # 手眼标定
    R_cam_to_base, t_cam_to_base = cv2.calibrateHandEye(R_tool, t_tool, rvecs, tvecs, cv2.CALIB_HAND_EYE_TSAI)
    print("相机到基座标系的旋转矩阵:\n", R_cam_to_base)
    print("相机到基座标系的平移向量:\n", t_cam_to_base)
    return R_cam_to_base, t_cam_to_base


def compute(cam_path):
    # 旋转矩阵和平移向量
    rotation_matrix, translation_vector = func(cam_path)

    # 将旋转矩阵转换为四元数
    rotation = R.from_matrix(rotation_matrix)
    quaternion = rotation.as_quat()
    qx, qy, qz, qw = quaternion
    x, y, z = translation_vector.flatten()

    print(f"qw: {qw}\nqx: {qx}\nqy: {qy}\nqz: {qz}\nx: {x}\ny: {y}\nz: {z}")

    return rotation_matrix, translation_vector
