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

grapes1 = settings_config['grapes1']
grapes2 = settings_config['grapes2']
grapes3 = settings_config['grapes3']
grapes4 = settings_config['grapes4']
grapes5 = settings_config['grapes5']
grapes55 = settings_config['grapes55']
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

scan_barcodeLeft1 = settings_config['scan_barcode1']
scan_barcodeLeft2 = settings_config['scan_barcode2']
scan_barcodeLeft3 = settings_config['scan_barcode3']
scan_barcodeLeft4 = settings_config['scan_barcode4']
scan_barcodeLeft5 = settings_config['scan_barcode5']
scan_barcodeLeft6 = settings_config['scan_barcode6']

scan_barcodeLeft35 = settings_config['scan_barcode35']
scan_barcodeRight35 = settings_config['scan_barcodeR35']

scan_barcodeRight1 = settings_config['scan_barcodeR1']
scan_barcodeRight2 = settings_config['scan_barcodeR2']
scan_barcodeRight3 = settings_config['scan_barcodeR3']
scan_barcodeRight4 = settings_config['scan_barcodeR4']
xuan = settings_config['xuan']

class ArmHand:
    
    def __init__(self, hand_side):
        self.baudrate = 460800
        self.device = 127
        # 电容式触觉寄存器地址
        self.CAPACITIVE_REGISTERS = {
            'finger_switch': {'thumb': 4000, 'index': 4001, 'middle': 4002, 'ring': 4003, 'pinky': 4004},
            'finger_reset': {'thumb': 4005, 'index': 4006, 'middle': 4007, 'ring': 4008, 'pinky': 4009},
            'finger_calibration': {'thumb': 4010, 'index': 4011, 'middle': 4012, 'ring': 4013, 'pinky': 4014},
            'finger_version': {'thumb': 4100, 'index': 4110, 'middle': 4120, 'ring': 4130, 'pinky': 4140},
            'multi_force': 4200,           # 30字节，15个寄存器
            'multi_proximity': 4215,       # 20字节，10个寄存器
            'multi_status': 4225,          # 10字节，5个寄存器
            'single_sensor_data': {
                'thumb': 4250, 'index': 4256, 'middle': 4262, 'ring': 4268, 'pinky': 4274  # 各12字节，6个寄存器
            },
            'raw_data': {
                'thumb': 4300, 'index': 4312, 'middle': 4324, 'ring': 4336, 'pinky': 4348  # 各24字节，12个寄存器
            }
        }
        
        # 压力感知式寄存器地址
        self.PRESSURE_REGISTERS = {
            'data_type': 6000,
            'five_finger_force': 6005,     # 10字节，5个寄存器
            'tactile_data': {
                'thumb': 6010, 'index': 6019, 'middle': 6028, 'ring': 6037, 'pinky': 6046  # 各18字节，9个寄存器
            },
            'firmware_version': {
                'thumb': 6070, 'index': 6080, 'middle': 6090, 'ring': 6100, 'pinky': 6110  # 各10字节，5个寄存器
            },
            'finger_switch': {
                'thumb': 6130, 'index': 6131, 'middle': 6132, 'ring': 6133, 'pinky': 6134
            }
        }

        if hand_side == LeftHandSide:
            self.hand_side = LeftHandSide
            self.arm = Arm(RM65, RoboticLeftArmIP)
            self.arm.Close_Modbus_Mode(port=1, block=True)
            self.arm.Set_Modbus_Mode(port=1, baudrate=460800, timeout=20, block=True)
            self.arm.Write_Single_Register(port=1, address=901, data=1, device=self.device, block=True)  # left hand
        elif hand_side == RightHandSide:
            self.hand_side = RightHandSide
            self.arm = Arm(RM65, RoboticRightArmIP)
            self.arm.Close_Modbus_Mode(port=1, block=True)
            self.arm.Set_Modbus_Mode(port=1, baudrate=460800, timeout=20, block=True)
            self.arm.Write_Single_Register(port=1, address=901, data=2, device=self.device, block=True)  # right hand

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

    def finger_speed_control(self, speed_data: list, normalized=True):
        """
        使用速度控制模式控制手指
        speed_data: 包含6个速度值的列表 [大拇指Flex, 大拇指Aux, 食指, 中指, 无名指, 小指]
        normalized: 是否为归一化模式，True表示使用-1000-1000范围，False表示使用物理单位(°/s)
        """
        if len(speed_data) != 6:
            raise ValueError("speed_data 必须包含6个值")
        
        # 检查速度值范围
        if normalized:
            for i, speed in enumerate(speed_data):
                if speed < -1000 or speed > 1000:
                    raise ValueError(f"手指 {i} 的速度值超出归一化范围 (-1000-1000): {speed}")
        else:
            # 物理单位模式，范围取决于最大最小速度（需要根据实际情况调整检查）
            # 这里只做基本检查，实际范围需要根据硬件规格确定
            pass
            
        # 写入速度控制寄存器（1034-1039）
        self.arm.Write_Registers(
            port=1,
            address=1034,            # 起始寄存器地址
            num=6,                   # 写入6个寄存器
            single_data=speed_data,  # 速度值列表
            device=self.device,      # Modbus设备地址
            block=True               # 阻塞模式
        )
        time.sleep(0.1)

    def finger_current_control(self, current_data: list, normalized=True):
        """
        使用电流控制模式控制手指
        current_data: 包含6个电流值的列表 [大拇指Flex, 大拇指Aux, 食指, 中指, 无名指, 小指]
        normalized: 是否为归一化模式，True表示使用-100-100范围，False表示使用物理单位(mA)
        """
        if len(current_data) != 6:
            raise ValueError("current_data 必须包含6个值")
        
        # 检查电流值范围
        if normalized:
            for i, current in enumerate(current_data):
                if current < -100 or current > 100:
                    raise ValueError(f"手指 {i} 的电流值超出归一化范围 (-100-100): {current}")
        else:
            pass
            
        # 写入电流控制寄存器（1040-1045）
        self.arm.Write_Registers(
            port=1,
            address=1040+i,             # 起始寄存器地址
            num=6,                    # 写入6个寄存器
            single_data=current_data, # 电流值列表
            device=self.device,       # Modbus设备地址
            block=True                # 阻塞模式
        )
        time.sleep(0.1)

    def finger_pwm_control(self, pwm_data: list):
        """
        使用PWM控制模式控制手指
        pwm_data: 包含6个PWM值的列表 [大拇指Flex, 大拇指Aux, 食指, 中指, 无名指, 小指]
                  每个值应在-1000到1000范围内
        """
        if len(pwm_data) != 6:
            raise ValueError("pwm_data 必须包含6个值")
        
        # 检查PWM值范围
        for i, pwm in enumerate(pwm_data):
            if pwm < -1000 or pwm > 1000:
                raise ValueError(f"手指 {i} 的PWM值超出范围 (-1000-1000): {pwm}")
            
        # 写入PWM控制寄存器（1046-1051）
        self.arm.Write_Registers(
            port=1,
            address=1046,          # 起始寄存器地址
            num=6,                 # 写入6个寄存器
            single_data=pwm_data,  # PWM值列表
            device=self.device,    # Modbus设备地址
            block=True             # 阻塞模式
        )
        time.sleep(0.1)
        
    def stop_all_fingers(self):
        zero_velocities = [100, 100, 100, 100, 100, 100]
        self.finger_current_control(zero_velocities)

    # 高级手指控制函数
    def grasp_object(self, grasp_strength=800, grasp_speed=500, hold_current=30):
        """
        抓取物体高级函数
        :param grasp_strength: 抓取力度 (0-1000)
        :param grasp_speed: 抓取速度 (1-1000)
        :param hold_current: 保持电流 (-100到100)
        """
        # 设置所有手指的位置和速度进行抓取
        positions = {
            'thumb_flex': grasp_strength,
            'thumb_aux': grasp_strength,
            'index': grasp_strength,
            'middle': grasp_strength,
            'ring': grasp_strength,
            'pinky': grasp_strength
        }
        
        velocities = {
            'thumb_flex': grasp_speed,
            'thumb_aux': grasp_speed,
            'index': grasp_speed,
            'middle': grasp_speed,
            'ring': grasp_speed,
            'pinky': grasp_speed
        }
        
        # 执行抓取
        self.set_all_fingers_position_velocity(positions, velocities)
        time.sleep(1.0)  # 等待抓取完成
        
        # 切换到电流控制保持抓取力
        currents = {
            'thumb_flex': hold_current,
            'thumb_aux': hold_current,
            'index': hold_current,
            'middle': hold_current,
            'ring': hold_current,
            'pinky': hold_current
        }
        
        self.set_all_fingers_current(currents)
        return True

    def release_object(self, release_speed=300):
        """
        释放物体
        :param release_speed: 释放速度 (负值表示松开方向)
        """
        # 使用速度控制快速松开
        velocities = {
            'thumb_flex': -release_speed,
            'thumb_aux': -release_speed,
            'index': -release_speed,
            'middle': -release_speed,
            'ring': -release_speed,
            'pinky': -release_speed
        }
        
        self.set_all_fingers_velocity(velocities)
        time.sleep(1.0)  # 等待释放完成
        
        # 停止所有手指运动
        stop_velocities = {finger: 0 for finger in velocities.keys()}
        self.set_all_fingers_velocity(stop_velocities)
        return True

    def gentle_grasp_with_tactile_feedback(self, max_force_threshold=200, tactile_type='capacitive'):
        """
        带触觉反馈的轻柔抓取
        :param max_force_threshold: 最大允许力度阈值
        :param tactile_type: 触觉类型 ('capacitive' 或 'pressure')
        """
        # 初始化触觉系统
        self.init_tactile_system(tactile_type)
        
        # 缓慢接近物体
        slow_speed = 100
        positions = {finger: 1000 for finger in self.FINGER_CONTROL_REGISTERS['position_velocity'].keys()}
        velocities = {finger: slow_speed for finger in self.FINGER_CONTROL_REGISTERS['position_velocity'].keys()}
        
        # 分步抓取，每步检查触觉反馈
        step_size = 100
        max_position = 800  # 最大抓取位置
        
        for step in range(0, max_position, step_size):
            current_positions = {finger: step for finger in positions.keys()}
            self.set_all_fingers_position_velocity(current_positions, velocities)
            time.sleep(0.5)
            
            # 检查触觉反馈
            if self.check_tactile_contact(tactile_type, max_force_threshold):
                print(f"检测到接触，停止在位置 {step}")
                break
        
        return True

    # 电容式触觉控制函数
    def capacitive_tactile_switch(self, finger, state):
        """控制电容式触觉开关"""
        if finger not in self.CAPACITIVE_REGISTERS['finger_switch']:
            raise ValueError(f"无效的手指: {finger}")
        
        address = self.CAPACITIVE_REGISTERS['finger_switch'][finger]
        return self.arm.Write_Single_Register(port=1, address=address, data=state, device=self.device, block=True)

    def capacitive_tactile_reset(self, finger):
        """复位电容式触觉传感器"""
        if finger not in self.CAPACITIVE_REGISTERS['finger_reset']:
            raise ValueError(f"无效的手指: {finger}")
        
        address = self.CAPACITIVE_REGISTERS['finger_reset'][finger]
        return self.arm.Write_Single_Register(port=1, address=address, data=1, device=self.device, block=True)

    def capacitive_tactile_calibration(self, finger):
        """电容式触觉参数校准"""
        if finger not in self.CAPACITIVE_REGISTERS['finger_calibration']:
            raise ValueError(f"无效的手指: {finger}")
        
        address = self.CAPACITIVE_REGISTERS['finger_calibration'][finger]
        return self.arm.Write_Single_Register(port=1, address=address, data=1, device=self.device, block=True)

    # 压力感知式触觉控制函数
    def pressure_tactile_switch(self, finger, state):
        """控制压力感知式触觉开关"""
        if finger not in self.PRESSURE_REGISTERS['finger_switch']:
            raise ValueError(f"无效的手指: {finger}")
        
        address = self.PRESSURE_REGISTERS['finger_switch'][finger]
        return self.arm.Write_Single_Register(port=1, address=address, data=state, device=self.device, block=True)

    def set_pressure_data_type(self, data_type):
        """设置压力感知数据类型: 0-原始值, 1-标定值"""
        if data_type not in [0, 1]:
            raise ValueError("数据类型必须是 0(原始值) 或 1(标定值)")
        
        address = self.PRESSURE_REGISTERS['data_type']
        return self.arm.Write_Single_Register(port=1, address=address, data=data_type, device=self.device, block=True)

    # 批量控制函数
    def enable_all_capacitive_tactile(self, state):
        """启用/禁用所有电容式触觉传感器"""
        results = []
        for finger in self.CAPACITIVE_REGISTERS['finger_switch'].keys():
            result = self.capacitive_tactile_switch(finger, state)
            results.append(result)
            time.sleep(0.01)  # 短暂延时
        return all(results)

    def enable_all_pressure_tactile(self, state):
        """启用/禁用所有压力感知式触觉传感器"""
        results = []
        for finger in self.PRESSURE_REGISTERS['finger_switch'].keys():
            result = self.pressure_tactile_switch(finger, state)
            results.append(result)
            time.sleep(0.01)
        return all(results)

    def reset_all_capacitive_tactile(self):
        """复位所有电容式触觉传感器"""
        results = []
        for finger in self.CAPACITIVE_REGISTERS['finger_reset'].keys():
            result = self.capacitive_tactile_reset(finger)
            results.append(result)
            time.sleep(0.01)
        return all(results)

    def calibrate_all_capacitive_tactile(self):
        """校准所有电容式触觉传感器"""
        results = []
        for finger in self.CAPACITIVE_REGISTERS['finger_calibration'].keys():
            result = self.capacitive_tactile_calibration(finger)
            results.append(result)
            time.sleep(0.01)
        return all(results)

    # 读取保持寄存器数据函数
    def _read_holding_register(self, address):
        """读取单个保持寄存器"""
        tag, value = self.arm.Get_Read_Holding_Registers(
            port=1, address=address, device=self.device
        )
        if tag == 0:
            return value
        else:
            print(f"读取保持寄存器失败，地址: {address}, 错误码: {tag}")
            return None

    def _read_multiple_holding_registers(self, address, num_registers):
        """读取多个保持寄存器"""
        if num_registers <= 0:
            return []
        
        # 使用批量读取函数（如果可用且数量合适）
        if 2 <= num_registers <= 12:
            tag, data = self.arm.Read_Multiple_Holding_Registers(
                port=1, address=address, num=num_registers, device=self.device
            )
            if tag == 0:
                # 将字节数据转换为uint16数组
                result = []
                for i in range(0, len(data), 2):
                    if i+1 < len(data):
                        value = (data[i] << 8) | data[i+1]
                        result.append(value)
                return result
            else:
                print(f"批量读取保持寄存器失败，地址: {address}, 错误码: {tag}")
        
        # 如果批量读取失败或数量不合适，使用单个读取
        result = []
        for i in range(num_registers):
            value = self._read_holding_register(address + i)
            if value is not None:
                result.append(value)
            else:
                break
            time.sleep(0.005)  # 短暂延时
        return result if len(result) == num_registers else None

    # 读取输入寄存器数据函数
    def _read_input_register(self, address):
        """读取单个输入寄存器"""
        tag, value = self.arm.Get_Read_Input_Registers(
            port=1, address=address, device=self.device
        )
        if tag == 0:
            return value
        else:
            print(f"读取输入寄存器失败，地址: {address}, 错误码: {tag}")
            return None

    def _read_multiple_input_registers(self, address, num_registers):
        """读取多个输入寄存器"""
        result = []
        for i in range(num_registers):
            value = self._read_input_register(address + i)
            if value is not None:
                result.append(value)
            else:
                break
            time.sleep(0.005)  # 短暂延时
        return result if len(result) == num_registers else None

    # 电容式触觉数据读取函数
    def read_capacitive_multi_force(self):
        """读取多手指三维力数据 (15个uint16) - 输入寄存器"""
        address = self.CAPACITIVE_REGISTERS['multi_force']
        return self._read_multiple_input_registers(address, 15)

    def read_capacitive_multi_proximity(self):
        """读取多手指接近值 (10个uint16) - 输入寄存器"""
        address = self.CAPACITIVE_REGISTERS['multi_proximity']
        return self._read_multiple_input_registers(address, 10)

    def read_capacitive_multi_status(self):
        """读取多手指触觉状态 (5个uint16) - 输入寄存器"""
        address = self.CAPACITIVE_REGISTERS['multi_status']
        return self._read_multiple_input_registers(address, 5)

    def read_capacitive_single_sensor_data(self, finger):
        """读取单个手指的三维力、接近值、触觉状态 (6个uint16) - 输入寄存器"""
        if finger not in self.CAPACITIVE_REGISTERS['single_sensor_data']:
            raise ValueError(f"无效的手指: {finger}")
        
        address = self.CAPACITIVE_REGISTERS['single_sensor_data'][finger]
        return self._read_multiple_input_registers(address, 6)

    def read_capacitive_raw_data(self, finger):
        """读取单个手指的触觉原始数据 (12个uint16) - 输入寄存器"""
        if finger not in self.CAPACITIVE_REGISTERS['raw_data']:
            raise ValueError(f"无效的手指: {finger}")
        
        address = self.CAPACITIVE_REGISTERS['raw_data'][finger]
        return self._read_multiple_input_registers(address, 12)

    def read_capacitive_finger_version(self, finger):
        """读取手指触觉版本信息 (10个uint16) - 输入寄存器"""
        if finger not in self.CAPACITIVE_REGISTERS['finger_version']:
            raise ValueError(f"无效的手指: {finger}")
        
        address = self.CAPACITIVE_REGISTERS['finger_version'][finger]
        version_data = self._read_multiple_input_registers(address, 10)
        
        if version_data:
            # 将uint16数组转换为字符串
            version_str = ''.join(chr((val >> 8) & 0xFF) + chr(val & 0xFF) for val in version_data)
            return version_str.strip('\x00')
        return None

    # 压力感知式触觉数据读取函数
    def read_pressure_five_finger_force(self):
        """读取五指指合力数据 (5个uint16) - 输入寄存器"""
        address = self.PRESSURE_REGISTERS['five_finger_force']
        return self._read_multiple_input_registers(address, 5)

    def read_pressure_tactile_data(self, finger):
        """读取压力感知式触觉数据 (9个uint16) - 输入寄存器"""
        if finger not in self.PRESSURE_REGISTERS['tactile_data']:
            raise ValueError(f"无效的手指: {finger}")
        
        address = self.PRESSURE_REGISTERS['tactile_data'][finger]
        return self._read_multiple_input_registers(address, 9)

    def read_pressure_firmware_version(self, finger):
        """读取压力感知式固件版本 (5个uint16) - 输入寄存器"""
        if finger not in self.PRESSURE_REGISTERS['firmware_version']:
            raise ValueError(f"无效的手指: {finger}")
        
        address = self.PRESSURE_REGISTERS['firmware_version'][finger]
        version_data = self._read_multiple_input_registers(address, 5)
        
        if version_data:
            # 将uint16数组转换为字符串
            version_str = ''.join(chr((val >> 8) & 0xFF) + chr(val & 0xFF) for val in version_data)
            return version_str.strip('\x00')
        return None

    # 高级触觉控制函数
    def init_tactile_system(self, tactile_type='capacitive'):
        """初始化触觉系统"""
        if tactile_type == 'capacitive':
            # 启用所有电容式触觉传感器
            self.enable_all_capacitive_tactile(1)
            time.sleep(0.1)
            # 复位所有传感器
            self.reset_all_capacitive_tactile()
            time.sleep(0.1)
        elif tactile_type == 'pressure':
            # 设置数据类型为标定值
            self.set_pressure_data_type(1)
            time.sleep(0.1)
            # 启用所有压力传感器
            self.enable_all_pressure_tactile(1)
            time.sleep(0.1)
        else:
            raise ValueError("触觉类型必须是 'capacitive' 或 'pressure'")

    def get_tactile_feedback(self, tactile_type='capacitive'):
        """获取触觉反馈数据"""
        feedback_data = {}
        
        if tactile_type == 'capacitive':
            # 读取多手指数据
            feedback_data['multi_force'] = self.read_capacitive_multi_force()
            feedback_data['multi_proximity'] = self.read_capacitive_multi_proximity()
            feedback_data['multi_status'] = self.read_capacitive_multi_status()
            
            # 读取每个手指的详细数据
            finger_data = {}
            for finger in ['thumb', 'index', 'middle', 'ring', 'pinky']:
                finger_data[finger] = self.read_capacitive_single_sensor_data(finger)
            feedback_data['finger_data'] = finger_data
            
        elif tactile_type == 'pressure':
            # 读取五指合力
            feedback_data['five_finger_force'] = self.read_pressure_five_finger_force()
            
            # 读取每个手指的压力数据
            pressure_data = {}
            for finger in ['thumb', 'index', 'middle', 'ring', 'pinky']:
                pressure_data[finger] = self.read_pressure_tactile_data(finger)
            feedback_data['pressure_data'] = pressure_data
            
        return feedback_data

    def check_tactile_contact(self, tactile_type='capacitive', threshold=100):
        """检查是否有触觉接触"""
        feedback = self.get_tactile_feedback(tactile_type)
        
        if tactile_type == 'capacitive' and 'multi_force' in feedback:
            # 检查三维力是否超过阈值
            forces = feedback['multi_force']
            if forces:
                # 计算总力或检查最大力
                max_force = max(forces) if forces else 0
                return max_force > threshold
                
        elif tactile_type == 'pressure' and 'five_finger_force' in feedback:
            # 检查五指合力是否超过阈值
            forces = feedback['five_finger_force']
            if forces:
                max_force = max(forces) if forces else 0
                return max_force > threshold
                
        return False

    def grab_with_tactile_feedback(self, finger_data, tactile_type='capacitive', sensitivity=50):
        """
        带触觉反馈的抓取功能
        sensitivity: 触觉灵敏度阈值 (0-100)
        """
        # 初始化触觉系统
        self.init_tactile_system(tactile_type)
        
        # 执行抓取动作
        self.finger_control(finger_data)
        
        # 等待触觉反馈
        time.sleep(0.5)
        
        # 检查触觉接触
        if self.check_tactile_contact(tactile_type, sensitivity):
            print("检测到物体接触，调整抓取力度")
            # 这里可以添加根据触觉反馈调整抓取力度的逻辑
        
        return True

    def grab_ball(self):
        """抓球动作，带触觉初始化"""
        # 初始化触觉系统
        self.init_tactile_system('capacitive')
        
        if self.hand_side == LeftHandSide:
            finger_data = [1, 990, 1, 1, 1, 1]
            self.finger_control(finger_data)
            finger_data = [990, 990, 990, 990, 200, 200]
            self.finger_control(finger_data)

    def get_tactile_system_info(self):
        """获取触觉系统信息"""
        system_info = {}
        
        # 获取电容式触觉版本信息
        capacitive_versions = {}
        for finger in ['thumb', 'index', 'middle', 'ring', 'pinky']:
            version = self.read_capacitive_finger_version(finger)
            if version:
                capacitive_versions[finger] = version
        system_info['capacitive_versions'] = capacitive_versions
        
        # 获取压力感知式固件版本
        pressure_versions = {}
        for finger in ['thumb', 'index', 'middle', 'ring', 'pinky']:
            version = self.read_pressure_firmware_version(finger)
            if version:
                pressure_versions[finger] = version
        system_info['pressure_versions'] = pressure_versions
        
        return system_info

    def grab_ball(self):
        if self.hand_side == LeftHandSide:
            finger_data = [1, 990, 1, 1, 1, 1]
            self.finger_control(finger_data)
            finger_data = [990, 990, 990, 990, 200, 200]
            self.finger_control(finger_data)
        elif self.hand_side == RightHandSide:
            finger_data = [1, 990, 1, 1, 1, 1]
            self.finger_control(finger_data)
            finger_data = [500, 990, 990, 990, 400, 400]
            self.finger_control(finger_data)

    def loose_ball(self):
        if self.hand_side == LeftHandSide:
            finger_data = [1, 100, 1, 1, 1, 1]
            self.finger_control(finger_data)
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

    def move_dumbbell1(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=MiddlePoseLeft, v=ArmVelocity, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=dumbbell1Right, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def move_dumbbell2(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=MiddlePoseLeft, v=ArmVelocity, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=dumbbell2Right, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def move_dumbbell3(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=MiddlePoseLeft, v=ArmVelocity, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=dumbbell3Right, v=ArmVelocity, r=0, trajectory_connect=0, block=True)

    def scan_barcode1(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=scan_barcodeLeft1, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=scan_barcodeRight1, v=20, r=0, trajectory_connect=0, block=True)

    def scan_barcode2(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=scan_barcodeLeft2, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=scan_barcodeRight2, v=30, r=0, trajectory_connect=0, block=True)

    def scan_barcode3(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=scan_barcodeLeft3, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=scan_barcodeRight3, v=30, r=0, trajectory_connect=0, block=True)

    def scan_barcode35(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=scan_barcodeLeft35, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=scan_barcodeRight35, v=30, r=0, trajectory_connect=0, block=True)

    def scan_barcode4(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=scan_barcodeLeft4, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=scan_barcodeRight4, v=30, r=0, trajectory_connect=0, block=True)

    def xuan(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=scan_barcodeLeft1, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=xuan, v=20, r=0, trajectory_connect=0, block=True)

    def water(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=scan_barcodeLeft1, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=water, v=20, r=0, trajectory_connect=0, block=True)

    def water1(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=scan_barcodeLeft1, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=water1, v=20, r=0, trajectory_connect=0, block=True)

    def water2(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=scan_barcodeLeft1, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=water2, v=20, r=0, trajectory_connect=0, block=True)

    def water3(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=scan_barcodeLeft1, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=water3, v=20, r=0, trajectory_connect=0, block=True)

    def led0(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=scan_barcodeLeft1, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=led0, v=30, r=0, trajectory_connect=0, block=True)

    def led1(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=scan_barcodeLeft1, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=led1, v=20, r=0, trajectory_connect=0, block=True)

    def led2(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=scan_barcodeLeft1, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=led2, v=20, r=0, trajectory_connect=0, block=True)

    def led3(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=scan_barcodeLeft1, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=led3, v=20, r=0, trajectory_connect=0, block=True)

    def led4(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=scan_barcodeLeft1, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=led4, v=20, r=0, trajectory_connect=0, block=True)

    def led5(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=scan_barcodeLeft1, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=led5, v=20, r=0, trajectory_connect=0, block=True)
    def led6(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=scan_barcodeLeft1, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=led6, v=20, r=0, trajectory_connect=0, block=True)

    def led(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=scan_barcodeLeft1, v=25, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=led, v=10, r=0, trajectory_connect=0, block=True)

    def clash1111(self):
        """重置手指位置(完全闭合)"""
        finger_data = [40, 0, 100, 100, 100, 100]
        self.finger_control(finger_data)

    def clash2222(self):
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

    def finger_scan_barcode(self):
        """重置手指位置(完全闭合)"""
        finger_data = [60, 60, 10, 90, 90, 90]
        self.finger_control(finger_data)

    def finger_scan_barcode1(self):
        """重置手指位置(完全闭合)"""
        finger_data = [60, 60, 80, 90, 90, 90]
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
        finger_data = [0, 100, 0, 0, 0, 0]
        self.finger_control(finger_data)

    def finger_led2(self):
        """重置手指位置(完全张开)"""
        finger_data = [40, 100, 40, 40, 40, 30]
        self.finger_control(finger_data)

    def finger_led3(self):
        """重置手指位置(完全张开)"""
        finger_data = [80, 80, 90, 90, 90, 90]
        self.finger_control(finger_data)

    def finger_led4(self):
        """重置手指位置(完全张开)"""
        finger_data = [0, 0, 0, 0, 0, 0]
        self.finger_control(finger_data)

    def grapes_finger(self):
        """重置手指位置(完全张开)"""
        finger_data = [100, 0, 100, 100, 100, 100]
        self.finger_control(finger_data)

    def grapes1(self):
        self.arm.Movel_Cmd(pose=grapes1, v=30, r=0, trajectory_connect=0, block=True)
    def grapes2(self):
        self.arm.Movel_Cmd(pose=grapes2, v=30, r=0, trajectory_connect=0, block=True)
    def grapes3(self):
        self.arm.Movel_Cmd(pose=grapes3, v=30, r=0, trajectory_connect=0, block=True)
    def grapes4(self):
        self.arm.Movel_Cmd(pose=grapes4, v=30, r=0, trajectory_connect=0, block=True)
    def grapes5(self):
        self.arm.Movel_Cmd(pose=grapes5, v=30, r=0, trajectory_connect=0, block=True)
    def grapes55(self):
        self.arm.Movel_Cmd(pose=grapes55, v=30, r=0, trajectory_connect=0, block=True)
