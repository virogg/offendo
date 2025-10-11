import pytest
from offendo.internal.infrastructure.calculators.size_calculator_factory import SizeCalculatorFactory
from offendo.internal.infrastructure.calculators.non_whitespace_calculator import NonWhitespaceCalculator
from offendo.internal.infrastructure.calculators.line_calculator import LineCalculator
from offendo.internal.infrastructure.calculators.word_calculator import WordCalculator


class TestSizeCalculatorFactory:
    def test_create_non_whitespace_calculator(self):
        calculator = SizeCalculatorFactory.create("non-ws")
        assert isinstance(calculator, NonWhitespaceCalculator)
        assert calculator.get_metric_name() == "non-ws"

    def test_create_line_calculator(self):
        calculator = SizeCalculatorFactory.create("lines")
        assert isinstance(calculator, LineCalculator)
        assert calculator.get_metric_name() == "lines"

    def test_create_word_calculator(self):
        calculator = SizeCalculatorFactory.create("words")
        assert isinstance(calculator, WordCalculator)
        assert calculator.get_metric_name() == "words"

    def test_create_invalid_metric(self):
        with pytest.raises(ValueError, match="Unknown size metric"):
            SizeCalculatorFactory.create("invalid")

    def test_create_different_instances(self):
        calc1 = SizeCalculatorFactory.create("non-ws")
        calc2 = SizeCalculatorFactory.create("non-ws")

        assert calc1 is not calc2