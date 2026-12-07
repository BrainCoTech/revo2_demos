# controller.py
import asyncio
import time
import csv
import os
import datetime
import logging
from logger import getLogger
from typing import List
# from revo2_utils import clip_positions


class TactileGraspController:
    """Controller 模块：接收算法结果，控制仿生手"""
    def __init__(self, client, slave_id: int, algorithm, enable_recording: bool = True):
        self.client = client
        self.slave_id = slave_id
        self.algorithm = algorithm
        self.running = False
        self.control_mode = "AUTO"

        # 6 个关节，第0是 base，1~5 对应手指
        self.current_currents = [0] * 6
        self.latest_commanded_currents = [0] * 6
        self.current_set = False  # 标志位：基础电流是否已设置

        self._finger_map = {"Thumb": 0, "Index": 2, "Middle": 3, "Ring": 4, "Pinky": 5}
        self.enable_recording = enable_recording
        self.data_buffer = []  # 每行: [status, thumb, index, middle, ring, pinky]
        self.logger = getLogger(logging.INFO)
        self.contacted = False
        self.current_ctrl_list = [0] * 6

        # 定义不同软硬度的目标电流
        # self.base_current_map = {
        #     "soft": 50,  # 软物体 -> 小电流
        #     "medium": 200,  # 中等硬度 -> 中电流
        #     "hard": 500  # 硬物体 -> 大电流
        # }

    def set_control_mode(self, mode: str):
        self.control_mode = mode.upper()
        print(f"[Controller] control_mode <- {self.control_mode}")

    def update_commanded_currents(self, currents: List[int]):
        self.latest_commanded_currents = currents.copy()
        self.current_currents = currents.copy()

    @staticmethod
    def adjust_currents(cur_currents, base_current):
        # 确保 currents 是 6 个元素
        if len(cur_currents) != 6:
            raise ValueError("currents 必须有 6 个值")

        new_currents = []
        for i, val in enumerate(cur_currents):
            if i == 1:  # 第二个值保持不变
                new_currents.append(0)
            else:
                if val != 0:
                    new_currents.append(base_current)
                else:
                    new_currents.append(0)
        return new_currents

    async def set_adaptive_grasp_command(self, finger_mask: List[int]):

        """
        控制手指抓握或放开。
        参数:
            finger_mask: 长度6的列表，对应 [Thumb_LR, Thumb_Flex, Index, Middle, Ring, Little]
                         >0 表示抓握动作
                         <0 表示放开动作
                         0 表示保持不动
        """
        if len(finger_mask) != 6:
            raise ValueError("finger_mask must be length 6")

            # -------- Thumb_LR 位置控制 --------
        thumb_LR_val = finger_mask[1]
        if thumb_LR_val >= 0:
            pos = 100
        elif thumb_LR_val < 0:
            pos = 0
        else:
            status = await self.client.get_motor_status(self.slave_id)
            pos = status.positions[1]  # 保持当前的position, 需要获取当前的position
        # await self.client.set_finger_positions(self.slave_id, [0, pos, 0, 0, 0, 0])
        # await asyncio.sleep(1)

        # -------- 其他手指电流控制 --------
        currents_initial = []
        currents_run = []
        for i, val in enumerate(finger_mask):
            if i == 1:  # Thumb_LR 已用位置控制
                currents_initial.append(500)
                currents_run.append(500)
            else:
                if val > 0:
                    currents_initial.append(100)
                    currents_run.append(100)
                elif val < 0:
                    currents_initial.append(-1000)
                    currents_run.append(-1000)
                else:
                    currents_initial.append(0)
                    currents_run.append(0)

        await self.client.set_finger_currents(self.slave_id, currents_initial)
        await asyncio.sleep(0.05)
        await self.client.set_finger_currents(self.slave_id, currents_run)

        self.update_commanded_currents(currents_run)

    async def grasp_grapes(self, num_of_fingers: int=5, position: List[int]=None, speed: int=100, t: float=2.0, thumb_lr_pos: int=900):
        position_all_default = [450, int(thumb_lr_pos), 450, 0, 0, 0] # 原来的 [500, int(thumb_lr_pos), 500, 600, 500, 500]
        if position is None:
            position_all = position_all_default[:num_of_fingers + 1] + [0] * (5 - num_of_fingers)
        elif len(position) != num_of_fingers:
            raise ValueError("position must be equal of number of fingers")
        else:
            position_all = (position[:1] + [int(thumb_lr_pos)] + position[1:]) + [0] * (5 - num_of_fingers)
        speed_list = [int(speed), int(speed)*2, int(speed), int(speed)*2] + [int(speed)] * 2
        self.contacted = False
        self.current_set = False
        self.current_ctrl_list = [(i>0)-(i<0) for i in position_all]

        # -------- Thumb_LR 位置控制 --------
        await self.client.set_finger_positions(self.slave_id, [0, int(thumb_lr_pos/10), 0, 0, 0, 0])
        await asyncio.sleep(1)

        # -------- 其他手指速度控制 --------
        await self.client.set_finger_positions_and_speeds(self.slave_id, position_all, speed_list)
        await asyncio.sleep(t)

    async def grasp_orange(self, num_of_fingers: int=5, position: List[int]=None, speed: int=100, t: float=2.0, thumb_lr_pos: int=900):
        position_all_default = [450, int(thumb_lr_pos), 450, 450, 0, 0] # 原来的 [500, int(thumb_lr_pos), 500, 600, 500, 500]
        if position is None:
            position_all = position_all_default[:num_of_fingers + 1] + [0] * (5 - num_of_fingers)
        elif len(position) != num_of_fingers:
            raise ValueError("position must be equal of number of fingers")
        else:
            position_all = (position[:1] + [int(thumb_lr_pos)] + position[1:]) + [0] * (5 - num_of_fingers)
        speed_list = [int(speed), int(speed)*2, int(speed), int(speed)*2] + [int(speed)] * 2
        self.contacted = False
        self.current_set = False
        self.current_ctrl_list = [(i>0)-(i<0) for i in position_all]

        # -------- Thumb_LR 位置控制 --------
        await self.client.set_finger_positions(self.slave_id, [0, int(thumb_lr_pos/10), 0, 0, 0, 0])
        await asyncio.sleep(1)

        # -------- 其他手指速度控制 --------
        await self.client.set_finger_positions_and_speeds(self.slave_id, position_all, speed_list)
        await asyncio.sleep(t)

    async def grasp_apple(self, num_of_fingers: int=5, position: List[int]=None, speed: int=100, t: float=2.0, thumb_lr_pos: int=900):
        position_all_default = [1000, int(thumb_lr_pos), 1000, 1000, 1000, 1000] # 原来的 [500, int(thumb_lr_pos), 500, 600, 500, 500]
        if position is None:
            position_all = position_all_default[:num_of_fingers + 1] + [0] * (5 - num_of_fingers)
        elif len(position) != num_of_fingers:
            raise ValueError("position must be equal of number of fingers")
        else:
            position_all = (position[:1] + [int(thumb_lr_pos)] + position[1:]) + [0] * (5 - num_of_fingers)
        speed_list = [int(speed), int(speed)*2, int(speed), int(speed)*2] + [int(speed)] * 2
        self.contacted = False
        self.current_set = False
        self.current_ctrl_list = [(i>0)-(i<0) for i in position_all]

        # -------- Thumb_LR 位置控制 --------
        await self.client.set_finger_positions(self.slave_id, [100, int(thumb_lr_pos/10), 100, 100, 100, 100])
        await asyncio.sleep(1)

        # -------- 其他手指速度控制 --------
        await self.client.set_finger_positions_and_speeds(self.slave_id, position_all, speed_list)
        await asyncio.sleep(t)

    # async def set_adaptive_grasp_command_currents(self, currents: List[int]):
    #
    #     """
    #     控制手指抓握或放开。
    #     参数:
    #         finger_mask: 长度6的列表，对应 [Thumb_LR, Thumb_Flex, Index, Middle, Ring, Little]
    #                      >0 表示抓握动作
    #                      <0 表示放开动作
    #                      0 表示保持不动
    #     """
    #     if len(currents) != 6:
    #         raise ValueError("currents must be length 6")
    #
    #     # -------- 其他手指电流控制 --------
    #     currents_initial = []
    #     currents_run = []
    #
    #
    #     await self.client.set_finger_currents(self.slave_id, currents_initial)
    #     await asyncio.sleep(0.05)
    #     await self.client.set_finger_currents(self.slave_id, currents_run)
    #
    #     self.update_commanded_currents(currents_run)

    # async def _control_loop(self):  # 没用到
    #     while self.running:
    #         result = self.algorithm.get_result()  # 可以一直读取
    #         # print(result)
    #         if result and self.control_mode == "AUTO":
    #             contact_info = result.get("contact", {})
    #             sliding_info = result.get("sliding", {})
    #             stiffness_level = result.get("stiffness", "none")
    #             hand_released = result.get("hand_released", True)
    #
    #             # ---- 松手检测 ----
    #             if hand_released:
    #                 if not self.current_set:  # 如果当前已经是松手状态，无需重复操作
    #                     await asyncio.sleep(0.01)
    #                     continue
    #                 self.current_set = False
    #                 print("[Controller] hand released, ready for next grasp")
    #                 await asyncio.sleep(0.05)
    #                 continue
    #
    #             # ---- 设置基础电流 ----
    #             if not self.current_set and isinstance(stiffness_level, (float, int)):
    #                 base_current = self.base_current_map.get(stiffness_level, 100)
    #                 self.current_currents = self.adjust_currents(self.current_currents, base_current)
    #                 await self.client.set_finger_currents(self.slave_id, self.current_currents)
    #                 self.latest_commanded_currents = self.current_currents.copy()
    #                 self.current_set = True
    #                 print(f"[Controller] proposed base current: {self.current_currents}")
    #
    #             # ---- 滑动检测阶段 ----
    #             if sliding_info:
    #                 print("[Sliding Detected]", sliding_info)
    #
    #                 for finger, info in sliding_info.items():
    #                     idx = self._finger_map.get(finger, None)
    #                     if idx is not None:
    #                         # self.current_currents[idx] += 100
    #                         self.current_currents[idx] = min(1000, self.current_currents[idx] + 100)
    #
    #             # # ---- 限制电流范围 & 下发 ----
    #             # self.current_currents = clip_positions(self.current_currents, 0, 1000)
    #             await self.client.set_finger_currents(self.slave_id, self.current_currents)
    #             # self.latest_commanded_currents = self.current_currents.copy()
    #             #
    #             # # ---- 数据记录 ----
    #             # if self.enable_recording:
    #             #     self.data_buffer.append([result["status"]] + self.current_currents)
    #
    #         await asyncio.sleep(0.01)


    async def start(self):
        """启动控制循环"""
        # base_current = 0
        self.running = True
        # self._control_task = asyncio.create_task(self._control_loop())
        print("[Controller] control loop started")
        while self.running:
            result = self.algorithm.get_result()  # 可以一直读取
            # print("Controller read data from algorithm")
            # print(result)
            if result and self.control_mode == "AUTO":
                contact_info = result.get("contact", {})
                sliding_info = result.get("sliding", {})
                # stiffness_level = result.get("stiffness", "none")
                stiffness_level = result["stiffness"]
                hand_released = result.get("hand_released", True)

                # ---- 松手检测 ----
                if hand_released:
                    if not self.current_set:  # 如果当前已经是松手状态，无需重复操作
                        await asyncio.sleep(0.01)
                        continue
                    self.current_set = False
                    print("[Controller] hand released, ready for next grasp")
                    await asyncio.sleep(0.05)
                    continue

                    # ---- 接触检测阶段 ----
                if contact_info and not self.contacted:
                    self.contacted = True
                    # 检测电流
                    # await self.set_adaptive_grasp_command(self.current_ctrl_list)  # self.current_ctrl_list，这个好像一直是0？
                    # await asyncio.sleep(0.01)
                    self.current_currents = [100, 0, 100, 100, 0, 0]  # 接触时，给一个初始的电流
                    await self.client.set_finger_currents(self.slave_id, self.current_currents)  #
                    self.latest_commanded_currents = self.current_currents.copy()
                    await asyncio.sleep(0.01)
                    print("Contacted for the first time")

                # ---- 设置基础电流 ----
                if not self.current_set and isinstance(stiffness_level, (float, int)):
                    # base_current = self.base_current_map.get(stiffness_level, 100)
                    if stiffness_level < 20:
                        base_current = 100
                    elif stiffness_level > 50:
                        base_current = 1000
                    else:
                        base_current = 200
                    self.current_currents = [base_current, 0, base_current, base_current, 0, 0]  # 临时修改
                    # self.current_currents = self.adjust_currents(self.current_currents, base_current)  # 函数需要修改
                    # await self.client.set_finger_currents(self.slave_id, self.current_currents)  # 电机不动
                    self.current_set = True
                    print(f"[Controller] detected stiffness: {stiffness_level}")
                    print(f"[Controller] proposed base current: {self.current_currents}")



                # ---- 滑动检测阶段 ----
                if sliding_info:
                    # print("[Sliding Detected]", sliding_info)
                    # print("[Sliding Detected]")
                    # print(sliding_info)
                    for finger, info in sliding_info.items():
                        idx = self._finger_map.get(finger, None)
                        if idx is not None:
                            self.current_currents[idx] = min(1000, self.current_currents[idx] + 2)
                    # print(f"Adjusting currents: {self.current_currents}")
                    # 并没有下发命令？

                #
                # # ---- 限制电流范围 & 下发 ----
                # self.current_currents = clip_positions(self.current_currents, 0, 1000)
                # await self.client.set_finger_currents(self.slave_id, self.current_currents)
                # self.latest_commanded_currents = self.current_currents.copy()
                #
                # # ---- 数据记录 ----
                # if self.enable_recording:
                #     self.data_buffer.append([result["status"]] + self.current_currents)

            await asyncio.sleep(0.01)


    async def stop(self):
        """停止控制循环"""
        self.running = False
        if hasattr(self, "_control_task"):
            await self._control_task
        print("[Controller] control loop stopped")
