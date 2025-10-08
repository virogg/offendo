from dataclasses import dataclass

@dataclass(frozen=True, order=True)
class ByteRange:
    start: int
    stop: int

    def __post_init__(self):
        if self.stop < self.start:
            raise ValueError(f"A valid range must have {self.start=} <= {self.stop=}.")

    def contains(self, other: "ByteRange") -> bool:
        return self.start <= other.start and self.stop >= other.stop

    def overlaps(self, other: "ByteRange") -> bool:
        return max(self.start, other.start) < min(self.stop, other.stop)
