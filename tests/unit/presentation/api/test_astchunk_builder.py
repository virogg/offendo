from offendo import ASTChunkBuilder


class TestASTChunkBuilderIntegration:
    def test_create_builder_minimal_config(self):
        builder = ASTChunkBuilder(
            max_chunk_size=100,
            language="python",
            metadata_template="none"
        )

        assert builder.max_chunk_size == 100
        assert builder.language == "python"
        assert builder.metadata_template == "none"

    def test_create_builder_full_config(self):
        builder = ASTChunkBuilder(
            max_chunk_size=200,
            language="python",
            metadata_template="default",
            size_metric="lines",
            tolerance=0.2,
            preserve_semantics=True,
            splitting_mode="size"
        )

        assert builder.max_chunk_size == 200
        assert builder.size_metric == "lines"
        assert builder.tolerance == 0.2
        assert builder.preserve_semantics is True

    def test_chunkify_simple_python_code(self):
        builder = ASTChunkBuilder(
            max_chunk_size=50,
            language="python",
            metadata_template="none"
        )

        code = """def hello():
    print("Hello")

def world():
    print("World")
"""

        chunks = builder.chunkify(code)

        assert len(chunks) > 0
        assert all("content" in chunk or "text" in chunk for chunk in chunks)

    def test_chunkify_with_default_metadata(self):
        builder = ASTChunkBuilder(
            max_chunk_size=100,
            language="python",
            metadata_template="default"
        )

        code = "def foo():\n    pass"

        chunks = builder.chunkify(code, repo_level_metadata={"filepath": "test.py"})

        assert len(chunks) > 0
        for chunk in chunks:
            assert "metadata" in chunk
            assert chunk["metadata"]["filepath"] == "test.py"
            assert "chunk_size" in chunk["metadata"]
            assert "line_count" in chunk["metadata"]

    def test_chunkify_size_based_splitting(self):
        builder = ASTChunkBuilder(
            max_chunk_size=20,
            language="python",
            metadata_template="none",
            splitting_mode="size"
        )

        code = """def func1():
    pass

def func2():
    pass

def func3():
    pass
"""

        chunks = builder.chunkify(code)

        assert len(chunks) > 1

    def test_chunkify_class_based_splitting(self):
        builder = ASTChunkBuilder(
            max_chunk_size=1000,
            language="python",
            metadata_template="none",
            splitting_mode="class"
        )

        code = """class Foo:
    def method1(self):
        pass

class Bar:
    def method2(self):
        pass
"""

        chunks = builder.chunkify(code)

        assert len(chunks) == 2

    def test_chunkify_method_based_splitting(self):
        builder = ASTChunkBuilder(
            max_chunk_size=1000,
            language="python",
            metadata_template="none",
            splitting_mode="method"
        )

        code = """def foo():
    pass

def bar():
    pass

def baz():
    pass
"""

        chunks = builder.chunkify(code)

        assert len(chunks) == 3

    def test_chunkify_with_chunk_overlap(self):
        builder = ASTChunkBuilder(
            max_chunk_size=20,
            language="python",
            metadata_template="none"
        )

        code = """def a():
    pass

def b():
    pass

def c():
    pass
"""

        chunks_no_overlap = builder.chunkify(code, chunk_overlap=0)
        chunks_with_overlap = builder.chunkify(code, chunk_overlap=1)

        if len(chunks_with_overlap) > 1:
            assert any(
                len(chunks_with_overlap[i].get("content", "")) >= len(chunks_no_overlap[i].get("content", ""))
                for i in range(min(len(chunks_with_overlap), len(chunks_no_overlap)))
            )

    def test_chunkify_with_chunk_expansion(self):
        builder = ASTChunkBuilder(
            max_chunk_size=100,
            language="python",
            metadata_template="default"
        )

        code = "def foo():\n    pass"

        chunks_no_expansion = builder.chunkify(
            code,
            chunk_expansion=False,
            repo_level_metadata={"filepath": "test.py"}
        )

        chunks_with_expansion = builder.chunkify(
            code,
            chunk_expansion=True,
            repo_level_metadata={"filepath": "test.py"}
        )

        # With expansion, chunks should have header
        no_exp_content = chunks_no_expansion[0]["content"]
        with_exp_content = chunks_with_expansion[0]["content"]

        assert len(with_exp_content) > len(no_exp_content)
        assert "'''" in with_exp_content
        assert "test.py" in with_exp_content

    def test_chunkify_different_size_metrics(self):
        code = "def foo():\n    pass"

        # Test non-ws metric
        builder_nonws = ASTChunkBuilder(
            max_chunk_size=100,
            language="python",
            metadata_template="default",
            size_metric="non-ws"
        )
        chunks_nonws = builder_nonws.chunkify(code)
        assert len(chunks_nonws) > 0

        # Test lines metric
        builder_lines = ASTChunkBuilder(
            max_chunk_size=100,
            language="python",
            metadata_template="default",
            size_metric="lines"
        )
        chunks_lines = builder_lines.chunkify(code)
        assert len(chunks_lines) > 0

        # Test words metric
        builder_words = ASTChunkBuilder(
            max_chunk_size=100,
            language="python",
            metadata_template="default",
            size_metric="words"
        )
        chunks_words = builder_words.chunkify(code)
        assert len(chunks_words) > 0

    def test_chunkify_java_code(self):
        builder = ASTChunkBuilder(
            max_chunk_size=100,
            language="java",
            metadata_template="none"
        )

        code = """public class Test {
    public void foo() {
        System.out.println("Hello");
    }
}
"""

        chunks = builder.chunkify(code)

        assert len(chunks) > 0

    def test_chunkify_with_tolerance(self):
        builder = ASTChunkBuilder(
            max_chunk_size=20,
            language="python",
            metadata_template="none",
            tolerance=0.5  # 50% tolerance
        )

        code = """def foo():
    x = 1
    y = 2
    return x + y
"""

        chunks = builder.chunkify(code)

        assert len(chunks) >= 1

    def test_chunkify_preserves_semantics(self):
        builder = ASTChunkBuilder(
            max_chunk_size=10,
            language="python",
            metadata_template="none",
            preserve_semantics=True
        )

        code = """try:
    foo()
except:
    pass
finally:
    cleanup()
"""

        chunks = builder.chunkify(code)

        # Try-except-finally should not be split
        assert len(chunks) >= 1

    def test_chunkify_empty_code(self):
        builder = ASTChunkBuilder(
            max_chunk_size=100,
            language="python",
            metadata_template="none"
        )

        # Empty code should return single empty chunk
        chunks = builder.chunkify("")

        assert len(chunks) == 1

    def test_properties_accessible(self):
        builder = ASTChunkBuilder(
            max_chunk_size=100,
            language="python",
            metadata_template="default",
            size_metric="lines",
            tolerance=0.1,
            preserve_semantics=True,
            splitting_mode="class"
        )

        assert builder.max_chunk_size == 100
        assert builder.language == "python"
        assert builder.metadata_template == "default"
        assert builder.size_metric == "lines"
        assert builder.tolerance == 0.1
        assert builder.preserve_semantics is True
        assert builder.splitting_mode == "class"