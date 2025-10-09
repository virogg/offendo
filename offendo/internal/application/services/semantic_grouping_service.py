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

        # Traverse to root to get full source
        root = self.nodes[0]
        while root.parent is not None:
            root = root.parent

        # Extract text for the byte range spanning all nodes in the group
        return root.text[start:end]

    @property
    def children(self):
        return self.nodes[0].children


class SemanticGroupingService:
    def __init__(self, language: str):
        self._language = language
        self._atomic_types = self._get_atomic_types()
        self._grouping_rules = self._get_grouping_rules()
        self._prefix_grouping_rules = self._get_prefix_grouping_rules()

    def group_nodes(self, nodes: List[Any]) -> List[Any]:
        if not nodes:
            return nodes

        result = []
        i = 0
        skip_until = -1  # Track nodes that were grouped as prefixes

        while i < len(nodes):
            # Skip nodes that were already grouped
            if i < skip_until:
                i += 1
                continue

            node = nodes[i]

            # Check for prefix grouping (decorators/attributes that come before this node)
            prefix_types = self._prefix_grouping_rules.get(node.type, [])
            if prefix_types and i > 0:
                # Look backwards for prefix nodes (decorators/attributes)
                group = []
                j = i - 1
                while j >= 0 and nodes[j].type in prefix_types:
                    group.insert(0, nodes[j])
                    j -= 1

                if group:
                    # Add the main node to the group
                    group.append(node)
                    # Remove the prefix nodes from result (they were added earlier)
                    result = result[:j+1]
                    result.append(SemanticGroupWrapper(group))
                    i += 1
                    continue

            # Check for suffix grouping (nodes that come after this node)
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
        if node.type in self._atomic_types:
            return True

        # For Python: Check if this is a decorated_definition wrapping an atomic type
        if self._language == "python" and node.type == "decorated_definition":
            # Look for atomic types among children
            for child in node.children:
                if child.type in self._atomic_types:
                    return True

        return False

    def is_class(self, node: Any) -> bool:
        class_types = self._get_class_types()

        # Check if this is a semantic group wrapper
        if hasattr(node, 'is_semantic_group') and node.is_semantic_group:
            # Look for class types among the wrapped nodes
            for wrapped_node in node.nodes:
                if wrapped_node.type in class_types:
                    return True
                # For Python: also check for decorated_definition
                if self._language == "python" and wrapped_node.type == "decorated_definition":
                    for child in wrapped_node.children:
                        if child.type in class_types:
                            return True
            return False

        # Check if this is a direct class type
        if node.type in class_types:
            return True

        # For Python: Check if this is a decorated_definition wrapping a class
        if self._language == "python" and node.type == "decorated_definition":
            # Look for class_definition among children
            for child in node.children:
                if child.type in class_types:
                    return True

        return False

    def is_method(self, node: Any) -> bool:
        method_types = self._get_method_types()

        # Check if this is a semantic group wrapper
        if hasattr(node, 'is_semantic_group') and node.is_semantic_group:
            # Look for method types among the wrapped nodes
            for wrapped_node in node.nodes:
                if wrapped_node.type in method_types:
                    return True
                # For Python: also check for decorated_definition
                if self._language == "python" and wrapped_node.type == "decorated_definition":
                    for child in wrapped_node.children:
                        if child.type in method_types:
                            return True
            return False

        # Check if this is a direct method type
        if node.type in method_types:
            return True

        # For Python: Check if this is a decorated_definition wrapping a method
        if self._language == "python" and node.type == "decorated_definition":
            # Look for function_definition among children
            for child in node.children:
                if child.type in method_types:
                    return True

        return False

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

    def _get_prefix_grouping_rules(self) -> dict:
        prefix_rules = {
            "python": {
                # Python uses decorated_definition wrapper, so no prefix rules needed
            },
            "java": {
                # Java annotations are in modifiers node (child of class/method), no prefix rules needed
            },
            "csharp": {
                # C# attributes appear before but are direct children, so no prefix rules needed
            },
            "typescript": {
                # TypeScript decorators appear as sibling nodes before methods/properties
                "method_definition": ["decorator"],
                "public_field_definition": ["decorator"],
                "field_definition": ["decorator"],
                "property_declaration": ["decorator"],
            }
        }
        return prefix_rules.get(self._language, {})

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
