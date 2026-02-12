# offendo

The “Offendo” utility automates splitting large source-code files into logically coherent fragments.

It supports three
slicing strategies:

1. **By methods**: each method/function into its own file.
2. **By classes**: each class into its own file (nested classes handled recursively).
3. **By size**: based on specified parameters — for example, that the fragment should
   be no more than `n` lines long. However, it should still be divided taking into account semantics (+/- exceeding the
   `n`-line limit). \
   For example,
    - `foo(1,b,` fragment is incorrect because it cuts off the call to the arguments
    - `try { bool b = false; foo(123) }` is incorrect because there are no catch or finally blocks

# Installation

### From Source

```bash
git clone https://github.com/virogg/offendo.git
cd offendo
pip install -e .
```

# Usage

### CLI

```bash
offendo [OPTIONS]
```

### Arguments

| Option                   | Description                                                    |
|--------------------------|----------------------------------------------------------------|
| `-i, --input FILE`       | Input source code file                                         |
| `-l, --language LANG`    | Programming language: `python`, `java`, `csharp`, `typescript` |
| `-s, --max-chunk-size N` | Maximum chunk size (interpretation depends on size metric)     |

#### Splitting Strategy

| Option                      | Description                                                               |
|-----------------------------|---------------------------------------------------------------------------|
| `-m, --splitting-mode MODE` | Splitting strategy: `size` (default), `class`, or `method`                |
| `--size-metric METRIC`      | Size measurement: `non-ws` (default), `lines`, or `words`                 |
| `--tolerance FLOAT`         | Fractional tolerance for exceeding max size (`0.0`-`1.0`, default: `0.0`) |

#### Output Options

| Option             | Description                           |
|--------------------|---------------------------------------|
| `-o, --output DIR` | Output directory for chunk files      |
| `--json`           | Output chunks as JSON array to stdout |
| `-v, --verbose`    | Enable verbose output                 |

#### Advanced Options

| Option                         | Description                                                                                 |
|--------------------------------|---------------------------------------------------------------------------------------------|
| `--chunk-overlap N`            | Number of nodes to overlap between chunks (default: `0`)                                    |
| `--chunk-expansion`            | Add header with file path and ancestor nodes                                                |

#### Repository Metadata

| Option             | Description                  |
|--------------------|------------------------------|
| `--filepath PATH`  | File path for metadata       |
| `--instance-id ID` | Instance ID for metadata     |
| `--repo NAME`      | Repository name for metadata |

## Programmatic Usage

You can also use Offendo as a Python library:

```python
from offendo.internal.presentation.api.astchunk_builder import ASTChunkBuilder

# Initialize builder
builder = ASTChunkBuilder(
    max_chunk_size=100,
    language='python',
    size_metric='non-ws',
    tolerance=0.1,
    splitting_mode='size'
)

# Chunk your code
code = """
def hello():
    print("Hello, world!")

def goodbye():
    print("Goodbye!")
"""

chunks = builder.chunkify(
    code,
    chunk_overlap=0,
    chunk_expansion=False,
    repo_level_metadata={'filepath': 'example.py'}
)

# Process chunks
for chunk in chunks:
    print(chunk['content'])
    print(chunk['metadata'])
```

# Architecture

```
offendo/
├── internal/
│   ├── domain/           # Core business logic
│   │   ├── entities/
│   │   ├── interfaces/
│   │   └── value_objects/
│   ├── application/      # Use cases and services
│   │   ├── use_cases/
│   │   └── services/
│   ├── infrastructure/   # External dependencies
│   │   ├── parsers/
│   │   └── calculators/
│   └── presentation/     # API/CLI layer
│       └── api/
└── main.py               # CLI entry point
```

# Examples

You can see examples of the application in `examples/` folder. \
The chunks in result have been obtained by running *split by classes*, *split by methods* and *split by size: lines;
max: 10 for python, 7 for java*.

# Acknowledgments

- [CAST: Enhancing Code Retrieval-Augmented Generation
  with Structural Chunking via Abstract Syntax Tree](https://arxiv.org/pdf/2506.15655v1) - Based on this article
- [tree-sitter](https://tree-sitter.github.io/) - Parser generator and incremental parsing library
- [pytest](https://pytest.org/) - Testing framework
