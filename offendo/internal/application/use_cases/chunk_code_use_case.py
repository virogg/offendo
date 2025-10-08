from typing import List, Dict, Any
from offendo.internal.domain.value_objects.chunk_config import ChunkConfig
from offendo.internal.domain.interfaces.parser_interface import IParser
from offendo.internal.domain.interfaces.size_calculator_interface import ISizeCalculator
from offendo.internal.application.services.window_assignment_service import WindowAssignmentService
from offendo.internal.application.services.semantic_grouping_service import SemanticGroupingService
from offendo.internal.application.services.chunk_builder_service import ChunkBuilderService


class ChunkCodeUseCase:
    def __init__(
            self,
            parser: IParser,
            size_calculator: ISizeCalculator,
            config: ChunkConfig
    ):
        self._parser = parser
        self._size_calculator = size_calculator
        self._config = config

        # Create services
        self._semantic_service = SemanticGroupingService(config.language)
        self._window_service = WindowAssignmentService(
            size_calculator,
            self._semantic_service,
            config
        )
        self._chunk_service = ChunkBuilderService(
            size_calculator,
            config.language,
            config.size_metric
        )

    def execute(self, code: str) -> List[Dict[str, Any]]:
        # Step 1: Parse code
        ast = self._parser.parse(code)
        root_node = ast.root_node

        # Step 2: Preprocess for size calculations
        code_bytes = bytes(code, "utf8")
        size_data = self._size_calculator.preprocess(code_bytes)

        # Step 3: Assign nodes to windows
        windows = list(
            self._window_service.assign_tree_to_windows(
                code, root_node, size_data
            )
        )

        # Step 4: Add overlap if configured
        if self._config.chunk_overlap > 0:
            windows = self._chunk_service.add_overlap(
                windows,
                self._config.chunk_overlap
            )

        # Step 5: Build chunks
        chunks = []
        for window in windows:
            chunk = self._chunk_service.build_chunk(
                window,
                self._config.metadata_template,
                self._config.repo_level_metadata,
                self._config.chunk_expansion
            )
            chunks.append(chunk)

        # Step 6: Convert to output format
        return self._convert_to_output(chunks)

    def _convert_to_output(self, chunks: List) -> List[Dict[str, Any]]:
        output = []

        for chunk in chunks:
            if self._config.metadata_template == "coderagbench-swebench-lite":
                output.append({
                    "_id": chunk.metadata["_id"],
                    "title": chunk.metadata["title"],
                    "text": chunk.text
                })
            else:
                output.append({
                    "content": chunk.text,
                    "metadata": chunk.metadata
                })

        return output
