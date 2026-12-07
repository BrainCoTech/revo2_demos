# algorithm.py
import numpy as np
import asyncio
import pickle
import torch
import logging
import os
import csv

# from slip_detection_model_test import *
from hardness_classifier_lstm import RNNClassifier
from logger import getLogger
from datetime import datetime


def save_csv(data, csv_path, csv_name, header):
    if not os.path.exists(csv_path):
        os.mkdir(csv_path)
    nf_file = open(os.path.join(csv_path, csv_name), 'w', newline='')
    nf_writer = csv.writer(nf_file)
    nf_writer.writerow(header)
    for i in range(data.shape[0]):
        data_w = data[i, :, :].flatten()
        data_w = np.insert(data_w, 0, i)
        nf_writer.writerow(data_w)
    nf_file.close()
    print("采样结束，文件已保存")


class AlgorithmModule:
    """算法模块：异步计算 contact / sliding / stiffness"""
    def __init__(self, data_reader, slip_model_dir, hardness_model_dir, slip_threshold=100, contact_threshold=10, device='cpu',
                 hardness_detect_step=25):
        self.data_reader = data_reader
        self.contact_threshold = contact_threshold
        self.sliding_threshold = slip_threshold
        self.device = device
        self.hardness_detect_step = hardness_detect_step

        # 加载所有检测模型
        with open(slip_model_dir, "rb") as f_s:
            self.slip_detect_model = pickle.load(f_s)
        self.hardness_detect_model = RNNClassifier(
            input_size=6, hidden_size=64, num_classes=12, bidirectional=False)
        self.hardness_detect_model.load_state_dict(torch.load(hardness_model_dir))

        # 初始化其他模块
        # self._hardness = [5, 10, 20, 30, 40, 60, 80, 50, 60, 70, 80, 90]
        self._hardness = [3.5, 12.5, 26.5, 39.5, 50, 68, 80, 60, 65, 78.5, 83, 88.5]
        self.finger_names = ["Thumb", "Index", "Middle", "Ring", "Pinky"]
        self.latest_result = {
            "status": "Collecting",
            # "contact": {},
            "sliding": {},
            "stiffness": None,
            "hard_released": True,
            "time": datetime.now().strftime("%H:%M:%S.") + f"{datetime.now().microsecond:06d}"
        }
        self.logger = getLogger(logging.INFO)
        self.running = False

    """简单 hardness(stiffness) 判断模型"""
    async def start(self):
        """异步循环，持续读取数据并分析"""
        self.running = True
        stiffness_ = []
        while self.running:
            buffer = self.data_reader.get_buffer()
            # print(buffer)
            # 如果 buffer 还没满，继续收集
            if len(buffer) < self.data_reader.buffer.maxlen:
                self.latest_result = {
                    "status": "Collecting",
                    "contact": {},
                    "sliding": {},
                    "stiffness": None,
                    "hand_released": True,
                    "time:": datetime.now().strftime("%H:%M:%S.") + f"{datetime.now().microsecond:06d}"
                }
            else:
                self.latest_result, stiffness_ = self._analyze(buffer, stiffness_)
                # print(f"result: {self.latest_result}")
            # self.logger.info(self.latest_result)
            await asyncio.sleep(0.01477)  # 让出事件循环

    def stop(self):
        """停止算法循环"""
        self.running = False

    def _analyze(self, buffer, stiffness_):

        """
        分析 buffer 计算 contact / sliding / stiffness
        data.shape = (buffer_length, num_fingers, num_channels)
        """

        data = np.array([forces for _, forces in buffer])
        buffer_length = data.shape[0]
        contact_info = {}
        sliding_info = {}
        stiffness = None

        """简单 contact 判断"""
        for i, finger in enumerate(self.finger_names):
            latest = data[-1, i, 0]
            if latest > self.contact_threshold:
                contact_info[finger] = {"force": int(latest)}

        """简单 sliding 判断模型"""
        # Use temporal variance of the normal-force channel for each finger.
        var_force = np.var(data[:, :, 0], axis=0)

        for i, finger in enumerate(self.finger_names):
            latest = data[-1, i, 1]
            if latest > self.contact_threshold:
                contact_info[finger] = {"force": round(latest, 2)}
            if var_force[i] > self.sliding_threshold and finger in contact_info:
                sliding_info[finger] = {"score": round(var_force[i], 2)}

        # 状态判断
        if contact_info:
            # sliding_info = self._analyze_slipping(data, self.slip_detect_model)
            if sliding_info:
                status = "CONTACT_SLIDING"
                # stiffness_ = []
                # stiffness = None
            else:
                status = "CONTACT"
            if len(stiffness_) < self.hardness_detect_step:
                stiffness_.append(self._analyze_stiffness(data, self.hardness_detect_model))
                print(f"Stiffness:{stiffness_[-1]}")

            stiffness = float(np.mean(stiffness_))
            # if len(stiffness_) == self.hardness_detect_step:
            #     with open("./results_5/stiffness_bottle.csv", "w", newline="") as f:
            #         writer = csv.writer(f)
            #         writer.writerow(stiffness_)  # 一行多个值
        else:
            status = "NO_CONTACT"
            stiffness_ = []
            stiffness = None
            sliding_info = None

        # ---- 新增 hand_released 标志 ----
        hand_released = not bool(contact_info) and not bool(sliding_info)
        return {
            "status": status,
            "contact": contact_info,
            "sliding": sliding_info,
            "stiffness": stiffness,
            "hand_released": hand_released,
            "time": datetime.now().strftime("%H:%M:%S.") + f"{datetime.now().microsecond:06d}"
        }, stiffness_



    # def _analyze_slipping(self, data, model):
        # sliding_info = False
        # sliding_data = data[:5, :, :]
        # features, window_starts = extract_features_from_windows(sliding_data.reshape(5, -1), 5, 5)
        # probability = predict_stable_probability(model, features)[0]
        # print(probability)
        # if probability < self.slip_threshold:
        #     sliding_info = True
        """分析 buffer 计算 contact / sliding / stiffness"""


    def get_result(self):
        """获取最新计算结果"""
        return self.latest_result

    def _analyze_stiffness(self, data, model):
        with torch.no_grad():
            data = data[:, :3, :2]
            output = model(torch.tensor(data, dtype=torch.float32).unsqueeze(0))
            label_hardness = torch.argmax(output, dim=1).item()
        stiffness = self._hardness[label_hardness]
        return stiffness
