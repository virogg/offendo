from typing import List, Dict, Any, Optional
from offendo.internal.domain.entities.ast_node import ASTNode
from offendo.internal.domain.entities.byte_range import ByteRange

class ASTChunk:
    def __init__(
            self,
            nodes: List[ASTNode],
            language: str,
            size_metric: str
    ):
        if not nodes:
            raise ValueError("Chunk must contain at least one node")

        self._nodes = nodes
        self._language = language
        self._size_metric = size_metric
        self._text: Optional[str] = None
        self._metadata: Dict[str, Any] = {}
        self._ancestors: List[str] = []

    @property
    def nodes(self) -> List[ASTNode]:
        return self._nodes

    @property
    def text(self) -> str:
        if self._text is None:
            raise ValueError("Chunk text has not been built yet")
        return self._text

    @text.setter
    def text(self, value: str):
        self._text = value

    @property
    def metadata(self) -> Dict[str, Any]:
        return self._metadata

    @metadata.setter
    def metadata(self, value: Dict[str, Any]):
        self._metadata = value

    @property
    def ancestors(self) -> List[str]:
        return self._ancestors

    @ancestors.setter
    def ancestors(self, value: List[str]):
        self._ancestors = value

    @property
    def byte_range(self) -> ByteRange:
        return ByteRange(
            self._nodes[0].byte_range.start,
            self._nodes[-1].byte_range.stop
        )

    @property
    def start_line(self) -> int:
        return self._nodes[0].start_line

    @property
    def end_line(self) -> int:
        return self._nodes[-1].end_line

    @property
    def line_count(self) -> int:
        return self.end_line - self.start_line + 1

    @property
    def node_count(self) -> int:
        return len(self._nodes)

    @property
    def language(self) -> str:
        return self._language

    @property
    def size_metric(self) -> str:
        return self._size_metric

    def __repr__(self) -> str:
        return f"ASTChunk(nodes={self.node_count}, lines={self.line_count}, range={self.start_line}-{self.end_line})"