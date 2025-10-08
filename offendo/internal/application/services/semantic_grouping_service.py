from typing import List, Set, Any


class SemanticGroupWrapper:
    def __init__(self, nodes: List[Any], is_atomic: bool = True):
        self.nodes = nodes
        self.is_semantic_group = True
        self.is_atomic = is_atomic

    @property
    def start_byte(self):
        return self.nodes[0].start_byte

    @property
    def end_byte(self):
        return self.nodes[-1].end_byte

    @property
    def start_point(self):
        return self.nodes[0].start_point

    @property
    def end_point(self):
        return self.nodes[-1].end_point

    @property
    def type(self):
        return self.nodes[0].type

    @property
    def text(self):
        start = self.nodes[0].start_byte
        end = self.nodes[-1].end_byte
        return self.nodes[0].text[:end - start]

    @property
    def children(self):
        return self.nodes[0].children


class SemanticGroupingService:
    def __init__(self, language: str):
        self._language = language
        self._atomic_types = self._get_atomic_types()
        self._grouping_rules = self._get_grouping_rules()

    def group_nodes(self, nodes: List[Any]) -> List[Any]:
        if not nodes:
            return nodes

        result = []
        i = 0

        while i < len(nodes):
            node = nodes[i]
            related_types = self._grouping_rules.get(node.type, [])

            if related_types:
                # Check for related nodes
                group = [node]
                j = i + 1

                while j < len(nodes):
                    if nodes[j].type in related_types:
                        group.append(nodes[j])
                        j += 1
                    else:
                        break

                # Create wrapper if we found related nodes
                if len(group) > 1:
                    result.append(SemanticGroupWrapper(group))
                    i = j
                    continue

            result.append(node)
            i += 1

        return result

    def is_atomic(self, node: Any) -> bool:
        # Semantic groups are always atomic
        if hasattr(node, 'is_semantic_group') and node.is_semantic_group:
            return True

        # Check if type is atomic
        return node.type in self._atomic_types

    def is_class(self, node: Any) -> bool:
        class_types = self._get_class_types()
        return node.type in class_types

    def is_method(self, node: Any) -> bool:
        method_types = self._get_method_types()
        return node.type in method_types

    def _get_atomic_types(self) -> Set[str]:
        atomic_types = {
            "python": {
                'function_definition',
            },
            "java": {
                'method_declaration',
                'constructor_declaration',
            },
            "csharp": {
                'method_declaration',
                'constructor_declaration',
            },
            "typescript": {
                'function_declaration',
                'method_definition',
            }
        }
        return atomic_types.get(self._language, set())

    def _get_grouping_rules(self) -> dict:
        grouping_rules = {
            "python": {
                "try_statement": ["except_clause", "else_clause", "finally_clause"],
                "if_statement": ["elif_clause", "else_clause"],
                "for_statement": ["else_clause"],
                "while_statement": ["else_clause"],
                "with_statement": ["with_item"],
                "class_definition": ["decorator"],
                "function_definition": ["decorator"],
            },
            "java": {
                "try_statement": ["catch_clause", "finally_clause"],
                "if_statement": ["else"],
                "switch_expression": ["switch_block"],
                "synchronized_statement": ["block"],
            },
            "csharp": {
                "try_statement": ["catch_clause", "finally_clause"],
                "if_statement": ["else_clause"],
                "switch_statement": ["switch_body"],
                "using_statement": ["block"],
                "lock_statement": ["block"],
            },
            "typescript": {
                "try_statement": ["catch_clause", "finally_clause"],
                "if_statement": ["else_clause"],
                "switch_statement": ["switch_body"],
            }
        }
        return grouping_rules.get(self._language, {})

    def _get_class_types(self) -> Set[str]:
        class_types = {
            "python": {
                'class_definition',
            },
            "java": {
                'class_declaration',
                'interface_declaration',
                'enum_declaration',
            },
            "csharp": {
                'class_declaration',
                'interface_declaration',
                'enum_declaration',
                'struct_declaration',
            },
            "typescript": {
                'class_declaration',
                'interface_declaration',
                'enum_declaration',
            }
        }
        return class_types.get(self._language, set())

    def _get_method_types(self) -> Set[str]:
        method_types = {
            "python": {
                'function_definition',
            },
            "java": {
                'method_declaration',
                'constructor_declaration',
            },
            "csharp": {
                'method_declaration',
                'constructor_declaration',
            },
            "typescript": {
                'function_declaration',
                'method_definition',
                'arrow_function',
                'function',
            }
        }
        return method_types.get(self._language, set())
