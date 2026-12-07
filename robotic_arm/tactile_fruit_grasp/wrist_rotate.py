import time
from robotic_arm_package.robotic_arm import *
from motion import ArmHand
import yaml

with open('wrist_rotate\settings1.yaml', 'r') as f:
    settings_config = yaml.load(f, Loader=yaml.FullLoader)
ArmIP = settings_config['ArmIP']
ArmVelocity = settings_config['ArmVelocity']
InitialJoint = settings_config['InitialJoint']
InitialJoint2 = settings_config['InitialJoint2']
InitialJoint3 = settings_config['InitialJoint3']
InitialJoint4 = settings_config['InitialJoint4']
arm = Arm(RM65, ArmIP)


def arm_control():
    arm.Joint_Step_Cmd(num=6, step=90, v=ArmVelocity, block=True)
    time.sleep(1)
    arm.Joint_Step_Cmd(num=6, step=-90, v=ArmVelocity, block=True)
    time.sleep(1)


def main():
    # arm.Movej_Cmd(joint=InitialJoint, v=10, r=0, trajectory_connect=0, block=True)
    # arm.Movej_Cmd(joint=InitialJoint2, v=10, r=0, trajectory_connect=0, block=True)
    # arm.Movej_Cmd(joint=InitialJoint3, v=10, r=0, trajectory_connect=0, block=True)
    # arm.Movej_Cmd(joint=InitialJoint4, v=10, r=0, trajectory_connect=0, block=True)

    # arm.Movej_Cmd(joint=InitialJoint5, v=10, r=0, trajectory_connect=0, block=True)
    # while True:
    #     arm_control()
    arm_control()

if __name__ == "__main__":
    main()
