"""Serialize RM65 step and stop commands on one driver connection."""
import threading


class ArmSteps:
    def __init__(self, arm):
        self.arm = arm
        self.stopping = threading.Event()
        self.command_lock = threading.Lock()

    def step(self, axis, distance, speed):
        with self.command_lock:
            if self.stopping.is_set():
                return
            status = self.arm.Pos_Step_Cmd(axis, distance, speed, True)
            if status != 0:
                raise RuntimeError(f"Arm step failed with status {status}")

    def stop(self):
        self.stopping.set()
        with self.command_lock:
            status = self.arm.Move_Stop_Cmd(block=True)
            if status != 0:
                raise RuntimeError(f"Arm stop failed with status {status}")
