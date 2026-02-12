from offendo.internal.domain.interfaces.size_calculator_interface import ISizeCalculator
from offendo.internal.infrastructure.calculators.non_whitespace_calculator import NonWhitespaceCalculator
from offendo.internal.infrastructure.calculators.line_calculator import LineCalculator
from offendo.internal.infrastructure.calculators.word_calculator import WordCalculator

class SizeCalculatorFactory:
    @staticmethod
    def create(size_metric: str) -> ISizeCalculator:
        calculators = {
            'non-ws': NonWhitespaceCalculator,
            'lines': LineCalculator,
            'words': WordCalculator
        }

        calculator_class = calculators.get(size_metric)
        if calculator_class is None:
            raise ValueError(f"Unknown size metric: {size_metric}")

        return calculator_class()