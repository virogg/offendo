from dataclasses import dataclass
from typing import Dict, Any


@dataclass(frozen=True)
class ChunkConfig:
    max_chunk_size: int
    language: str
    metadata_template: str
    size_metric: str = 'non-ws'
    tolerance: float = 0.0
    preserve_semantics: bool = True
    chunk_overlap: int = 0
    chunk_expansion: bool = False
    repo_level_metadata: Dict[str, Any] = None
    splitting_mode: str = 'size'

    def __post_init__(self):
        # Validation
        if self.max_chunk_size <= 0:
            raise ValueError("max_chunk_size must be positive")

        if self.size_metric not in ['non-ws', 'lines', 'words']:
            raise ValueError(f"Invalid size_metric: {self.size_metric}")

        if not (0.0 <= self.tolerance <= 1.0):
            raise ValueError("tolerance must be between 0.0 and 1.0")

        if self.chunk_overlap < 0:
            raise ValueError("chunk_overlap must be non-negative")

        if self.splitting_mode not in ['size', 'class', 'method']:
            raise ValueError(f"Invalid splitting_mode: {self.splitting_mode}. Must be 'size', 'class', or 'method'")

        # Set default for mutable field
        object.__setattr__(
            self,
            'repo_level_metadata',
            self.repo_level_metadata or {}
        )

    @property
    def max_size_with_tolerance(self) -> int:
        return int(self.max_chunk_size * (1 + self.tolerance))


@dataclass(frozen=True)
class SizeMetric:
    name: str
    label: str

    @staticmethod
    def non_whitespace() -> 'SizeMetric':
        return SizeMetric('non-ws', 'non_whitespace_chars')

    @staticmethod
    def lines() -> 'SizeMetric':
        return SizeMetric('lines', 'lines')

    @staticmethod
    def words() -> 'SizeMetric':
        return SizeMetric('words', 'words')

    @staticmethod
    def from_name(name: str) -> 'SizeMetric':
        metrics = {
            'non-ws': SizeMetric.non_whitespace(),
            'lines': SizeMetric.lines(),
            'words': SizeMetric.words()
        }
        if name not in metrics:
            raise ValueError(f"Unknown size metric: {name}")
        return metrics[name]