from pathlib import Path
from robotic_arm_package.robotic_arm import *
import yaml

with open(str(Path(__file__).with_name('settings.yaml')), 'r') as f:
    settings_config = yaml.load(f, Loader=yaml.FullLoader)
ArmVelocity = settings_config['ArmVelocity']
ArmVelocityFire = settings_config['ArmVelocityFire']
LeftHandSide = settings_config['LeftHandSide']
RoboticLeftArmIP = settings_config['RoboticLeftArmIP']
RightHandSide = settings_config['RightHandSide']
RoboticRightArmIP = settings_config['RoboticRightArmIP']

InitialPoseLeft = settings_config['InitialPoseLeft']
# InitialPoseRight = settings_config['InitialPoseRight']
MiddlePoseLeft = settings_config['MiddlePoseLeft']
ENDPoseLeft = settings_config['ENDPoseLeft']
MiddlePoseRight = settings_config['MiddlePoseRight']
NextPoseRight = settings_config['NextPoseRight']
ThenPoseRight = settings_config['ThenPoseRight']
Then1PoseRight = settings_config['Then1PoseRight']
Then2PoseRight = settings_config['Then2PoseRight']
EndPoseRight = settings_config['EndPoseRight']

dumbbell1Right = settings_config['dumbbell1Right']
dumbbell2Right = settings_config['dumbbell2Right']
dumbbell3Right = settings_config['dumbbell3Right']

paper1Right = settings_config['paper1Right']
paper2Right = settings_config['paper2Right']
paper3Right = settings_config['paper3Right']
paper4Right = settings_config['paper4Right']

text1 = settings_config['text1']
text2 = settings_config['text2']
text3 = settings_config['text3']
text4 = settings_config['text4']
text5 = settings_config['text5']
text6 = settings_config['text6']
text11 = settings_config['text11']
text22 = settings_config['text22']
text33 = settings_config['text33']
text44 = settings_config['text44']
text55 = settings_config['text55']
text66 = settings_config['text66']
text15 = settings_config['text15']
text111 = settings_config['text111']
text222 = settings_config['text222']
text333 = settings_config['text333']

gesture1 = settings_config['gesture1']
gesture2 = settings_config['gesture2']
led = settings_config['led']
led0 = settings_config['led0']
led1 = settings_config['led1']
led2 = settings_config['led2']
led3 = settings_config['led3']
led4 = settings_config['led4']
led5 = settings_config['led5']
led6 = settings_config['led6']
water = settings_config['water']
water1 = settings_config['water1']
water2 = settings_config['water2']
water3 = settings_config['water3']

saomiaoLeft1 = settings_config['saomiao1']
saomiaoLeft2 = settings_config['saomiao2']
saomiaoLeft3 = settings_config['saomiao3']
saomiaoLeft4 = settings_config['saomiao4']
saomiaoLeft5 = settings_config['saomiao5']
saomiaoLeft6 = settings_config['saomiao6']

saomiaoLeft35 = settings_config['saomiao35']
saomiaoRight35 = settings_config['saomiaoR35']

