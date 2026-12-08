from pathlib import Path
import asyncio
import collections
import os
import sys
import csv
import logging
import numpy as np
import warnings
from logger import getLogger
from revo2_utils import libstark, open_modbus_revo2, logger
from data_reader import DataReader
from algorithm import AlgorithmModule
from controller import TactileGraspController
from robotic_arm_package.robotic_arm import *
from motion import ArmHand
import threading

class Robot:
    def __init__(self):
        self.left_arm_hand = None
        self.right_arm_hand = None

        
    def robot_init(self):
        # self.left_arm_hand = ArmHand('Left')
        self.right_arm_hand = ArmHand('Right')
            
    async def main(self):
        #初始化
        # 初始化Revo2设备连接
        client, slave_id = await open_modbus_revo2()  # 建立与Revo2设备的Modbus通信连接
        
        tasks = []
        demo = None
        demo_completed = False
        try:
            # 触觉传感器初始化和校准
            await client.touch_sensor_reset(slave_id, 0x1f)  # 重置所有触觉传感器(0x1f = 二进制11111，表示5个传感器)
            await client.touch_sensor_calibrate(slave_id, 0x1f)  # 校准所有触觉传感器
            await asyncio.sleep(1)  # 等待校准完成

            # 模块初始化
            # 数据读取模块：从传感器读取数据并维护历史缓冲区
            data_reader = DataReader(client, slave_id, finger_list, force_list, sleep_time, history_len=buffer_length)

            await data_reader.read_sample()
            self.robot_init()
            self.right_arm_hand.grapes1()

            # 算法模块：处理传感器数据，进行滑动检测和硬度识别
            algorithm = AlgorithmModule(data_reader, slip_model_dir, hardness_model_dir, slip_threshold=0.001)

            # 控制器模块：基于算法输出控制抓取动作
            controller = TactileGraspController(client, slave_id, algorithm, enable_recording=True)

            controller.set_control_mode("AUTO")
            for worker in (data_reader, algorithm, controller):
                tasks.append(asyncio.create_task(worker.start(), name=type(worker).__name__))

            demo = asyncio.create_task(self.run_cycles(client, slave_id, controller))
            tasks.append(demo)
            done, _ = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
            for worker_task in tasks[:-1]:
                if worker_task in done:
                    worker_task.result()
                    raise RuntimeError(f"{worker_task.get_name()} exited before the demo finished")
            await demo
            demo_completed = True

        except KeyboardInterrupt:
            print("用户中断循环")
        
        finally:
            # 清理和关闭
            print("正在关闭系统...")
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            try:
                if demo is not None and not demo_completed:
                    await client.set_finger_currents(slave_id, [0] * 6)
            except Exception:
                logger.exception("Could not clear Revo 2 finger currents after the demo stopped")
            finally:
                await libstark.modbus_close(client)
            logger.info("Modbus client closed")  # 记录日志
            print("系统已关闭")

    async def run_cycles(self, client, slave_id, controller):
        for cycle_count in range(1, 11):
            print(f"=== 第 {cycle_count} 次抓握循环 ===")

            # 初始抓取阶段：给所有手指施加电流
            print('开始抓取')
            await client.set_finger_currents(slave_id, [-1000,0,-1000,-1000,-1000,-1000])  # Existing initialization current preset
            await asyncio.sleep(2)  # 等待抓取稳定

            #抓葡萄
            self.right_arm_hand.grapes2()
            # 启动自适应抓取控制：指定手指数量和过渡时间
            print('启动自适应抓取')
            await controller.grasp_grapes(num_of_fingers=num_of_fingers, t=2.0)
            # 保持抓取状态5秒
            print('保持抓取状态...')
            await asyncio.sleep(3)
            #展示
            self.right_arm_hand.grapes1()
            self.right_arm_hand.grapes3()
            await asyncio.sleep(3)
            self.right_arm_hand.grapes2()
            # 释放抓取
            print('释放抓取')
            await client.set_finger_currents(slave_id, [-1000,0,-1000,-1000,-1000,-1000])  # Existing release current preset
            self.right_arm_hand.grapes1()
            #或者使用释放命令，如果控制器支持的话
            # await controller.set_release_command()

            #抓橘子
            self.right_arm_hand.grapes4()
            await controller.grasp_orange(num_of_fingers=num_of_fingers, t=2.0)
            self.right_arm_hand.grapes1()
            await asyncio.sleep(1)
            self.right_arm_hand.grapes3()
            await asyncio.sleep(3)
            self.right_arm_hand.grapes4()
            print('释放抓取')
            await client.set_finger_currents(slave_id, [-1000,0,-1000,-1000,-1000,-1000])  # Existing release current preset
            self.right_arm_hand.grapes1()
            # 等待一段时间后开始下一次抓取
            print('等待下一次抓取...')
            await asyncio.sleep(3)  # 等待3秒后开始下一次抓取

            #抓苹果
            self.right_arm_hand.grapes55()
            self.right_arm_hand.grapes5()
            await controller.grasp_apple(num_of_fingers=num_of_fingers, t=2.0)
            # self.right_arm_hand.grapes_finger()
            self.right_arm_hand.grapes1()
            await asyncio.sleep(1)
            self.right_arm_hand.grapes3()
            await asyncio.sleep(3)
            self.right_arm_hand.grapes55()
            self.right_arm_hand.grapes5()
            print('释放抓取')
            await client.set_finger_currents(slave_id, [-1000,0,-1000,-1000,-1000,-1000])  # Existing release current preset
            self.right_arm_hand.grapes1()
            # 等待一段时间后开始下一次抓取
            print('等待下一次抓取...')
            await asyncio.sleep(3)  # 等待3秒后开始下一次抓取


if __name__ == "__main__":
    # 忽略警告信息
    warnings.filterwarnings("ignore")
    
    # 模型文件路径配置
    slip_model_dir = str(Path(__file__).parent / 'models' / 'slip_detection_model.pkl')  # 滑动检测模型路径
    hardness_model_dir = str(Path(__file__).parent / 'models' / 'hardness_detect_model_front.pth')  # 硬度检测模型路径
    
    # 传感器配置参数
    finger_list = [0, 1, 2, 3, 4]  # 使用的手指编号列表（0-4，共5个手指）
    force_list = [0, 1]             # 使用的力传感器类型列表
    sleep_time = 0.0095             # 数据读取间隔时间（秒）
    buffer_length = 10              # 数据历史缓冲区长度
    num_of_fingers = 5              # 参与自适应抓取的手指数量
    
    # 启动主程序 - 修正：先创建Robot实例，然后调用其main方法
    robot = Robot()
    asyncio.run(robot.main())
