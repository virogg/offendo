from typing import List, Dict, Any
from offendo.internal.domain.value_objects.chunk_config import ChunkConfig
from offendo.internal.infrastructure.parsers.parser_factory import ParserFactory
from offendo.internal.infrastructure.calculators.size_calculator_factory import SizeCalculatorFactory
from offendo.internal.application.use_cases.chunk_code_use_case import ChunkCodeUseCase

class ASTChunkBuilder:
    def __init__(self, **configs):
        # Create configuration value object
        self._config = ChunkConfig(
            max_chunk_size=configs['max_chunk_size'],
            language=configs['language'],
            metadata_template=configs['metadata_template'],
            size_metric=configs.get('size_metric', 'non-ws'),
            tolerance=configs.get('tolerance', 0.0),
            preserve_semantics=configs.get('preserve_semantics', True),
            chunk_overlap=0,  # Set in chunkify
            chunk_expansion=False,  # Set in chunkify
            repo_level_metadata={},  # Set in chunkify
            splitting_mode=configs.get('splitting_mode', 'size')
        )

        # Create infrastructure components
        self._parser = ParserFactory.create(self._config.language)
        self._size_calculator = SizeCalculatorFactory.create(self._config.size_metric)

    def chunkify(self, code: str, **runtime_configs) -> List[Dict[str, Any]]:
        # Create runtime configuration
        runtime_config = ChunkConfig(
            max_chunk_size=self._config.max_chunk_size,
            language=self._config.language,
            metadata_template=self._config.metadata_template,
            size_metric=self._config.size_metric,
            tolerance=self._config.tolerance,
            preserve_semantics=self._config.preserve_semantics,
            chunk_overlap=runtime_configs.get('chunk_overlap', 0),
            chunk_expansion=runtime_configs.get('chunk_expansion', False),
            repo_level_metadata=runtime_configs.get('repo_level_metadata', {}),
            splitting_mode=self._config.splitting_mode
        )

        # Create and execute use case
        use_case = ChunkCodeUseCase(
            self._parser,
            self._size_calculator,
            runtime_config
        )

        return use_case.execute(code)

    @property
    def max_chunk_size(self) -> int:
        return self._config.max_chunk_size

    @property
    def language(self) -> str:
        return self._config.language

    @property
    def metadata_template(self) -> str:
        return self._config.metadata_template

    @property
    def size_metric(self) -> str:
        return self._config.size_metric

    @property
    def tolerance(self) -> float:
        return self._config.tolerance

    @property
    def preserve_semantics(self) -> bool:
        return self._config.preserve_semantics

    @property
    def splitting_mode(self) -> str:
        return self._config.splitting_mode