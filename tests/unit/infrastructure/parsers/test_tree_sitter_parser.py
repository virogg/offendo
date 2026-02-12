import pytest
from offendo.internal.infrastructure.parsers.tree_sitter_parser import TreeSitterParser


class TestTreeSitterParser:
    def test_create_python_parser(self):
        parser = TreeSitterParser("python")
        assert parser.get_language() == "python"

    def test_create_java_parser(self):
        parser = TreeSitterParser("java")
        assert parser.get_language() == "java"

    def test_create_csharp_parser(self):
        parser = TreeSitterParser("csharp")
        assert parser.get_language() == "csharp"

    def test_create_typescript_parser(self):
        parser = TreeSitterParser("typescript")
        assert parser.get_language() == "typescript"

    def test_create_invalid_language(self):
        with pytest.raises(ValueError, match="Unsupported language"):
            TreeSitterParser("ruby")

    def test_parse_python_code(self, sample_python_code):
        parser = TreeSitterParser("python")
        tree = parser.parse(sample_python_code)

        assert tree is not None
        assert tree.root_node is not None
        assert tree.root_node.type == "module"

    def test_parse_java_code(self, sample_java_code):
        parser = TreeSitterParser("java")
        tree = parser.parse(sample_java_code)

        assert tree is not None
        assert tree.root_node is not None
        assert tree.root_node.type == "program"

    def test_parse_empty_code(self):
        parser = TreeSitterParser("python")
        tree = parser.parse("")

        assert tree is not None
        assert tree.root_node is not None

    def test_parse_invalid_syntax(self):
        parser = TreeSitterParser("python")
        tree = parser.parse("def foo(\n  invalid syntax")

        assert tree is not None
        assert tree.root_node is not None

    def test_parsed_tree_has_children(self, sample_python_code):
        parser = TreeSitterParser("python")
        tree = parser.parse(sample_python_code)
        root = tree.root_node

        assert len(root.children) > 0

    def test_parse_returns_bytes_text(self, sample_python_code):
        parser = TreeSitterParser("python")
        tree = parser.parse(sample_python_code)
        root = tree.root_node

        assert root.text is not None
        assert isinstance(root.text, bytes)