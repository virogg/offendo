from typing import Any, List
from offendo.internal.domain.entities.byte_range import ByteRange

class ASTNode:
    def __init__(self, ts_node: Any, node_size: int, ancestors: List[Any] = None):
        self._ts_node = ts_node
        self._node_size = node_size
        self._ancestors = ancestors or []

    @property
    def native_node(self) -> Any:
        return self._ts_node

    @property
    def size(self) -> int:
        return self._node_size

    @property
    def ancestors(self) -> List[Any]:
        return self._ancestors

    @property
    def byte_range(self) -> ByteRange:
        return ByteRange(self._ts_node.start_byte, self._ts_node.end_byte)

    @property
    def text(self) -> str:
        return self._ts_node.text.decode("utf8")

    @property
    def start_line(self) -> int:
        return self._ts_node.start_point.row

    @property
    def end_line(self) -> int:
        return self._ts_node.end_point.row

    @property
    def start_column(self) -> int:
        return self._ts_node.start_point.column

    @property
    def end_column(self) -> int:
        return self._ts_node.end_point.column

    @property
    def line_count(self) -> int:
        return self.end_line - self.start_line + 1

    def __repr__(self) -> str:
        return f"ASTNode(type={self._ts_node.type}, size={self._node_size}, lines={self.line_count})"