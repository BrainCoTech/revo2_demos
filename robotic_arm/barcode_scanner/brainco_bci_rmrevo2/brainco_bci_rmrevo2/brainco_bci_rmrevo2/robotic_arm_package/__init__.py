"""Expose the shared arm driver when running this demo directly."""
from pathlib import Path

__path__ = [str((Path(__file__).resolve().parent / "../../../../../robotic_arm_package").resolve())]
