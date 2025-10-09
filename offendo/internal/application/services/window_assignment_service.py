from typing import List, Generator, Any
import pyrsistent
from offendo.internal.domain.entities.ast_node import ASTNode
from offendo.internal.domain.entities.byte_range import ByteRange
from offendo.internal.domain.value_objects.chunk_config import ChunkConfig
from offendo.internal.domain.interfaces.size_calculator_interface import ISizeCalculator
from offendo.internal.application.services.semantic_grouping_service import SemanticGroupingService

class WindowAssignmentService:
    def __init__(
            self,
            size_calculator: ISizeCalculator,
            semantic_service: SemanticGroupingService,
            config: ChunkConfig
    ):
        self._size_calculator = size_calculator
        self._semantic_service = semantic_service
        self._config = config

    def assign_tree_to_windows(
            self,
            code: str,
            root_node: Any,
            size_data: Any
    ) -> Generator[List[ASTNode], None, None]:
        # Check if using class or method splitting mode
        if self._config.splitting_mode == 'class':
            yield from self._split_by_classes(root_node, size_data)
            return
        elif self._config.splitting_mode == 'method':
            yield from self._split_by_methods(root_node, size_data)
            return

        # Default size-based splitting
        tree_range = ByteRange(root_node.start_byte, root_node.end_byte)
        tree_size = self._calculate_node_size(root_node, size_data, tree_range)

        # If entire tree fits in one window (with tolerance)
        if tree_size <= self._config.max_size_with_tolerance:
            yield [ASTNode(root_node, tree_size)]
        else:
            # Recursively assign children
            children = root_node.children

            # Apply semantic grouping if enabled
            if self._config.preserve_semantics:
                children = self._semantic_service.group_nodes(children)

            ancestors = pyrsistent.v(root_node)
            yield from self.assign_nodes_to_windows(children, size_data, ancestors)

    def assign_nodes_to_windows(
            self,
            nodes: List[Any],
            size_data: Any,
            ancestors: pyrsistent.pvector
    ) -> Generator[List[ASTNode], None, None]:
        if not nodes:
            return

        current_window = []
        current_window_size = 0
        max_size = self._config.max_chunk_size
        max_size_tolerant = self._config.max_size_with_tolerance

        for node in nodes:
            # Check if semantic group
            is_semantic_group = hasattr(node, 'is_semantic_group') and node.is_semantic_group

            # Calculate node size
            node_range = ByteRange(node.start_byte, node.end_byte)
            node_size = self._calculate_node_size(node, size_data, node_range)

            # Check if atomic
            is_atomic = self._semantic_service.is_atomic(node)

            # Calculate new size if we add this node
            new_size = current_window_size + node_size

            if len(current_window) == 0:
                current_window, current_window_size, windows_to_yield = self._handle_empty_window(
                    node, node_size, is_atomic, is_semantic_group,
                    max_size_tolerant, ancestors, size_data
                )
                # Yield any split windows
                for window in windows_to_yield:
                    yield window

                if current_window is None:
                    continue

            else:
                result = self._handle_nonempty_window(
                    node, node_size, new_size, is_atomic, is_semantic_group,
                    max_size, max_size_tolerant,
                    current_window, current_window_size,
                    ancestors, size_data
                )

                if result['yield_current']:
                    yield result['window_to_yield']
                    current_window = result['new_window']
                    current_window_size = result['new_size']
                else:
                    current_window = result['new_window']
                    current_window_size = result['new_size']

                # Yield any additional windows from recursive splitting
                for window in result.get('windows_to_yield', []):
                    yield window

        if current_window:
            yield current_window

    def _handle_empty_window(
            self,
            node: Any,
            node_size: int,
            is_atomic: bool,
            is_semantic_group: bool,
            max_size_tolerant: int,
            ancestors: pyrsistent.pvector,
            size_data: Any
    ) -> tuple[list[ASTNode] | None, int, list[list[ASTNode]]]:
        if is_atomic:
            if is_semantic_group:
                group_nodes = self._unwrap_semantic_group(node, ancestors, size_data)
                return group_nodes, node_size, []
            else:
                return [ASTNode(node, node_size, ancestors)], node_size, []

        elif node_size > max_size_tolerant:
            childs_ancestors = ancestors.append(node)
            child_windows = list(
                self.assign_nodes_to_windows(node.children, size_data, childs_ancestors)
            )
            windows_to_yield = list(self._merge_adjacent_windows(child_windows)) if child_windows else []
            return [], 0, windows_to_yield

        else:
            return [ASTNode(node, node_size, ancestors)], node_size, []

    def _handle_nonempty_window(
            self,
            node: Any,
            node_size: int,
            new_size: int,
            is_atomic: bool,
            is_semantic_group: bool,
            max_size: int,
            max_size_tolerant: int,
            current_window: List[ASTNode],
            current_window_size: int,
            ancestors: pyrsistent.pvector,
            size_data: Any
    ) -> dict:
        # Case 1: Fits within strict limit
        if new_size <= max_size:
            if is_semantic_group:
                group_nodes = self._unwrap_semantic_group(node, ancestors, size_data)
                return {
                    'yield_current': False,
                    'new_window': current_window + group_nodes,
                    'new_size': new_size,
                    'window_to_yield': None,
                    'windows_to_yield': []
                }
            else:
                return {
                    'yield_current': False,
                    'new_window': current_window + [ASTNode(node, node_size, ancestors)],
                    'new_size': new_size,
                    'window_to_yield': None,
                    'windows_to_yield': []
                }

        # Case 2: Exceeds strict but within tolerance AND atomic
        elif new_size <= max_size_tolerant and is_atomic:
            if is_semantic_group:
                group_nodes = self._unwrap_semantic_group(node, ancestors, size_data)
                return {
                    'yield_current': False,
                    'new_window': current_window + group_nodes,
                    'new_size': new_size,
                    'window_to_yield': None,
                    'windows_to_yield': []
                }
            else:
                return {
                    'yield_current': False,
                    'new_window': current_window + [ASTNode(node, node_size, ancestors)],
                    'new_size': new_size,
                    'window_to_yield': None,
                    'windows_to_yield': []
                }

        # Case 3: Start new window
        else:
            if is_atomic:
                if is_semantic_group:
                    new_nodes = self._unwrap_semantic_group(node, ancestors, size_data)
                else:
                    new_nodes = [ASTNode(node, node_size, ancestors)]

                return {
                    'yield_current': True,
                    'window_to_yield': current_window,
                    'new_window': new_nodes,
                    'new_size': node_size,
                    'windows_to_yield': []
                }

            elif node_size > max_size_tolerant:
                childs_ancestors = ancestors.append(node)
                child_windows = list(
                    self.assign_nodes_to_windows(node.children, size_data, childs_ancestors)
                )

                # Collect merged windows to yield
                windows_to_yield = []
                if child_windows:
                    windows_to_yield = list(self._merge_adjacent_windows(child_windows))

                return {
                    'yield_current': True,
                    'window_to_yield': current_window,
                    'new_window': [],
                    'new_size': 0,
                    'windows_to_yield': windows_to_yield
                }

            else:
                return {
                    'yield_current': True,
                    'window_to_yield': current_window,
                    'new_window': [ASTNode(node, node_size, ancestors)],
                    'new_size': node_size,
                    'windows_to_yield': []
                }

    def _merge_adjacent_windows(
            self,
            windows: List[List[ASTNode]]
    ) -> Generator[List[ASTNode], None, None]:
        if not windows:
            return

        max_size_tolerant = self._config.max_size_with_tolerance
        merged_windows = [windows[0][:]]

        for window in windows[1:]:
            current = merged_windows[-1]
            merged_size = sum(n.size for n in current) + sum(n.size for n in window)

            if merged_size <= max_size_tolerant:
                current.extend(window)
            else:
                merged_windows.append(window[:])

        yield from merged_windows

    def _calculate_node_size(self, node: Any, size_data: Any, byte_range: ByteRange) -> int:
        return self._size_calculator.calculate(size_data, byte_range)

    def _unwrap_semantic_group(
            self,
            semantic_group: Any,
            ancestors: pyrsistent.pvector,
            size_data: Any
    ) -> List[ASTNode]:
        ast_nodes = []
        for grouped_node in semantic_group.nodes:
            node_range = ByteRange(grouped_node.start_byte, grouped_node.end_byte)
            node_size = self._calculate_node_size(grouped_node, size_data, node_range)
            ast_nodes.append(ASTNode(grouped_node, node_size, ancestors))
        return ast_nodes

    def _split_by_classes(
            self,
            root_node: Any,
            size_data: Any
    ) -> Generator[List[ASTNode], None, None]:
        """Split code by extracting each class into its own chunk."""
        classes = []
        self._collect_nodes_by_type(root_node, size_data, classes, self._semantic_service.is_class)

        # Yield each class as a separate chunk
        for class_node in classes:
            yield [class_node]

    def _split_by_methods(
            self,
            root_node: Any,
            size_data: Any
    ) -> Generator[List[ASTNode], None, None]:
        """Split code by extracting each method/function into its own chunk."""
        methods = []
        self._collect_nodes_by_type(root_node, size_data, methods, self._semantic_service.is_method)

        # Yield each method as a separate chunk
        for method_node in methods:
            yield [method_node]

    def _collect_nodes_by_type(
            self,
            node: Any,
            size_data: Any,
            result: List[ASTNode],
            type_check_func,
            ancestors: pyrsistent.pvector = None
    ):
        """Recursively collect nodes that match the given type check function."""
        if ancestors is None:
            ancestors = pyrsistent.v()

        # Check if this node matches the type we're looking for
        if type_check_func(node):
            node_range = ByteRange(node.start_byte, node.end_byte)
            node_size = self._calculate_node_size(node, size_data, node_range)
            result.append(ASTNode(node, node_size, ancestors))
            # Don't recurse into matched nodes to avoid nested matches
            return

        # Recursively check children
        # Apply semantic grouping to children if enabled
        children = node.children
        if self._config.preserve_semantics:
            children = self._semantic_service.group_nodes(list(children))

        new_ancestors = ancestors.append(node)
        for child in children:
            self._collect_nodes_by_type(child, size_data, result, type_check_func, new_ancestors)