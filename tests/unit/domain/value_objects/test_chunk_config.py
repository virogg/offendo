import pytest
from offendo.internal.domain.value_objects.chunk_config import ChunkConfig, SizeMetric


class TestChunkConfig:
    def test_create_valid_config(self):
        config = ChunkConfig(
            max_chunk_size=100,
            language="python",
            metadata_template="default",
            size_metric="non-ws",
            tolerance=0.1,
            preserve_semantics=True,
            chunk_overlap=0,
            chunk_expansion=False,
            splitting_mode="size"
        )

        assert config.max_chunk_size == 100
        assert config.language == "python"
        assert config.metadata_template == "default"
        assert config.size_metric == "non-ws"
        assert config.tolerance == 0.1
        assert config.preserve_semantics is True
        assert config.chunk_overlap == 0
        assert config.chunk_expansion is False
        assert config.splitting_mode == "size"

    def test_create_with_defaults(self):
        config = ChunkConfig(
            max_chunk_size=100,
            language="python",
            metadata_template="default"
        )

        assert config.size_metric == "non-ws"
        assert config.tolerance == 0.0
        assert config.preserve_semantics is True
        assert config.chunk_overlap == 0
        assert config.chunk_expansion is False
        assert config.splitting_mode == "size"
        assert config.repo_level_metadata == {}

    def test_invalid_max_chunk_size(self):
        with pytest.raises(ValueError, match="max_chunk_size must be positive"):
            ChunkConfig(
                max_chunk_size=0,
                language="python",
                metadata_template="default"
            )

        with pytest.raises(ValueError, match="max_chunk_size must be positive"):
            ChunkConfig(
                max_chunk_size=-10,
                language="python",
                metadata_template="default"
            )

    def test_invalid_size_metric(self):
        with pytest.raises(ValueError, match="Invalid size_metric"):
            ChunkConfig(
                max_chunk_size=100,
                language="python",
                metadata_template="default",
                size_metric="invalid"
            )

    def test_invalid_tolerance(self):
        with pytest.raises(ValueError, match="tolerance must be between 0.0 and 1.0"):
            ChunkConfig(
                max_chunk_size=100,
                language="python",
                metadata_template="default",
                tolerance=-0.1
            )

        with pytest.raises(ValueError, match="tolerance must be between 0.0 and 1.0"):
            ChunkConfig(
                max_chunk_size=100,
                language="python",
                metadata_template="default",
                tolerance=1.5
            )

    def test_invalid_chunk_overlap(self):
        with pytest.raises(ValueError, match="chunk_overlap must be non-negative"):
            ChunkConfig(
                max_chunk_size=100,
                language="python",
                metadata_template="default",
                chunk_overlap=-1
            )

    def test_invalid_splitting_mode(self):
        with pytest.raises(ValueError, match="Invalid splitting_mode"):
            ChunkConfig(
                max_chunk_size=100,
                language="python",
                metadata_template="default",
                splitting_mode="invalid"
            )

    def test_max_size_with_tolerance(self):
        config = ChunkConfig(
            max_chunk_size=100,
            language="python",
            metadata_template="default",
            tolerance=0.2
        )

        assert config.max_size_with_tolerance == 120

    def test_config_is_frozen(self):
        config = ChunkConfig(
            max_chunk_size=100,
            language="python",
            metadata_template="default"
        )

        with pytest.raises(AttributeError, match="cannot assign to field"):
            config.max_chunk_size = 200

    def test_all_splitting_modes(self):
        """Test all valid splitting modes."""
        for mode in ["size", "class", "method"]:
            config = ChunkConfig(
                max_chunk_size=100,
                language="python",
                metadata_template="default",
                splitting_mode=mode
            )
            assert config.splitting_mode == mode

    def test_all_size_metrics(self):
        for metric in ["non-ws", "lines", "words"]:
            config = ChunkConfig(
                max_chunk_size=100,
                language="python",
                metadata_template="default",
                size_metric=metric
            )
            assert config.size_metric == metric


class TestSizeMetric:
    def test_non_whitespace_metric(self):
        metric = SizeMetric.non_whitespace()
        assert metric.name == "non-ws"
        assert metric.label == "non_whitespace_chars"

    def test_lines_metric(self):
        metric = SizeMetric.lines()
        assert metric.name == "lines"
        assert metric.label == "lines"

    def test_words_metric(self):
        metric = SizeMetric.words()
        assert metric.name == "words"
        assert metric.label == "words"

    def test_from_name_valid(self):
        metric = SizeMetric.from_name("non-ws")
        assert metric.name == "non-ws"

        metric = SizeMetric.from_name("lines")
        assert metric.name == "lines"

        metric = SizeMetric.from_name("words")
        assert metric.name == "words"

    def test_from_name_invalid(self):
        with pytest.raises(ValueError, match="Unknown size metric"):
            SizeMetric.from_name("invalid")

    def test_size_metric_is_frozen(self):
        metric = SizeMetric.lines()
        with pytest.raises(AttributeError, match="cannot assign to field"):
            metric.name = "words"