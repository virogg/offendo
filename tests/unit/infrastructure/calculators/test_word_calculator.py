import numpy as np
from offendo.internal.infrastructure.calculators.word_calculator import WordCalculator
from offendo.internal.domain.entities.byte_range import ByteRange


class TestWordCalculator:
    def test_preprocess_simple_text(self):
        calculator = WordCalculator()
        code = b"hello world"
        result = calculator.preprocess(code)

        assert isinstance(result, np.ndarray)
        # "hello world" has 2 words
        assert result[-1] == 2

    def test_preprocess_multiple_spaces(self):
        calculator = WordCalculator()
        code = b"hello    world"
        result = calculator.preprocess(code)

        # Still 2 words
        assert result[-1] == 2

    def test_preprocess_with_newlines(self):
        calculator = WordCalculator()
        code = b"hello\nworld\ntest"
        result = calculator.preprocess(code)

        assert result[-1] == 3

    def test_preprocess_only_whitespace(self):
        calculator = WordCalculator()
        code = b"   \n\t  "
        result = calculator.preprocess(code)

        assert result[-1] == 0

    def test_calculate_with_byte_range(self):
        calculator = WordCalculator()
        code = b"hello world test"
        preprocessed = calculator.preprocess(code)

        byte_range = ByteRange(0, 12)
        size = calculator.calculate(preprocessed, byte_range)
        assert size == 2

        # Full range: 3 words (hello, world, test)
        byte_range = ByteRange(0, len(code))
        size = calculator.calculate(preprocessed, byte_range)
        assert size == 3

    def test_calculate_direct(self):
        calculator = WordCalculator()

        assert calculator.calculate_direct("hello") == 1
        assert calculator.calculate_direct("hello world") == 2
        assert calculator.calculate_direct("one two three") == 3
        assert calculator.calculate_direct("   hello   world   ") == 2
        assert calculator.calculate_direct("") == 0
        assert calculator.calculate_direct("   ") == 0

    def test_calculate_direct_with_tabs(self):
        calculator = WordCalculator()

        assert calculator.calculate_direct("hello\tworld") == 2
        assert calculator.calculate_direct("\t\thello\t\t") == 1

    def test_get_metric_name(self):
        calculator = WordCalculator()
        assert calculator.get_metric_name() == "words"

    def test_empty_code(self):
        calculator = WordCalculator()
        code = b""
        preprocessed = calculator.preprocess(code)

        assert len(preprocessed) == 2
        assert preprocessed[0] == 0
        assert preprocessed[1] == 0

    def test_single_word(self):
        calculator = WordCalculator()
        code = b"hello"
        preprocessed = calculator.preprocess(code)

        byte_range = ByteRange(0, len(code))
        size = calculator.calculate(preprocessed, byte_range)
        assert size == 1

    def test_leading_whitespace(self):
        calculator = WordCalculator()
        code = b"   hello world"
        preprocessed = calculator.preprocess(code)

        byte_range = ByteRange(0, len(code))
        size = calculator.calculate(preprocessed, byte_range)
        assert size == 2