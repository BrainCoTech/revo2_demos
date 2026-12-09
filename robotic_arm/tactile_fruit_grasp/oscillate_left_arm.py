from pathlib import Path
from arm_steps import ArmSteps
from concurrent.futures import ThreadPoolExecutor
import random
from robotic_arm_package.robotic_arm import Arm, RM65
import yaml

with open(str(Path(__file__).with_name('settings.yaml')), 'r') as f:
    settings_config = yaml.load(f, Loader=yaml.FullLoader)

class Robot:
    def __init__(self):
        self.arm = Arm(RM65, settings_config['RoboticLeftArmIP'])
        self.arm.Close_Modbus_Mode(port=1, block=True)
        self.steps = ArmSteps(self.arm)
        self.running = True

    def oscillate_left_arm(self):
        def left_arm_procedure():
            while self.running and not self.steps.stopping.is_set():
                x_step = random.uniform(0.001, 0.003)
                self.steps.step(0, -x_step, 100)
                self.steps.step(0, x_step, 100)

        with ThreadPoolExecutor(max_workers=1) as executor:
            worker = executor.submit(left_arm_procedure)
            try:
                while not worker.done():
                    self.steps.stopping.wait(0.1)
                worker.result()
            finally:
                self.running = False
                self.steps.stop()


if __name__ == "__main__":
    try:
        Robot().oscillate_left_arm()
    except KeyboardInterrupt:
        pass
