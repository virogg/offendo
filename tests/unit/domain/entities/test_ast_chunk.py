import pytest
from unittest.mock import Mock
from offendo.internal.domain.entities.ast_chunk import ASTChunk
from offendo.internal.domain.entities.ast_node import ASTNode
from offendo.internal.domain.entities.byte_range import ByteRange


class TestASTChunk:
    @pytest.fixture
    def mock_ast_nodes(self):
        # First node
        ts_node1 = Mock()
        ts_node1.start_byte = 0
        ts_node1.end_byte = 20
        ts_node1.start_point = Mock(row=0, column=0)
        ts_node1.end_point = Mock(row=2, column=10)
        ast_node1 = ASTNode(ts_node1, 10)

        # Second node
        ts_node2 = Mock()
        ts_node2.start_byte = 20
        ts_node2.end_byte = 50
        ts_node2.start_point = Mock(row=3, column=0)
        ts_node2.end_point = Mock(row=5, column=15)
        ast_node2 = ASTNode(ts_node2, 15)

        return [ast_node1, ast_node2]

    def test_create_chunk_with_nodes(self, mock_ast_nodes):
        chunk = ASTChunk(mock_ast_nodes, "python", "non-ws")

        assert chunk.nodes == mock_ast_nodes
        assert chunk.language == "python"
        assert chunk.size_metric == "non-ws"
        assert chunk.node_count == 2

    def test_create_chunk_empty_nodes_raises_error(self):
        with pytest.raises(ValueError, match="Chunk must contain at least one node"):
            ASTChunk([], "python", "non-ws")

    def test_text_property_not_set(self, mock_ast_nodes):
        chunk = ASTChunk(mock_ast_nodes, "python", "non-ws")

        with pytest.raises(ValueError, match="Chunk text has not been built yet"):
            _ = chunk.text

    def test_text_property_set_and_get(self, mock_ast_nodes):
        chunk = ASTChunk(mock_ast_nodes, "python", "non-ws")
        chunk.text = "def foo():\n    pass"

        assert chunk.text == "def foo():\n    pass"

    def test_metadata_property(self, mock_ast_nodes):
        chunk = ASTChunk(mock_ast_nodes, "python", "non-ws")

        assert chunk.metadata == {}

        metadata = {"file": "test.py", "size": 100}
        chunk.metadata = metadata
        assert chunk.metadata == metadata

    def test_ancestors_property(self, mock_ast_nodes):
        chunk = ASTChunk(mock_ast_nodes, "python", "non-ws")

        assert chunk.ancestors == []

        ancestors = ["class Foo", "def bar"]
        chunk.ancestors = ancestors
        assert chunk.ancestors == ancestors

    def test_byte_range_property(self, mock_ast_nodes):
        chunk = ASTChunk(mock_ast_nodes, "python", "non-ws")
        byte_range = chunk.byte_range

        assert isinstance(byte_range, ByteRange)
        assert byte_range.start == 0
        assert byte_range.stop == 50

    def test_line_properties(self, mock_ast_nodes):
        chunk = ASTChunk(mock_ast_nodes, "python", "non-ws")

        assert chunk.start_line == 0
        assert chunk.end_line == 5
        assert chunk.line_count == 6

    def test_repr(self, mock_ast_nodes):
        chunk = ASTChunk(mock_ast_nodes, "python", "non-ws")
        repr_str = repr(chunk)

        assert "ASTChunk" in repr_str
        assert "nodes=2" in repr_str
        assert "lines=6" in repr_str
        assert "range=0-5" in repr_str

    def test_single_node_chunk(self):
        ts_node = Mock()
        ts_node.start_byte = 10
        ts_node.end_byte = 30
        ts_node.start_point = Mock(row=5, column=0)
        ts_node.end_point = Mock(row=7, column=10)
        ast_node = ASTNode(ts_node, 20)

        chunk = ASTChunk([ast_node], "java", "lines")

        assert chunk.node_count == 1
        assert chunk.start_line == 5
        assert chunk.end_line == 7
        assert chunk.line_count == 3
        assert chunk.byte_range.start == 10
        assert chunk.byte_range.stop == 30