from pathlib import Path
from motion import ArmHand
import threading
import random
from robotic_arm_package.robotic_arm import *
import yaml
import sys

with open(str(Path(__file__).with_name('settings.yaml')), 'r') as f:
    settings_config = yaml.load(f, Loader=yaml.FullLoader)

class Robot:
    def __init__(self):
        self.arm = Arm(RM65, settings_config['RoboticLeftArmIP'])
        self.arm.Close_Modbus_Mode(port=1, block=True)
        self.running = True  # 新增运行状态标志

    def dual_arm_pass_ball(self):
        def left_arm_procedure():
            current_z = 0.0
            target_z = 0.600
            z_step = 0.00  # 修复：z_step应该是一个有效步长值
            stop_threshold = 0.4
            
            # 使用运行状态标志控制循环
            while self.running and current_z < target_z:
                try:
                    # Z轴移动
                    remaining = target_z - current_z
                    actual_step = min(z_step, remaining)
                    self.arm.Pos_Step_Cmd(1, actual_step, 10, True)
                    current_z += actual_step
                    
                    # 仅在阈值内执行X轴运动
                    if (target_z - current_z) > stop_threshold:
                        x_step = random.uniform(0.001, 0.003)
                        
                        # 执行往返运动
                        self.arm.Pos_Step_Cmd(0, -x_step, 100, True)  # X+
                        self.arm.Pos_Step_Cmd(0, x_step, 100, True)   # X-
                        
                        print(f"Z位置: {current_z:.3f}m | X轴摆动: ±{x_step:.4f}m")
                except:
                    self.running = False
                    break

        thread_left = threading.Thread(target=left_arm_procedure)
        thread_left.start()

        try:
            while thread_left.is_alive():
                thread_left.join(timeout=0.1)  # 使用可中断的join
        except KeyboardInterrupt:
            print("\n接收到停止指令，正在安全终止...")
            self.running = False
            thread_left.join()
            self.arm.Emergency_Stop()  # 紧急停止机械臂
            sys.exit(0)

if __name__ == '__main__':
    robot = Robot()
    try:
        robot.dual_arm_pass_ball()
    except KeyboardInterrupt:
        robot.running = False
        print("程序已终止")