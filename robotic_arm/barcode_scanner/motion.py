import os

import yaml

from robotic_arm_package.robotic_arm import *

SETTINGS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'settings.yaml')

with open(SETTINGS_PATH, 'r', encoding='utf-8') as f:
    settings_config = yaml.load(f, Loader=yaml.FullLoader)
ArmVelocity = settings_config['ArmVelocity']
LeftHandSide = settings_config['LeftHandSide']
RoboticLeftArmIP = settings_config['RoboticLeftArmIP']
RightHandSide = settings_config['RightHandSide']
RoboticRightArmIP = settings_config['RoboticRightArmIP']

MiddlePoseLeft = settings_config['MiddlePoseLeft']

paper1Right = settings_config['paper1Right']
paper2Right = settings_config['paper2Right']
paper3Right = settings_config['paper3Right']
paper4Right = settings_config['paper4Right']

paper1Left = settings_config['paper1Left']
paper2Left = settings_config['paper2Left']
paper3Left = settings_config['paper3Left']
paper4Left = settings_config['paper4Left']

gesture1 = settings_config['gesture1']
gesture2 = settings_config['gesture2']
led = settings_config['led']
led0 = settings_config['led0']
led2 = settings_config['led2']
led3 = settings_config['led3']
led4 = settings_config['led4']
led5 = settings_config['led5']
water = settings_config['water']
water1 = settings_config['water1']
water2 = settings_config['water2']
water3 = settings_config['water3']

saomiaoLeft2 = settings_config['saomiao2']
saomiaoLeft3 = settings_config['saomiao3']
saomiaoLeft4 = settings_config['saomiao4']

saomiaoRight2 = settings_config['saomiaoR2']
saomiaoRight3 = settings_config['saomiaoR3']
saomiaoRight4 = settings_config['saomiaoR4']

