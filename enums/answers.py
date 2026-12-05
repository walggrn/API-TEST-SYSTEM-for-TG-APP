from enum import Enum


class AnswerContentType(str, Enum):
    TEXT = "text"
    IMAGE = "image"
    AUDIO = "audio"


class AnswerMatchSide(str, Enum):
    LEFT = "left"
    RIGHT = "right"
