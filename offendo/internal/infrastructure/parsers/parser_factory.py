from offendo.internal.domain.interfaces.parser_interface import IParser
from offendo.internal.infrastructure.parsers.tree_sitter_parser import TreeSitterParser


class ParserFactory:
    @staticmethod
    def create(language: str) -> IParser:
        return TreeSitterParser(language)