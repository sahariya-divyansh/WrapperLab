"""Protocol constants. Change the version if the protocol changes."""
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RATE = 4000
PREFIX = RATE // 4
LENGTH = PREFIX + RATE
PROBES = np.array([320, 920, 1600])
COMMANDS = "yes no up down left right on off stop go".split()
OTHER = "bird purple book garden".split()
VOICES = ["awb","kal16","rms","slt"]

def pilot():
    t = np.arange(PREFIX)/RATE
    return np.sin(2*np.pi*t[:, None]*PROBES).mean(axis=1)
