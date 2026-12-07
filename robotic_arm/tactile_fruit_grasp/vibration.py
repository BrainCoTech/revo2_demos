from pathlib import Path
from motion import ArmHand
import threading
import random
from robotic_arm_package.robotic_arm import *
import yaml
import sys
import keyboard  # 需要安装：pip install keyboard

with open(str(Path(__file__).with_name('settings.yaml')), 'r') as f:
    settings_config = yaml.load(f, Loader=yaml.FullLoader)

class Robot:
    def __init__(self):
        self.arm = Arm(RM65, settings_config['RoboticLeftArmIP'])
        self.arm.Close_Modbus_Mode(port=1, block=True)
        self.running = True
        self.vibrate_lock = threading.Lock()  # 振动锁防止重复触发

    def vibrate(self, min_range, max_range, times):
        """执行指定参数的振动"""
        with self.vibrate_lock:
            for _ in range(times):
                x_step = random.uniform(min_range, max_range)
                self.arm.Pos_Step_Cmd(1, -x_step, 100, True)   # X+
                self.arm.Pos_Step_Cmd(1, x_step, 100, True)  # X-
                print(f"振动: ±{x_step:.4f}m")

    def vibrate_with_positive_offset(self, min_range, max_range, times):
        """执行指定参数的振动"""
        with self.vibrate_lock:
            for _ in range(times):
                x_step = random.uniform(min_range, max_range)
                self.arm.Pos_Step_Cmd(1, -x_step, 100, True)   # X+
                self.arm.Pos_Step_Cmd(1, x_step+0.005, 100, True)  # X-
                print(f"振动: ±{x_step:.4f}m")

    def vibrate_with_negative_offset(self, min_range, max_range, times):
        """执行指定参数的振动"""
        with self.vibrate_lock:
            for _ in range(times):
                x_step = random.uniform(min_range, max_range)
                self.arm.Pos_Step_Cmd(1, -x_step, 100, True)   # X+
                self.arm.Pos_Step_Cmd(1, x_step-0.005, 100, True)  # X-
                print(f"振动: ±{x_step:.4f}m")

    def step_negative(self, min_range, max_range, times):
        """执行指定参数的振动"""
        with self.vibrate_lock:
            for _ in range(times):
                x_step = random.uniform(min_range, max_range)
                self.arm.Pos_Step_Cmd(1, -x_step, 100, True)   # X+
                # self.arm.Pos_Step_Cmd(1, x_step-0.005, 100, True)  # X-
                print(f"振动: ±{x_step:.4f}m")

    def step_positive(self, min_range, max_range, times):
        """执行指定参数的振动"""
        with self.vibrate_lock:
            for _ in range(times):
                x_step = random.uniform(min_range, max_range)
                # self.arm.Pos_Step_Cmd(1, -x_step, 100, True)   # X+
                self.arm.Pos_Step_Cmd(1, x_step, 100, True)  # X-
                print(f"振动: ±{x_step:.4f}m")

    def keyboard_control(self):
        """键盘控制主循环"""
        print("键盘控制已启动：")
        print("1 - 小幅度振动3次")
        print("2 - 中幅度振动3次")
        print("3 - 大幅度振动2次")
        print("4 - 中幅度振动2次未回正")
        print("5 - 中幅度振动2次回正")
        print("6 - 大幅度向前")
        print("7 - 大幅度向后")
        print("ESC - 退出程序")

        try:
            while self.running:
                if keyboard.is_pressed('1'):
                    threading.Thread(target=self.vibrate, 
                                   args=(0.003, 0.008, 1)).start()
                    while keyboard.is_pressed('1'): pass  # 等待按键释放
                
                elif keyboard.is_pressed('2'):
                    threading.Thread(target=self.vibrate,
                                   args=(0.008, 0.02, 1)).start()
                    while keyboard.is_pressed('2'): pass
                
                elif keyboard.is_pressed('3'):
                    threading.Thread(target=self.vibrate,
                                   args=(0.02, 0.03, 1)).start()
                    while keyboard.is_pressed('3'): pass
                
                elif keyboard.is_pressed('4'):
                    threading.Thread(target=self.vibrate,
                                   args=(0.001, 0.002, 1)).start()
                    while keyboard.is_pressed('4'): pass

                elif keyboard.is_pressed('5'):
                    threading.Thread(target=self.vibrate_with_positive_offset,
                                   args=(0.005, 0.02, 1)).start()
                    while keyboard.is_pressed('5'): pass

                elif keyboard.is_pressed('6'):
                    threading.Thread(target=self.step_negative,
                                   args=(0.04, 0.04, 1)).start()
                    while keyboard.is_pressed('6'): pass

                elif keyboard.is_pressed('7'):
                    threading.Thread(target=self.step_positive,
                                   args=(0.04, 0.04, 1)).start()
                    while keyboard.is_pressed('7'): pass

                elif keyboard.is_pressed('esc'):
                    self.running = False
                    break
                
                time.sleep(0.05)  

        except KeyboardInterrupt:
            self.running = False
        
        finally:
            self.arm.Emergency_Stop()
            print("程序已安全终止")

if __name__ == '__main__':
    robot = Robot()
    try:
        robot.keyboard_control()
    except Exception as e:
        robot.running = False
        print(f"发生异常: {str(e)}")