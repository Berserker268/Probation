"""Student appearance selected for the current session."""
from dataclasses import dataclass


@dataclass
class Student:
    gender: str = "female"
    skin: int = 2
    hair: int = 1
    jacket: int = 0
    hair_color: int = 1
