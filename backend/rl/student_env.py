import numpy as np
from dataclasses import dataclass
from typing import Dict, Tuple

def sigmoid(x):
    return 1/(1+np.exp(-x))

@dataclass
class StudentState:
    theta: float  # ability
    fatigue: float = 0.0
    step: int = 0

class StudentEnv:
    def __init__(self, topic: str, a: float = 1.0):
        self.topic = topic
        self.a = a  # discrimination
        self.state = StudentState(theta=float(np.random.normal(0.0, 0.5)))

    def difficulty_to_b(self, difficulty: int) -> float:
        return -2 + (difficulty-1)*(4/4)

    def step(self, difficulty: int):
        b = self.difficulty_to_b(difficulty)
        p = sigmoid(self.a*(self.state.theta - b))
        correct = bool(np.random.rand() < p)
        reward = 1.0 if correct else 0.0

        delta = 0.06 if correct else -0.01
        if b - self.state.theta > 1.5:
            delta -= 0.02
        if self.state.theta - b > 1.5:
            delta -= 0.02

        self.state.theta += delta
        self.state.step += 1
        info = {"p_correct": float(p), "theta": float(self.state.theta)}
        return correct, reward, info

    def get_theta(self) -> float:
        return float(self.state.theta)
