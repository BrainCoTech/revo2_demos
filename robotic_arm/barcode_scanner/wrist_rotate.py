from pathlib import Path
import time

import yaml

from robotic_arm_package.robotic_arm import *

with open(Path(__file__).with_name('settings.yaml'), 'r') as f:
    settings_config = yaml.load(f, Loader=yaml.FullLoader)
ArmIP = settings_config['RoboticLeftArmIP']
ArmVelocity = settings_config['ArmVelocity']
arm = Arm(RM65, ArmIP)


def arm_control():
    arm.Joint_Step_Cmd(num=6, step=90, v=ArmVelocity, block=True)
    time.sleep(1)
    arm.Joint_Step_Cmd(num=6, step=-90, v=ArmVelocity, block=True)
    time.sleep(1)


if __name__ == "__main__":
    arm_control()
