import tree_sitter as ts
import tree_sitter_python as tspython
import tree_sitter_java as tsjava
import tree_sitter_c_sharp as tscsharp
import tree_sitter_typescript as tstypescript
from offendo.internal.domain.interfaces.parser_interface import IParser

class TreeSitterParser(IParser):
    def __init__(self, language: str):
        self._language = language
        self._parser = self._create_parser(language)

    def parse(self, code: str):
        return self._parser.parse(bytes(code, "utf8"))

    def get_language(self) -> str:
        return self._language

    def _create_parser(self, language: str) -> ts.Parser:
        if language == "python":
            return ts.Parser(ts.Language(tspython.language()))
        elif language == "java":
            return ts.Parser(ts.Language(tsjava.language()))
        elif language == "csharp":
            return ts.Parser(ts.Language(tscsharp.language()))
        elif language == "typescript":
            return ts.Parser(ts.Language(tstypescript.language_tsx()))
        else:
            raise ValueError(f"Unsupported language: {language}")