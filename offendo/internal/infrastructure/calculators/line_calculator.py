import numpy as np
from offendo.internal.domain.entities.byte_range import ByteRange
from offendo.internal.domain.interfaces.size_calculator_interface import ISizeCalculator

class LineCalculator(ISizeCalculator):
    def preprocess(self, code_bytes: bytes) -> np.ndarray:
        newline_byte = ord('\n')
        is_newline = np.array([x == newline_byte for x in code_bytes])
        newline_cumsum = np.cumsum(is_newline)
        line_cumsum = np.concatenate([[0], newline_cumsum])
        return line_cumsum

    def calculate(self, preprocessed_data: np.ndarray, byte_range: ByteRange) -> int:
        newlines = int(preprocessed_data[byte_range.stop] - preprocessed_data[byte_range.start])
        return newlines + 1  # Add 1 for first line

    def calculate_direct(self, text: str) -> int:
        if not text:
            return 0
        return text.count('\n') + 1

    def get_metric_name(self) -> str:
        return "lines"