write = settings_config['write']
write1 = settings_config['write1']
write2 = settings_config['write2']
write3 = settings_config['write3']
write4 = settings_config['write4']
write5 = settings_config['write5']
write6 = settings_config['write6']  
write7 = settings_config['write7']  
write8 = settings_config['write8']  
class ArmHand:
    
    def __init__(self, hand_side):
        if hand_side == LeftHandSide:
            self.hand_side = LeftHandSide
            self.device = 127
            self.arm = Arm(RM65, RoboticLeftArmIP)
            self.arm.Close_Modbus_Mode(port=1, block=True)
            self.arm.Set_Modbus_Mode(port=1, baudrate=460800, timeout=20, block=True)
            self.arm.Write_Single_Register(port=1, address=901, data=1, device=self.device, block=True)  # 使用self.device
        elif hand_side == RightHandSide:
            self.hand_side = RightHandSide
            self.device = 127  
            self.arm = Arm(RM65, RoboticRightArmIP)
            self.arm.Close_Modbus_Mode(port=1, block=True)
            self.arm.Set_Modbus_Mode(port=1, baudrate=460800, timeout=20, block=True)
            self.arm.Write_Single_Register(port=1, address=901, data=1, device=self.device, block=True)  # 使用self.device

    def finger_control(self, finger_data: list):
        """
        使用快速位置控制模式控制手指
        finger_data: 包含6个百分比值的列表 [拇指根, 拇指尖, 食指, 中指, 无名指, 小指]
                     每个值应在0-100范围内，表示手指位置的百分比
        """
        if len(finger_data) != 6:
            raise ValueError("finger_data 必须包含6个值")
        
        adjusted_data = [
            finger_data[1],  # 拇指根 -> 使用原拇指尖数据
            finger_data[0],  # 拇指尖 -> 使用原拇指根数据
            finger_data[3],  # 食指 -> 使用原中指数据
            finger_data[2],  # 中指 -> 使用原食指数据
            finger_data[5],  # 无名指 -> 使用原小指数据
            finger_data[4]   # 小指 -> 使用原无名指数据
        ]
        for i, percent in enumerate(finger_data):
            if percent < 0 or percent > 100:
                raise ValueError(f"手指 {i} 的百分比值超出范围 (0-100): {percent}")
            
        self.arm.Write_Registers(
            port=1,
            address=1070,            # 起始寄存器地址
            num=3,                   # 写入3个寄存器
            single_data=adjusted_data,   # 寄存器值列表
            device=self.device,       # Modbus设备地址
            block=True                # 阻塞模式
        )
        time.sleep(0.1)  

    def loose_ball(self):
        if self.hand_side == LeftHandSide:
            finger_data = [1, 100, 1, 1, 1, 1]
            self.finger_control(finger_data)
        elif self.hand_side == RightHandSide:
            finger_data = [1, 100, 1, 1, 1, 1]
            self.finger_control(finger_data)

    #抓A4纸
    def move_paper1(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=paper1Left, v=ArmVelocity, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=paper1Right, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def move_paper2(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=paper2Left, v=ArmVelocity, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=paper2Right, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def move_paper3(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=paper3Left, v=ArmVelocity, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=paper3Right, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def move_paper4(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=paper4Left, v=ArmVelocity, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=paper4Right, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def saomiao2(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=saomiaoLeft2, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=saomiaoRight2, v=30, r=0, trajectory_connect=0, block=True)

    def saomiao3(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=saomiaoLeft3, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=saomiaoRight3, v=30, r=0, trajectory_connect=0, block=True)

    def saomiao4(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=saomiaoLeft4, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=saomiaoRight4, v=30, r=0, trajectory_connect=0, block=True)

    def water(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=water, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=water, v=20, r=0, trajectory_connect=0, block=True)

    def water1(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=water1, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=water1, v=20, r=0, trajectory_connect=0, block=True)

    def water2(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=water2, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=water2, v=20, r=0, trajectory_connect=0, block=True)

    def water3(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=water3, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=water3, v=20, r=0, trajectory_connect=0, block=True)

    def led0(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=led0, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=led0, v=30, r=0, trajectory_connect=0, block=True)

    def led2(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=led2, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=led2, v=20, r=0, trajectory_connect=0, block=True)

    def led3(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=led3, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=led3, v=20, r=0, trajectory_connect=0, block=True)

    def led4(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=led4, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=led4, v=20, r=0, trajectory_connect=0, block=True)

    def led5(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=led5, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=led5, v=20, r=0, trajectory_connect=0, block=True)

    def led(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=led, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=led, v=10, r=0, trajectory_connect=0, block=True)

    def gesture1(self):
        if self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=gesture1, v=60, r=0, trajectory_connect=0, block=True)

    def gesture2(self):
        if self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=gesture2, v=60, r=0, trajectory_connect=0, block=True)


    def write(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=write, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def write1(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=write1, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def write2(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=write2, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def write3(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=write3, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def write4(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=write4, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def write5(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=write5, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def write6(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=write6, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def write7(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=write7, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def write8(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=write8, v=ArmVelocity, r=0, trajectory_connect=0, block=True)


    def write2(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=write2, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def write3(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=write3, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def write4(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=write4, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def write4(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=write4, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def finger_saomiao(self):
        """重置手指位置(完全闭合)"""
        finger_data = [60, 80, 10, 90, 90, 90]
        self.finger_control(finger_data)

    def finger_saomiao1(self):
        """重置手指位置(完全闭合)"""
        finger_data = [60, 80, 80, 90, 90, 90]
        self.finger_control(finger_data)

    def finger_close(self):
        """重置手指位置(完全闭合)"""
        finger_data = [100, 100, 100, 100, 100, 100]
        self.finger_control(finger_data)

    def finger_gesture1(self):
        """重置手指位置(单指点)"""
        finger_data = [40, 0, 0, 100, 100, 100]
        self.finger_control(finger_data)

    def finger_gesture2(self):
        """重置手指位置(内收式)"""
        finger_data = [100, 0, 0, 0, 100, 100]
        self.finger_control(finger_data)

    def finger_gesture3(self):
        """重置手指位置(两指夹)"""
        finger_data = [0, 50, 0, 0, 100, 100]
        self.finger_control(finger_data)

    def finger_gesture4(self):
        """重置手指位置(两指捏)"""
        finger_data = [0, 90, 0, 0, 0, 0]
        self.finger_control(finger_data)
        time.sleep(0.5)
        finger_data = [60, 90, 60, 0, 0, 0]
        self.finger_control(finger_data)

    def finger_gesture5(self):
        """重置手指位置(鼠标)"""
        finger_data = [0, 45, 20, 0, 20, 100]
        self.finger_control(finger_data)

    def finger_gesture6(self):
        """重置手指位置(兔子头手势)"""
        finger_data = [100, 80, 0, 100, 100, 0]
        self.finger_control(finger_data)

    def finger_gesture7(self):
        """重置手指位置(三指捏)"""
        finger_data = [63, 100, 56, 68, 0, 0]
        self.finger_control(finger_data)

    def finger_gesture8(self):
        """重置手指位置(托夹式)"""
        finger_data = [100, 100, 0, 0, 0, 0]
        self.finger_control(finger_data)

    def finger_gesture9(self):
        """重置手指位置(食指弹)"""
        finger_data = [0, 100, 100, 0, 0, 0]
        self.finger_control(finger_data)
        time.sleep(1)
        finger_data = [100, 100, 100, 0, 0, 0]
        self.finger_control(finger_data)
        time.sleep(1)
        finger_data = [100, 100, 0, 0, 0, 0]
        self.finger_control(finger_data)
        time.sleep(0.5)
        finger_data = [0, 100, 0, 0, 0, 0]
        self.finger_control(finger_data)

    def finger_gesture10(self):
        """重置手指位置(中指弹)"""
        finger_data = [0, 100, 0, 100, 0, 0]
        self.finger_control(finger_data)
        time.sleep(1)
        finger_data = [100, 100, 0, 100, 0, 0]
        self.finger_control(finger_data)
        time.sleep(1)
        finger_data = [100, 100, 0, 0, 0, 0]
        self.finger_control(finger_data)
        time.sleep(0.5)
        finger_data = [0, 100, 0, 0, 0, 0]
        self.finger_control(finger_data)

    def finger_gesture11(self):
        """重置手指位置(弯钩9)"""
        finger_data = [80, 0, 50, 100, 100, 100]
        self.finger_control(finger_data)

    def finger_gesture12(self):
        """重置手指位置(666)"""
        finger_data = [20, 0, 100, 100, 100, 0]
        self.finger_control(finger_data)

    def finger_reset(self):
        """重置手指位置(完全张开)"""
        finger_data = [0, 0, 0, 0, 0, 0]
        self.finger_control(finger_data)

    def finger_ball(self):
        """重置手指位置(完全张开)"""
        finger_data = [100, 100, 100, 100, 100, 100]
        self.finger_control(finger_data)

    def finger_water(self):
        """重置手指位置(完全张开)"""
        finger_data = [100, 100, 100, 100, 100, 100]
        self.finger_control(finger_data)

    def finger_water2(self):
        """重置手指位置(完全张开)"""
        finger_data = [0, 100, 0, 0, 0, 0]
        self.finger_control(finger_data)

    def finger_led1(self):
        """重置手指位置(完全张开)"""
        finger_data = [0, 90, 0, 0, 0, 0]
        self.finger_control(finger_data)

    def finger_led2(self):
        """重置手指位置(完全张开)"""
        finger_data = [40, 80, 40, 40, 40, 30]
        self.finger_control(finger_data)

    def finger_led3(self):
        """重置手指位置(完全张开)"""
        finger_data = [80, 80, 90, 90, 90, 90]
        self.finger_control(finger_data)

    def finger_pen(self):
        """握笔姿势（笔杆夹在拇指与食指之间、中指托住；数值按实际笔杆粗细微调）"""
        finger_data = [0, 90, 100, 100, 100, 100]
        self.finger_control(finger_data)

    def finger_pen1(self):
        """握笔姿势（笔杆夹在拇指与食指之间、中指托住；数值按实际笔杆粗细微调）"""
        finger_data = [100, 90, 100, 100, 100, 100]
        self.finger_control(finger_data)

    def finger_paper(self):
        """重置手指位置(完全张开)"""
        finger_data = [1, 100, 20, 20, 20, 20]
        self.finger_control(finger_data)
