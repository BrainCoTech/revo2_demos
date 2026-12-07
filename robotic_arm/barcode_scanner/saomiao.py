from pathlib import Path
import time
import yaml
import requests
from robotic_arm_package.robotic_arm import *
from motion import ArmHand
import threading
import os

class Robot:
    def __init__(self):
        self.left_arm_hand = None
        self.right_arm_hand = None
        self.arm_type = None 
        self.settings = self.load_settings()
        self.robot_init()
    
    def load_settings(self):
        """加载配置文件"""
        try:
            possible_paths = [
                str(Path(__file__).with_name('settings.yaml')),
                './settings.yaml',
                '../settings.yaml',
                'settings.yaml'
            ]
            
            for path in possible_paths:
                if os.path.exists(path):
                    with open(path, 'r') as file:
                        settings = yaml.safe_load(file)
                        print(f"成功加载配置文件: {path}")
                        return settings
            
            print("未找到配置文件，使用默认设置")
            return {}
        except Exception as e:
            print(f"加载配置文件失败: {e}")
            return {}
    
    def test_arm_connection(self, ip_address):
        """
        测试与机械臂的连接
        返回: 如果连接成功返回True，否则返回False
        """
        try:
            # 尝试访问机械臂的Web界面或API
            url = f"http://{ip_address}/"
            response = requests.get(url, timeout=2)
            # 如果返回状态码为200，表示连接成功
            if response.status_code == 200:
                print(f"成功连接到机械臂: {ip_address}")
                return True
        except requests.exceptions.RequestException as e:
            print(f"无法连接到 {ip_address}: {e}")
        return False
    
    def detect_arm_type(self):
        """
        通过尝试连接机械臂IP检测机械臂类型
        返回: 'left' 或 'right'
        """
        # 从配置文件中获取左右臂的IP
        left_arm_ip = self.settings.get('RoboticLeftArmIP', '192.168.1.18')
        right_arm_ip = self.settings.get('RoboticRightArmIP', '192.168.1.19')
        
        print(f"尝试检测机械臂类型...")
        print(f"左臂IP: {left_arm_ip}")
        print(f"右臂IP: {right_arm_ip}")

        # 尝试连接左臂IP
        if self.test_arm_connection(left_arm_ip):
            print("检测到左臂")
            return 'left'
        
        # 尝试连接右臂IP
        if self.test_arm_connection(right_arm_ip):
            print("检测到右臂")
            return 'right'
        
        
    def robot_init(self):
        """初始化机械臂"""
        # 检测机械臂类型
        self.arm_type = self.detect_arm_type()
        print(f"最终确定的机械臂类型: {self.arm_type}")
        
        # 根据检测到的类型初始化相应的机械臂
        if self.arm_type == 'left':
            try:
                self.left_arm_hand = ArmHand('Left')
                print("左臂初始化完成")
            except Exception as e:
                print(f"左臂初始化失败: {e}")
        else:
            try:
                self.right_arm_hand = ArmHand('Right')
                print("右臂初始化完成")
            except Exception as e:
                print(f"右臂初始化失败: {e}")
    
    def saomiao(self):
        """根据机械臂类型自动执行相应的LED控制"""
        print(f"执行{self.arm_type}臂LED控制")
        if self.arm_type == 'left':
            self.saomiao_left()
        else:
            self.saomiao_right()
    
    def saomiao_left(self):
        self.left_arm_hand.loose_ball()
        input("111")
        self.left_arm_hand.finger_saomiao()
        input("111")
        self.left_arm_hand.saomiao2()
        self.left_arm_hand.finger_saomiao1()
        while True:
            self.left_arm_hand.saomiao2()
            self.left_arm_hand.finger_saomiao1()
            time.sleep(3)
            self.left_arm_hand.finger_saomiao()
            time.sleep(1)
            self.left_arm_hand.saomiao3()
            self.left_arm_hand.finger_saomiao1()
            time.sleep(3)
            self.left_arm_hand.finger_saomiao()
            time.sleep(1)
            self.left_arm_hand.saomiao4()
            self.left_arm_hand.finger_saomiao1()
            time.sleep(3)
            self.left_arm_hand.finger_saomiao()
            time.sleep(1)            # self.right_arm_hand.saomiao2()
        # self.right_arm_hand.saomiao3()

    def saomiao_right(self):
        self.right_arm_hand.loose_ball()
        input("111")
        self.right_arm_hand.finger_saomiao()
        input("111")
        self.right_arm_hand.saomiao2()
        self.right_arm_hand.finger_saomiao1()
        while True:
            self.right_arm_hand.saomiao2()
            self.right_arm_hand.finger_saomiao1()
            time.sleep(3)
            self.right_arm_hand.finger_saomiao()
            time.sleep(1)
            self.right_arm_hand.saomiao3()
            self.right_arm_hand.finger_saomiao1()
            time.sleep(3)
            self.right_arm_hand.finger_saomiao()
            time.sleep(1)
            self.right_arm_hand.saomiao4()
            self.right_arm_hand.finger_saomiao1()
            time.sleep(3)
            self.right_arm_hand.finger_saomiao()
            time.sleep(1)            # self.right_arm_hand.saomiao2()
        # self.right_arm_hand.saomiao3()


    def saomiao2(self):

        thread_left_move_initial = threading.Thread(target=lambda: self.left_arm_hand.loose_ball())
        thread_left_move_initial.start()
        thread_right_move_initial = threading.Thread(target=lambda: self.right_arm_hand.loose_ball())
        thread_right_move_initial.start()
        thread_left_move_initial.join()
        thread_right_move_initial.join()

        # thread_left_move_initial = threading.Thread(target=lambda: self.left_arm_hand.saomiao1())
        # thread_left_move_initial.start()
        # thread_right_move_initial = threading.Thread(target=lambda: self.right_arm_hand.saomiao1())
        # thread_right_move_initial.start()
        # thread_left_move_initial.join()
        # thread_right_move_initial.join()

        thread_left_move_initial = threading.Thread(target=lambda: self.left_arm_hand.saomiao2())
        thread_left_move_initial.start()
        # thread_right_move_initial = threading.Thread(target=lambda: self.right_arm_hand.saomiao2())
        # thread_right_move_initial.start()
        thread_left_move_initial.join()
        # thread_right_move_initial.join()

        thread_left_move_initial = threading.Thread(target=lambda: self.left_arm_hand.saomiao3())
        thread_left_move_initial.start()
        thread_right_move_initial = threading.Thread(target=lambda: self.right_arm_hand.saomiao3())
        thread_right_move_initial.start()
        thread_left_move_initial.join()
        thread_right_move_initial.join()
        input("111")
        thread_left_move_initial = threading.Thread(target=lambda: self.left_arm_hand.finger_saomiao())
        thread_left_move_initial.start()
        thread_right_move_initial = threading.Thread(target=lambda: self.right_arm_hand.finger_saomiao1())
        thread_right_move_initial.start()
        thread_left_move_initial.join()
        thread_right_move_initial.join()


        thread_left_move_initial = threading.Thread(target=lambda: self.left_arm_hand.saomiao35())
        thread_left_move_initial.start()
        thread_right_move_initial = threading.Thread(target=lambda: self.right_arm_hand.saomiao35())
        thread_right_move_initial.start()
        thread_left_move_initial.join()
        thread_right_move_initial.join()
        self.left_arm_hand.finger_saomiao1()
        time.sleep(1)
        self.left_arm_hand.finger_saomiao()
        # self.right_arm_hand.saomiao4()

if __name__ == "__main__":
    robot = Robot()
    robot.saomiao()
