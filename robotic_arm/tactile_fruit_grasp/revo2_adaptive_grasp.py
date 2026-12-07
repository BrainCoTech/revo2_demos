from pathlib import Path
import asyncio
import collections
import os
import sys
import time
import csv
import logging
import numpy as np
import warnings
from logger import getLogger
from revo2_utils import libstark, open_modbus_revo2, logger
from data_reader import DataReader
from algorithm import AlgorithmModule
from controller import TactileGraspController
import time
from robotic_arm_package.robotic_arm import *
from motion import ArmHand
import threading

class Robot:
    def __init__(self):
        self.left_arm_hand = None
        self.right_arm_hand = None
        self.robot_init()
        
    def robot_init(self):
        # self.left_arm_hand = ArmHand('Left')
        self.right_arm_hand = ArmHand('Right')
            
    async def main(self):
        #初始化
        self.right_arm_hand.grapes1()
        # 初始化Revo2设备连接
        client, slave_id = await open_modbus_revo2()  # 建立与Revo2设备的Modbus通信连接
        
        # 设备认证和设置
        await client.factory_set_key(slave_id, "stark-level1")  # 设置设备认证密钥
        await client.factory_set_device_sn(slave_id, "BCXTR2147J2500008")  # 设置设备序列号
        
        # 触觉传感器初始化和校准
        await client.touch_sensor_reset(slave_id, 0x1f)  # 重置所有触觉传感器(0x1f = 二进制11111，表示5个传感器)
        await client.touch_sensor_calibrate(slave_id, 0x1f)  # 校准所有触觉传感器
        time.sleep(1)  # 等待校准完成

        # 模块初始化
        # 数据读取模块：从传感器读取数据并维护历史缓冲区
        data_reader = DataReader(client, slave_id, finger_list, force_list, sleep_time, history_len=buffer_length)
        
        # 算法模块：处理传感器数据，进行滑动检测和硬度识别
        algorithm = AlgorithmModule(data_reader, slip_model_dir, hardness_model_dir, slip_threshold=0.001)
        
        # 控制器模块：基于算法输出控制抓取动作
        controller = TactileGraspController(client, slave_id, algorithm, enable_recording=True)

        # 启动异步任务 - 这三个模块将并行运行
        asyncio.create_task(data_reader.start())    # 启动数据采集
        asyncio.create_task(algorithm.start())      # 启动算法处理
        asyncio.create_task(controller.start())     # 启动控制器

        # 设置控制模式为自动（基于触觉反馈的自适应控制）
        controller.set_control_mode("AUTO")
        
        # 循环抓握演示
        cycle_count = 0
        max_cycles = 10  # 设置最大循环次数，避免无限循环
        
        try:
            while True:
                cycle_count += 1
                print(f"=== 第 {cycle_count} 次抓握循环 ===")
                
                # 初始抓取阶段：给所有手指施加电流
                print('开始抓取')
                await client.set_finger_currents(slave_id, [-1000,0,-1000,-1000,-1000,-1000])  # 设置6个手指的电流为-1000
                await asyncio.sleep(2)  # 等待抓取稳定

                #抓葡萄
                self.right_arm_hand.grapes2()
                # 启动自适应抓取控制：指定手指数量和过渡时间
                print('启动自适应抓取')
                await controller.set_adaptive_grasp_command_speed(num_of_fingers=num_of_fingers, t=2.0)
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
                await client.set_finger_currents(slave_id, [-1000,0,-1000,-1000,-1000,-1000])  # 设置电流为0来释放
                self.right_arm_hand.grapes1()
                #或者使用释放命令，如果控制器支持的话
                # await controller.set_release_command()

                #抓橘子
                self.right_arm_hand.grapes4()
                await controller.set_adaptive_grasp_command_speed2(num_of_fingers=num_of_fingers, t=2.0)
                self.right_arm_hand.grapes1()
                time.sleep(1)
                self.right_arm_hand.grapes3()
                await asyncio.sleep(3)
                self.right_arm_hand.grapes4()
                print('释放抓取')
                await client.set_finger_currents(slave_id, [-1000,0,-1000,-1000,-1000,-1000])  # 设置电流为0来释放
                self.right_arm_hand.grapes1()
                # 等待一段时间后开始下一次抓取
                print('等待下一次抓取...')
                await asyncio.sleep(3)  # 等待3秒后开始下一次抓取
                
                #抓苹果
                self.right_arm_hand.grapes55()
                self.right_arm_hand.grapes5()
                await controller.set_adaptive_grasp_command_speed3(num_of_fingers=num_of_fingers, t=2.0)
                # self.right_arm_hand.grapes_finger()
                self.right_arm_hand.grapes1()
                time.sleep(1)
                self.right_arm_hand.grapes3()
                await asyncio.sleep(3)
                self.right_arm_hand.grapes55()  
                self.right_arm_hand.grapes5()
                print('释放抓取')
                await client.set_finger_currents(slave_id, [-1000,0,-1000,-1000,-1000,-1000])  # 设置电流为0来释放
                self.right_arm_hand.grapes1()
                # 等待一段时间后开始下一次抓取
                print('等待下一次抓取...')
                await asyncio.sleep(3)  # 等待3秒后开始下一次抓取

        except KeyboardInterrupt:
            print("用户中断循环")
        
        finally:
            # 清理和关闭
            print("正在关闭系统...")
            data_reader.stop()  # 停止数据读取
            libstark.modbus_close(client)  # 关闭Modbus连接
            logger.info("Modbus client closed")  # 记录日志
            print("系统已关闭")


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