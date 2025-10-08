from typing import List, Dict, Any, Set
from offendo.internal.domain.entities.ast_node import ASTNode
from offendo.internal.domain.entities.ast_chunk import ASTChunk
from offendo.internal.domain.interfaces.size_calculator_interface import ISizeCalculator


class ChunkBuilderService:
    def __init__(self, size_calculator: ISizeCalculator, language: str, size_metric: str):
        self._size_calculator = size_calculator
        self._language = language
        self._size_metric = size_metric

    def build_chunk(
            self,
            nodes: List[ASTNode],
            metadata_template: str,
            repo_metadata: Dict[str, Any],
            apply_expansion: bool
    ) -> ASTChunk:
        # Create chunk entity
        chunk = ASTChunk(nodes, self._language, self._size_metric)

        # Rebuild code text
        chunk.text = self._rebuild_code(nodes)

        # Build ancestors
        chunk.ancestors = self._build_ancestors(nodes[0].ancestors)

        # Build metadata
        chunk.metadata = self._build_metadata(
            chunk, metadata_template, repo_metadata
        )

        # Apply expansion if requested
        if apply_expansion:
            chunk.text = self._apply_expansion(chunk, repo_metadata, metadata_template)

        return chunk

    def add_overlap(
            self,
            windows: List[List[ASTNode]],
            overlap_count: int
    ) -> List[List[ASTNode]]:
        if overlap_count == 0 or len(windows) <= 1:
            return windows

        new_windows = []

        for i, window in enumerate(windows):
            current = window.copy()

            # Add from previous window
            if i > 0:
                prev_window = windows[i - 1]
                last_k = prev_window[-min(overlap_count, len(prev_window)):]
                current = last_k + current

            # Add from next window
            if i < len(windows) - 1:
                next_window = windows[i + 1]
                first_k = next_window[:min(overlap_count, len(next_window))]
                current = current + first_k

            new_windows.append(current)

        return new_windows

    def _rebuild_code(self, nodes: List[ASTNode]) -> str:
        if not nodes:
            return ""

        current_line = nodes[0].start_line
        current_col = nodes[0].start_column
        code = " " * current_col

        for node in nodes:
            # Add newlines if needed
            if node.start_line > current_line:
                code += "\n" * (node.start_line - current_line)
                current_line = node.start_line
                current_col = 0

            # Add indentation if needed
            if node.start_column > current_col:
                code += " " * (node.start_column - current_col)
                current_col = node.start_column

            # Add node text
            code += node.text
            current_line = node.end_line
            current_col = node.end_column

        return code

    def _build_ancestors(self, ancestor_nodes: List[Any]) -> List[str]:
        ancestor_types = self._get_ancestor_types()
        ancestors = []

        for node in ancestor_nodes:
            if node.type in ancestor_types:
                # Extract first line (signature)
                first_line = node.text.decode("utf8").split("\n")[0]
                ancestors.append(first_line)

        return ancestors

    def _build_metadata(
            self,
            chunk: ASTChunk,
            template: str,
            repo_metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        if template == "none":
            return {}

        elif template == "default":
            size_label = {
                'non-ws': 'non_whitespace_chars',
                'lines': 'lines',
                'words': 'words'
            }.get(self._size_metric, 'chars')

            chunk_size = self._size_calculator.calculate_direct(chunk.text)

            return {
                "filepath": repo_metadata.get("filepath", ""),
                "chunk_size": chunk_size,
                "size_metric": self._size_metric,
                "size_metric_label": size_label,
                "line_count": chunk.line_count,
                "start_line_no": chunk.start_line,
                "end_line_no": chunk.end_line,
                "node_count": chunk.node_count,
            }

        elif template == "coderagbench-repoeval":
            chunk_size = self._size_calculator.calculate_direct(chunk.text)

            return {
                "fpath_tuple": repo_metadata.get("fpath_tuple", []),
                "repo": repo_metadata.get("repo", ""),
                "chunk_size": chunk_size,
                "line_count": chunk.line_count,
                "start_line_no": chunk.start_line,
                "end_line_no": chunk.end_line,
                "node_count": chunk.node_count,
            }

        elif template == "coderagbench-swebench-lite":
            instance_id = repo_metadata.get("instance_id", "")
            filename = repo_metadata.get("filename", "")

            return {
                "_id": f"{instance_id}_{chunk.start_line}-{chunk.end_line}",
                "title": filename,
            }

        else:
            raise ValueError(f"Unsupported metadata template: {template}")

    def _apply_expansion(
            self,
            chunk: ASTChunk,
            repo_metadata: Dict[str, Any],
            template: str
    ) -> str:
        # Get filepath based on template
        if template == "default":
            filepath = chunk.metadata.get("filepath", "")
        elif template == "coderagbench-repoeval":
            fpath_tuple = chunk.metadata.get("fpath_tuple", [])
            filepath = "/".join(fpath_tuple)
        elif template == "coderagbench-swebench-lite":
            filepath = chunk.metadata.get("title", "")
        else:
            filepath = ""

        # Build ancestor string
        ancestor_str = "\n".join([
            "\t" * i + ancestor
            for i, ancestor in enumerate(chunk.ancestors)
        ])

        # Build header
        header = "'''\n"
        if filepath:
            header += f"{filepath}\n"
        if ancestor_str:
            header += f"{ancestor_str}\n"
        header += "'''"

        return f"{header}\n{chunk.text}"

    def _get_ancestor_types(self) -> Set[str]:
        ancestor_types = {
            'python': {
                'class_definition',
                'function_definition',
            },
            'java': {
                'class_declaration',
                'interface_declaration',
                'enum_declaration',
                'method_declaration',
                'constructor_declaration',
            },
            'csharp': {
                'class_declaration',
                'interface_declaration',
                'struct_declaration',
                'method_declaration',
                'constructor_declaration',
            },
            'typescript': {
                'class_declaration',
                'interface_declaration',
                'function_declaration',
                'method_definition',
            }
        }
        return ancestor_types.get(self._language, set())
