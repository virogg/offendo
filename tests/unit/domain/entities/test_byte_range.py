import pytest
from offendo.internal.domain.entities.byte_range import ByteRange


class TestByteRange:
    def test_create_valid_range(self):
        byte_range = ByteRange(0, 10)
        assert byte_range.start == 0
        assert byte_range.stop == 10

    def test_create_equal_start_stop(self):
        byte_range = ByteRange(5, 5)
        assert byte_range.start == 5
        assert byte_range.stop == 5

    def test_invalid_range_raises_error(self):
        with pytest.raises(ValueError, match="A valid range must have"):
            ByteRange(10, 5)

    def test_contains_true(self):
        outer = ByteRange(0, 100)
        inner = ByteRange(10, 50)
        assert outer.contains(inner)

    def test_contains_false(self):
        range1 = ByteRange(0, 50)
        range2 = ByteRange(10, 100)
        assert not range1.contains(range2)

    def test_contains_exact_match(self):
        range1 = ByteRange(10, 20)
        range2 = ByteRange(10, 20)
        assert range1.contains(range2)

    def test_overlaps_true(self):
        range1 = ByteRange(0, 50)
        range2 = ByteRange(25, 75)
        assert range1.overlaps(range2)
        assert range2.overlaps(range1)

    def test_overlaps_false_no_overlap(self):
        range1 = ByteRange(0, 10)
        range2 = ByteRange(20, 30)
        assert not range1.overlaps(range2)
        assert not range2.overlaps(range1)

    def test_overlaps_false_adjacent(self):
        range1 = ByteRange(0, 10)
        range2 = ByteRange(10, 20)
        assert not range1.overlaps(range2)

    def test_overlaps_true_nested(self):
        outer = ByteRange(0, 100)
        inner = ByteRange(25, 75)
        assert outer.overlaps(inner)
        assert inner.overlaps(outer)

    def test_byte_range_is_frozen(self):
        byte_range = ByteRange(0, 10)
        with pytest.raises(AttributeError, match="cannot assign to field"):
            byte_range.start = 5

    def test_byte_range_ordering(self):
        range1 = ByteRange(0, 10)
        range2 = ByteRange(5, 15)
        range3 = ByteRange(0, 10)

        assert range1 < range2
        assert range1 == range3
        assert range2 > range1