saomiaoRight1 = settings_config['saomiaoR1']
saomiaoRight2 = settings_config['saomiaoR2']
saomiaoRight3 = settings_config['saomiaoR3']
saomiaoRight4 = settings_config['saomiaoR4']
xuan = settings_config['xuan']
ZeroJoint = settings_config['ZeroJoint']  # 机械臂零点关节角度
class ArmHand:
    
    def __init__(self, hand_side):
        self.baudrate = 460800

        if hand_side == LeftHandSide:
            self.hand_side = LeftHandSide
            self.device = 126 
            self.arm = Arm(RML63_II, RoboticLeftArmIP)
            self.arm.Close_Modbus_Mode(port=1, block=True)
            self.arm.Set_Modbus_Mode(port=1, baudrate=460800, timeout=20, block=True)
            self.arm.Write_Single_Register(port=1, address=901, data=2, device=self.device, block=True)  # 使用self.device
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

    def enable_turbo_mode(self):
        """开启Turbo模式掉电后会自动关闭"""
        self.arm.Write_Single_Register(
            port=1,
            address=1065,  # Turbo模式寄存器地址
            data=1,        # 1=开启，0=关闭
            device=self.device,
            block=True
        )
        print("Turbo模式已开启，掉电后需要重开")

    def finger_speed(self, speed_data):
        """
        使用快速位置控制模式控制手指
        finger_data: 包含6个百分比值的列表 [拇指根, 拇指尖, 食指, 中指, 无名指, 小指]
                     每个值应在0-100范围内，表示手指位置的百分比
        """
        if len(speed_data) != 6:
            raise ValueError("速度数据必须包含6个值 [拇指Flex, 拇指Aux, 食指, 中指, 无名指, 小指]")
        
        # 设置每个手指的速度寄存器
        for i, speed in enumerate(speed_data):
            # 确保速度值在有效范围内
            validated_speed = max(-100, min(100, int(speed)))
            # 计算寄存器地址 (1040 + i)
            self.arm.Write_Single_Register(
                port=127, 
                address=1040 + i, 
                data=validated_speed, 
                device=1, 
                block=True
            )
        time.sleep(0.1)  

    def loose_ball(self):
        if self.hand_side == LeftHandSide:
            finger_data = [1, 100, 1, 1, 1, 1]
            self.finger_control(finger_data)
        elif self.hand_side == RightHandSide:
            finger_data = [1, 100, 1, 1, 1, 1]
            self.finger_control(finger_data)

    def move_initial(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=InitialPoseLeft, v=ArmVelocity, r=0, trajectory_connect=0, block=True)
        # elif self.hand_side == RightHandSide:
        #     self.arm.Movel_Cmd(pose=InitialPoseRight, v=ArmVelocity, r=0, trajectory_connect=0, block=True)
    def move_initial1(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=MiddlePoseLeft, v=100, r=0, trajectory_connect=0, block=True)
    def move_initial2(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=ENDPoseLeft, v=100, r=0, trajectory_connect=0, block=True)

    def text(self):
        if self.hand_side == LeftHandSide:
            self.arm.Joint_Step_Cmd(num=6, step=-90, v=ArmVelocity, block=True)
        # elif self.hand_side == RightHandSide:
        #     self.arm.Joint_Step_Cmd(num=6, step=-90, v=ArmVelocity, block=True)


    def move_middle(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=MiddlePoseLeft, v=ArmVelocity, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=MiddlePoseRight, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def move_next(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=MiddlePoseLeft, v=ArmVelocity, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=NextPoseRight, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def move_then(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=MiddlePoseLeft, v=ArmVelocity, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=ThenPoseRight, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def move_then1(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=MiddlePoseLeft, v=ArmVelocity, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=Then1PoseRight, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def move_then2(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=MiddlePoseLeft, v=ArmVelocity, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=Then2PoseRight, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def move_end(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=MiddlePoseLeft, v=ArmVelocity, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=EndPoseRight, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    #抓A4纸
    def move_paper1(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=MiddlePoseLeft, v=ArmVelocity, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=paper1Right, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def move_paper2(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=MiddlePoseLeft, v=ArmVelocity, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=paper2Right, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def move_paper3(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=MiddlePoseLeft, v=ArmVelocity, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=paper3Right, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def move_paper4(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=MiddlePoseLeft, v=ArmVelocity, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=paper4Right, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def saomiao1(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=saomiaoLeft1, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=saomiaoRight1, v=20, r=0, trajectory_connect=0, block=True)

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

    def saomiao35(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=saomiaoLeft35, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=saomiaoRight35, v=30, r=0, trajectory_connect=0, block=True)

    def saomiao4(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=saomiaoLeft4, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=saomiaoRight4, v=30, r=0, trajectory_connect=0, block=True)

    def xuan(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=saomiaoLeft1, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=xuan, v=20, r=0, trajectory_connect=0, block=True)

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

    def led1(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=led1, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=led1, v=20, r=0, trajectory_connect=0, block=True)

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
    def led6(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=led6, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=led6, v=20, r=0, trajectory_connect=0, block=True)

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

    def text1(self):
        if self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=text1, v=20, r=0, trajectory_connect=0, block=True)
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=text1, v=15, r=0, trajectory_connect=0, block=True)
    def text2(self):
        if self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=text2, v=20, r=0, trajectory_connect=0, block=True)
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=text2, v=15, r=0, trajectory_connect=0, block=True)

    def text3(self):
        if self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=text3, v=10, r=0, trajectory_connect=0, block=True)
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=text3, v=15, r=0, trajectory_connect=0, block=True)
    def text4(self):
        if self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=text4, v=10, r=0, trajectory_connect=0, block=True)
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=text4, v=15, r=0, trajectory_connect=0, block=True)
    def text5(self):
        if self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=text5, v=10, r=0, trajectory_connect=0, block=True)
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=text5, v=15, r=0, trajectory_connect=0, block=True)

    def text6(self):
        if self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=text6, v=10, r=0, trajectory_connect=0, block=True)
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=text6, v=15, r=0, trajectory_connect=0, block=True)

    def text11(self):
        if self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=text11, v=20, r=0, trajectory_connect=0, block=True)
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=text11, v=15, r=0, trajectory_connect=0, block=True)
    def text22(self):
        if self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=text22, v=20, r=0, trajectory_connect=0, block=True)
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=text22, v=15, r=0, trajectory_connect=0, block=True)

    def text33(self):
        if self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=text33, v=10, r=0, trajectory_connect=0, block=True)
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=text33, v=15, r=0, trajectory_connect=0, block=True)
    def text44(self):
        if self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=text44, v=10, r=0, trajectory_connect=0, block=True)
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=text44, v=15, r=0, trajectory_connect=0, block=True)
    def text55(self):
        if self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=text55, v=10, r=0, trajectory_connect=0, block=True)
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=text55, v=15, r=0, trajectory_connect=0, block=True)

    def text66(self):
        if self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=text66, v=10, r=0, trajectory_connect=0, block=True)
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=text66, v=15, r=0, trajectory_connect=0, block=True)

    def text111(self):
        if self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=text111, v=10, r=0, trajectory_connect=0, block=True)
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=text111, v=25, r=0, trajectory_connect=0, block=True)
    def text222(self):
        if self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=text222, v=10, r=0, trajectory_connect=0, block=True)
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=text222, v=15, r=0, trajectory_connect=0, block=True)

    def text333(self):
        if self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=text333, v=10, r=0, trajectory_connect=0, block=True)
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=text333, v=100, r=0, trajectory_connect=0, block=True)

    def text15(self):
        if self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=text15, v=10, r=0, trajectory_connect=0, block=True)
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=text15, v=10, r=0, trajectory_connect=0, block=True)

    def zero(self):
        self.arm.Movej_Cmd(joint=ZeroJoint, v=20, r=0, trajectory_connect=0, block=True)


    def clash1(self):
        """重置手指位置(完全闭合)"""
        finger_data = [40, 0, 100, 100, 100, 100]
        self.finger_control(finger_data)

    def clash2(self):
        """重置手指位置(完全闭合)"""
        finger_data = [100, 0, 100, 100, 100, 100]
        self.finger_control(finger_data)

    def finger_clash(self):
        """重置手指位置(完全闭合)"""
        finger_data = [50, 80, 50, 0, 0, 0]
        self.finger_control(finger_data)

    def finger_clash2(self):
        """重置手指位置(完全闭合)"""
        finger_data = [60, 80, 60, 0, 0, 0]
        self.finger_control(finger_data)

    def finger_clash3(self):
        """重置手指位置(完全闭合)"""
        finger_data = [60, 40, 60, 0, 0, 0]
        self.finger_control(finger_data)

    def finger_clash4(self):
        """重置手指位置(完全闭合)"""
        finger_data = [60, 100, 60, 0, 0, 0]
        self.finger_control(finger_data)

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

    def finger_led4(self):
        """重置手指位置(完全张开)"""
        finger_data = [0, 10, 0, 0, 0, 0]
        self.finger_control(finger_data)
    
    def fin_text1(self):
        """重置手指位置(完全张开)"""
        finger_data = [0, 100, 100, 100, 100, 100]
        self.finger_control(finger_data)

    def fin_text2(self):
        """重置手指位置(完全张开)"""
        finger_data = [0, 100, 0, 0, 0, 0]
        self.finger_control(finger_data)

    def fin_text3(self):
        """重置手指位置(完全张开)"""
        finger_data = [100, 100, 100, 100, 0, 0]
        self.finger_control(finger_data)

    def finger_paper(self):
        """重置手指位置(完全张开)"""
        finger_data = [100, 100, 100, 0, 0, 0]
        self.finger_control(finger_data)

    def zero(self):
        self.arm.Movej_Cmd(joint=ZeroJoint, v=20, r=0, trajectory_connect=0, block=True)

    def finger_text1(self):
        """重置手指位置(完全张开)"""
        finger_data = [1, 100, 0, 0, 0,0]
        self.finger_control(finger_data)
    def finger_text2(self):
        """重置手指位置(完全张开)"""
        finger_data = [90, 100, 90, 90, 100,100]
        self.finger_control(finger_data)

    def finger_text3(self):
        """重置手指位置(完全张开)"""
        finger_data = [0, 100, 20, 30, 30,20]
        self.finger_control(finger_data)