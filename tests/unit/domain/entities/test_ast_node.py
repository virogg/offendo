import pytest
from unittest.mock import Mock
from offendo.internal.domain.entities.ast_node import ASTNode
from offendo.internal.domain.entities.byte_range import ByteRange


class TestASTNode:
    @pytest.fixture
    def mock_ts_node(self):
        node = Mock()
        node.start_byte = 0
        node.end_byte = 50
        node.text = b"def foo():\n    pass"
        node.type = "function_definition"

        # Mock start_point and end_point
        node.start_point = Mock(row=0, column=0)
        node.end_point = Mock(row=1, column=8)

        return node

    def test_create_ast_node(self, mock_ts_node):
        node = ASTNode(mock_ts_node, 20)
        assert node.size == 20
        assert node.native_node == mock_ts_node
        assert node.ancestors == []

    def test_create_ast_node_with_ancestors(self, mock_ts_node):
        ancestor1 = Mock()
        ancestor2 = Mock()
        ancestors = [ancestor1, ancestor2]

        node = ASTNode(mock_ts_node, 20, ancestors)
        assert node.size == 20
        assert node.ancestors == ancestors
        assert len(node.ancestors) == 2

    def test_byte_range_property(self, mock_ts_node):
        node = ASTNode(mock_ts_node, 20)
        byte_range = node.byte_range

        assert isinstance(byte_range, ByteRange)
        assert byte_range.start == 0
        assert byte_range.stop == 50

    def test_text_property(self, mock_ts_node):
        node = ASTNode(mock_ts_node, 20)
        assert node.text == "def foo():\n    pass"

    def test_line_properties(self, mock_ts_node):
        node = ASTNode(mock_ts_node, 20)

        assert node.start_line == 0
        assert node.end_line == 1
        assert node.line_count == 2

    def test_column_properties(self, mock_ts_node):
        node = ASTNode(mock_ts_node, 20)

        assert node.start_column == 0
        assert node.end_column == 8

    def test_repr(self, mock_ts_node):
        node = ASTNode(mock_ts_node, 20)
        repr_str = repr(node)

        assert "ASTNode" in repr_str
        assert "type=function_definition" in repr_str
        assert "size=20" in repr_str
        assert "lines=2" in repr_str