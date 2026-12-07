import time
from robotic_arm_package.robotic_arm import *

arm = Arm(RM65, '192.168.1.18')
arm.Close_Modbus_Mode(port=1, block=True)
arm.Set_Modbus_Mode(port=1, baudrate=460800, timeout=20, block=True)
device = 126
# hand_side = 'Left'
# if hand_side == 'Left':
#     arm.Write_Single_Register(port=1, address=901, data=2, device=device, block=True)  # 2-LeftHand
# if hand_side == 'Right':
#     arm.Write_Single_Register(port=1, address=901, data=1, device=device, block=True)  # 1-RightHand


def finger_control(finger_data: list):
    single_data = [0] * 12
    for finger in range(len(finger_data)):
        single_data[finger * 2 + 0] = int(finger_data[finger] // 256)
        single_data[finger * 2 + 1] = int(finger_data[finger] % 256)
    print(single_data)
    arm.Write_Registers(port=1, address=1010, num=6, single_data=single_data, device=device, block=True)
    time.sleep(1)


# def finger_control(finger_data, expect_time, finger_num):
#     register_num = finger_num * 2
#     single_data = [0] * register_num * 2
#     for finger in range(len(finger_data)):
#         single_data[finger * 4 + 0] = int(finger_data[finger] // 256)
#         single_data[finger * 4 + 1] = int(finger_data[finger] % 256)
#         single_data[finger * 4 + 2] = int(expect_time[finger] // 256)
#         single_data[finger * 4 + 3] = int(expect_time[finger] % 256)
#     print(single_data)
#     arm.Write_Registers(port=1, address=1010, num=register_num, single_data=single_data, device=device, block=True)


def finger_control_speed(expect_time: list):
    for finger in range(len(expect_time)):
        arm.Write_Single_Register(port=1, address=1011 + 2 * finger, data=expect_time[finger], device=device,
                                  block=True)


def main():
    # finger_num = 1
    # # # control hand
    # expect_time = [100] * 3
    # # finger_control_speed(expect_time)
    # while True:
        # finger_data = [500] * finger_num  # hand close
        # finger_control(finger_data, expect_time, finger_num)
        # time.sleep(1)
        # finger_data = [1] * finger_num  # hand open
        # finger_control(finger_data, expect_time, finger_num)
        # time.sleep(1)

    # finger_data = [1, 1, 1, 1, 1, 1]
    # finger_control(finger_data)
    # finger_data = [1, 1, 1, 1, 1, 1]
    # finger_control(finger_data)
    finger_data = [440, 840, 570, 650, 850, 990]
    finger_control(finger_data)

        # finger_data = [1, 1, 1, 1, 1, 1]
        # finger_control(finger_data)
        # finger_data = [1, 600, 1, 1, 1, 1]
        # finger_control(finger_data)
        # finger_data = [400, 600, 500, 500, 500, 500]
        # finger_control(finger_data)
        # input()
        # finger_data = [500, 600, 700, 600, 600, 600]
        # finger_control(finger_data)
        # time.sleep(2)
        # finger_data = [1, 1, 1, 1, 1, 1]  # hand open
        # finger_control(finger_data)
        # time.sleep(2)


if __name__ == "__main__":
    main()
