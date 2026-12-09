from pathlib import Path
from arm_steps import ArmSteps
from concurrent.futures import ThreadPoolExecutor
import random
from robotic_arm_package.robotic_arm import Arm, RM65
import yaml
import time
import keyboard  # 需要安装：pip install keyboard

with open(str(Path(__file__).with_name('settings.yaml')), 'r') as f:
    settings_config = yaml.load(f, Loader=yaml.FullLoader)

class Robot:
    def __init__(self):
        self.arm = Arm(RM65, settings_config['RoboticLeftArmIP'])
        self.arm.Close_Modbus_Mode(port=1, block=True)
        self.steps = ArmSteps(self.arm)
        self.running = True

    def vibrate(self, min_range, max_range, times):
        """执行指定参数的振动"""
        for _ in range(times):
            x_step = random.uniform(min_range, max_range)
            self.steps.step(1, -x_step, 100)   # X+
            self.steps.step(1, x_step, 100)  # X-
            if self.steps.stopping.is_set():
                return
            print(f"振动: ±{x_step:.4f}m")

    def vibrate_with_positive_offset(self, min_range, max_range, times):
        """执行指定参数的振动"""
        for _ in range(times):
            x_step = random.uniform(min_range, max_range)
            self.steps.step(1, -x_step, 100)   # X+
            self.steps.step(1, x_step+0.005, 100)  # X-
            if self.steps.stopping.is_set():
                return
            print(f"振动: ±{x_step:.4f}m")

    def vibrate_with_negative_offset(self, min_range, max_range, times):
        """执行指定参数的振动"""
        for _ in range(times):
            x_step = random.uniform(min_range, max_range)
            self.steps.step(1, -x_step, 100)   # X+
            self.steps.step(1, x_step-0.005, 100)  # X-
            if self.steps.stopping.is_set():
                return
            print(f"振动: ±{x_step:.4f}m")

    def step_negative(self, min_range, max_range, times):
        """执行指定参数的振动"""
        for _ in range(times):
            x_step = random.uniform(min_range, max_range)
            self.steps.step(1, -x_step, 100)   # X+
            if self.steps.stopping.is_set():
                return
            print(f"振动: ±{x_step:.4f}m")

    def step_positive(self, min_range, max_range, times):
        """执行指定参数的振动"""
        for _ in range(times):
            x_step = random.uniform(min_range, max_range)
            self.steps.step(1, x_step, 100)  # X-
            if self.steps.stopping.is_set():
                return
            print(f"振动: ±{x_step:.4f}m")

    def keyboard_control(self):
        """键盘控制主循环"""
        motions = {
            "1": (self.vibrate, (0.003, 0.008, 1)),
            "2": (self.vibrate, (0.008, 0.02, 1)),
            "3": (self.vibrate, (0.02, 0.03, 1)),
            "4": (self.vibrate, (0.001, 0.002, 1)),
            "5": (self.vibrate_with_positive_offset, (0.005, 0.02, 1)),
            "6": (self.step_negative, (0.04, 0.04, 1)),
            "7": (self.step_positive, (0.04, 0.04, 1)),
        }
        print("1–4 往返摆动，5 带偏移摆动，6/7 单步移动，Esc 退出")
        with ThreadPoolExecutor(max_workers=1) as executor:
            worker = None
            previous_key = None
            try:
                while self.running and not keyboard.is_pressed("esc"):
                    if worker is not None and worker.done():
                        worker.result()
                        worker = None
                    key = next((key for key in motions if keyboard.is_pressed(key)), None)
                    if key and key != previous_key and worker is None:
                        action, args = motions[key]
                        worker = executor.submit(action, *args)
                    previous_key = key
                    time.sleep(0.05)
            finally:
                self.running = False
                self.steps.stop()
            if worker is not None:
                worker.result()


if __name__ == "__main__":
    try:
        Robot().keyboard_control()
    except KeyboardInterrupt:
        pass
