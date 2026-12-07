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
    
    def gesture(self):
        if self.arm_type == 'left':
            self.gesture_left()
            # self.left_arm_hand.device()
        else:
            self.gesture_right()
            # self.right_arm_hand.device()
    

    def gesture_right(self):
        self.right_arm_hand.finger_reset()
        input("恢复")
        self.right_arm_hand.finger_close()
        input("恢复")
        self.right_arm_hand.finger_reset()
        input("单指点")
        self.right_arm_hand.finger_gesture1()
        input("恢复")
        self.right_arm_hand.finger_reset()
        input("内收式")
        self.right_arm_hand.finger_gesture2()
        input("恢复")
        self.right_arm_hand.finger_reset()
        input("两指夹")
        self.right_arm_hand.finger_gesture3()
        input("恢复")
        self.right_arm_hand.finger_reset()
        input("两指捏")
        self.right_arm_hand.finger_gesture4()
        input("恢复")
        self.right_arm_hand.finger_reset()
        input("鼠标")
        self.right_arm_hand.finger_gesture5()
        input("恢复")
        self.right_arm_hand.finger_reset()
        input("兔子头手势")
        self.right_arm_hand.finger_gesture6()
        input("恢复")
        self.right_arm_hand.finger_reset()
        input("三指捏")
        self.right_arm_hand.finger_gesture7()
        input("恢复")
        self.right_arm_hand.finger_reset()
        input("托夹式")
        self.right_arm_hand.finger_gesture8()
        input("恢复")
        self.right_arm_hand.finger_reset()
        input("食指弹")
        self.right_arm_hand.finger_gesture9()
        input("恢复")
        self.right_arm_hand.finger_reset()
        input("中指弹")
        self.right_arm_hand.finger_gesture10()
        input("恢复")
        self.right_arm_hand.finger_reset()
        input("弯钩9")
        self.right_arm_hand.finger_gesture11()
        input("恢复")
        self.right_arm_hand.finger_reset()
        input("666")
        self.right_arm_hand.finger_gesture12()
        input("恢复")
        self.right_arm_hand.finger_reset()

    def gesture_left(self):
        self.left_arm_hand.finger_reset()
        input("恢复")
        self.left_arm_hand.finger_close()
        input("恢复")
        self.left_arm_hand.finger_reset()
        input("单指点")
        self.left_arm_hand.finger_gesture1()
        input("恢复")
        self.left_arm_hand.finger_reset()
        input("内收式")
        self.left_arm_hand.finger_gesture2()
        input("恢复")
        self.left_arm_hand.finger_reset()
        input("两指夹")
        self.left_arm_hand.finger_gesture3()
        input("恢复")
        self.left_arm_hand.finger_reset()
        input("两指捏")
        self.left_arm_hand.finger_gesture4()
        input("恢复")
        self.left_arm_hand.finger_reset()
        input("鼠标")
        self.left_arm_hand.finger_gesture5()
        input("恢复")
        self.left_arm_hand.finger_reset()
        input("兔子头手势")
        self.left_arm_hand.finger_gesture6()
        input("恢复")
        self.left_arm_hand.finger_reset()
        input("三指捏")
        self.left_arm_hand.finger_gesture7()
        input("恢复")
        self.left_arm_hand.finger_reset()
        input("托夹式")
        self.left_arm_hand.finger_gesture8()
        input("恢复")
        self.left_arm_hand.finger_reset()
        input("食指弹")
        self.left_arm_hand.finger_gesture9()
        input("恢复")
        self.left_arm_hand.finger_reset()
        input("中指弹")
        self.left_arm_hand.finger_gesture10()
        input("恢复")
        self.left_arm_hand.finger_reset()
        input("弯钩9")
        self.left_arm_hand.finger_gesture11()
        input("恢复")
        self.left_arm_hand.finger_reset()
        input("666")
        self.left_arm_hand.finger_gesture12()
        input("恢复")
        self.left_arm_hand.finger_reset()


    def gesture1(self):
        self.left_arm_hand.finger_close()
        input("111")
        self.left_arm_hand.finger_reset()
        input("111")
        self.left_arm_hand.gesture1()
        self.left_arm_hand.finger_close()
        input("111")
        # self.left_arm_hand.finger_reset()
        
        self.left_arm_hand.gesture2()
        self.left_arm_hand.finger_gesture1()
        # input("111")
        # self.left_arm_hand.finger_reset()

        self.left_arm_hand.gesture1()
        self.left_arm_hand.finger_gesture2()
        # input("111")
        # self.left_arm_hand.finger_reset()

        self.left_arm_hand.gesture2()
        self.left_arm_hand.finger_gesture3()
        # input("111")
        # self.left_arm_hand.finger_reset()

        self.left_arm_hand.gesture1()
        self.left_arm_hand.finger_gesture4()
        # input("111")
        # self.left_arm_hand.finger_reset()

        self.left_arm_hand.gesture2()
        self.left_arm_hand.finger_gesture5()
        # input("111")
        # self.left_arm_hand.finger_reset()

        self.left_arm_hand.gesture1()
        self.left_arm_hand.finger_gesture6()
        # input("111")
        # self.left_arm_hand.finger_reset()

        self.left_arm_hand.gesture2()
        self.left_arm_hand.finger_gesture7()
        # input("111")
        # self.left_arm_hand.finger_reset()

        self.left_arm_hand.gesture1()
        self.left_arm_hand.finger_gesture8()
        # input("111")
        # self.left_arm_hand.finger_reset()

        self.left_arm_hand.gesture2()
        self.left_arm_hand.finger_gesture9()
        # input("111")
        # self.left_arm_hand.finger_reset()

        self.left_arm_hand.gesture1()
        self.left_arm_hand.finger_gesture10()
        # input("111")
        # self.left_arm_hand.finger_reset()

        self.left_arm_hand.gesture2()
        self.left_arm_hand.finger_gesture11()
        # input("111")
        # self.left_arm_hand.finger_reset()
if __name__ == "__main__":
    robot = Robot()
    # robot.handshake()
    robot.gesture()
