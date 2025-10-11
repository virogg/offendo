from offendo.internal.infrastructure.parsers.parser_factory import ParserFactory
from offendo.internal.infrastructure.parsers.tree_sitter_parser import TreeSitterParser


class TestParserFactory:
    def test_create_python_parser(self):
        parser = ParserFactory.create("python")
        assert isinstance(parser, TreeSitterParser)
        assert parser.get_language() == "python"

    def test_create_java_parser(self):
        parser = ParserFactory.create("java")
        assert isinstance(parser, TreeSitterParser)
        assert parser.get_language() == "java"

    def test_create_csharp_parser(self):
        parser = ParserFactory.create("csharp")
        assert isinstance(parser, TreeSitterParser)
        assert parser.get_language() == "csharp"

    def test_create_typescript_parser(self):
        parser = ParserFactory.create("typescript")
        assert isinstance(parser, TreeSitterParser)
        assert parser.get_language() == "typescript"

    def test_create_different_instances(self):
        parser1 = ParserFactory.create("python")
        parser2 = ParserFactory.create("python")

        assert parser1 is not parser2