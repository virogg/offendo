#!/usr/bin/env python3
import argparse
import sys
import os
import json
from pathlib import Path
from typing import Dict, Any

from .internal.presentation.api.astchunk_builder import ASTChunkBuilder

def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='offendo',
        description='Split large source-code files into logically coherent fragments',
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    # Input/Output arguments
    io_group = parser.add_argument_group('Input/Output')
    io_group.add_argument(
        '-i', '--input',
        type=str,
        help='Input source code file (use - for stdin)'
    )
    io_group.add_argument(
        '-o', '--output',
        type=str,
        help='Output directory for chunk files (if not specified, prints to stdout)'
    )
    io_group.add_argument(
        '--json',
        action='store_true',
        help='Output chunks as JSON array to stdout'
    )

    # Required configuration
    required_group = parser.add_argument_group('Required Configuration')
    required_group.add_argument(
        '-l', '--language',
        type=str,
        required=True,
        choices=['python', 'java', 'csharp', 'typescript'],
        help='Programming language of the source code'
    )
    required_group.add_argument(
        '-s', '--max-chunk-size',
        type=int,
        required=True,
        help='Maximum chunk size (interpretation depends on --size-metric)'
    )

    # Splitting strategy
    strategy_group = parser.add_argument_group('Splitting Strategy')
    strategy_group.add_argument(
        '-m', '--splitting-mode',
        type=str,
        default='size',
        choices=['size', 'class', 'method'],
        help='Splitting strategy: size (default), class, or method'
    )
    strategy_group.add_argument(
        '--size-metric',
        type=str,
        default='non-ws',
        choices=['non-ws', 'lines', 'words'],
        help='Size metric: non-ws (non-whitespace, default), lines, or words'
    )
    strategy_group.add_argument(
        '--tolerance',
        type=float,
        default=0.0,
        help='Fractional tolerance for exceeding max-chunk-size (0.0-1.0, default: 0.0)'
    )
    strategy_group.add_argument(
        '--no-preserve-semantics',
        action='store_true',
        help='Disable semantic preservation (try/catch, if/else blocks, etc.)'
    )

    # Metadata and output formatting
    metadata_group = parser.add_argument_group('Metadata and Formatting')
    metadata_group.add_argument(
        '--metadata-template',
        type=str,
        default='default',
        choices=['none', 'default', 'coderagbench-repoeval', 'coderagbench-swebench-lite'],
        help='Metadata template for output (default: default)'
    )
    metadata_group.add_argument(
        '--chunk-overlap',
        type=int,
        default=0,
        help='Number of nodes to overlap between chunks (default: 0)'
    )
    metadata_group.add_argument(
        '--chunk-expansion',
        action='store_true',
        help='Add header with file path and ancestor nodes'
    )

    # Repository-level metadata
    metadata_group.add_argument(
        '--filepath',
        type=str,
        help='File path for metadata'
    )
    metadata_group.add_argument(
        '--instance-id',
        type=str,
        help='Instance ID for metadata'
    )
    metadata_group.add_argument(
        '--repo',
        type=str,
        help='Repository name for metadata'
    )

    # Other options
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose output'
    )
    parser.add_argument(
        '--version',
        action='version',
        version='%(prog)s 0.1.0'
    )

    return parser


def read_input(input_path: str) -> str:
    """Read source code from file or stdin."""
    if input_path == '-' or not input_path:
        if sys.stdin.isatty():
            print("Reading from stdin (press Ctrl+D when done):", file=sys.stderr)
        return sys.stdin.read()

    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print(f"Error: Input file '{input_path}' not found", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error reading input file: {e}", file=sys.stderr)
        sys.exit(1)


def build_repo_metadata(args: argparse.Namespace) -> Dict[str, Any]:
    """Build repository-level metadata from arguments."""
    metadata = {}

    if args.filepath:
        metadata['filepath'] = args.filepath
    elif args.input and args.input != '-':
        # Use input filename if filepath not specified
        metadata['filepath'] = args.input

    if args.instance_id:
        metadata['instance_id'] = args.instance_id

    if args.repo:
        metadata['repo'] = args.repo

    return metadata


def write_chunks_to_files(chunks: list, output_dir: str, input_filename: str, verbose: bool = False):
    """Write chunks to separate files in the output directory."""
    # Create output directory if it doesn't exist
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # Determine base name from input filename
    if input_filename and input_filename != '-':
        base_name = Path(input_filename).stem
    else:
        base_name = 'chunk'

    # Determine file extension from first chunk's metadata or input
    if input_filename and input_filename != '-':
        extension = Path(input_filename).suffix
    else:
        extension = '.txt'

    for idx, chunk in enumerate(chunks, 1):
        content = chunk.get('content', '')
        metadata = chunk.get('metadata', {})

        # Create filename: base_name_chunk001.ext
        chunk_filename = f"{base_name}_chunk{idx:03d}{extension}"
        chunk_path = output_path / chunk_filename

        # Write content
        with open(chunk_path, 'w', encoding='utf-8') as f:
            f.write(content)

        if verbose:
            start_line = metadata.get('start_line_no', '?')
            end_line = metadata.get('end_line_no', '?')
            chunk_size = metadata.get('chunk_size', '?')
            print(f"  [{idx}] {chunk_filename} (lines {start_line}-{end_line}, size: {chunk_size})",
                  file=sys.stderr)

    print(f"Successfully wrote {len(chunks)} chunks to {output_dir}/", file=sys.stderr)


def print_chunks_to_stdout(chunks: list, verbose: bool = False):
    """Print chunks to stdout with separators."""
    for idx, chunk in enumerate(chunks, 1):
        content = chunk.get('content', '')
        metadata = chunk.get('metadata', {})

        if verbose:
            start_line = metadata.get('start_line_no', '?')
            end_line = metadata.get('end_line_no', '?')
            chunk_size = metadata.get('chunk_size', '?')
            print(f"=== Chunk {idx} (lines {start_line}-{end_line}, size: {chunk_size}) ===",
                  file=sys.stderr)
        else:
            print(f"=== Chunk {idx} ===")

        print(content)

        if idx < len(chunks):
            print()  # Blank line between chunks


def main():
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()

    # Validate input
    if not args.input:
        parser.error("the following arguments are required: -i/--input")

    # Validate tolerance range
    if not (0.0 <= args.tolerance <= 1.0):
        parser.error("--tolerance must be between 0.0 and 1.0")

    # Validate chunk_overlap
    if args.chunk_overlap < 0:
        parser.error("--chunk-overlap must be non-negative")

    if args.verbose:
        print(f"Offendo v0.1.0", file=sys.stderr)
        print(f"Language: {args.language}", file=sys.stderr)
        print(f"Splitting mode: {args.splitting_mode}", file=sys.stderr)
        print(f"Max chunk size: {args.max_chunk_size} ({args.size_metric})", file=sys.stderr)
        print(f"Tolerance: {args.tolerance}", file=sys.stderr)
        print(f"Preserve semantics: {not args.no_preserve_semantics}", file=sys.stderr)
        if args.chunk_overlap > 0:
            print(f"Chunk overlap: {args.chunk_overlap} nodes", file=sys.stderr)
        if args.chunk_expansion:
            print(f"Chunk expansion: enabled", file=sys.stderr)
        print(file=sys.stderr)

    # Read input
    if args.verbose:
        print(f"Reading input from {args.input}...", file=sys.stderr)
    code = read_input(args.input)

    if not code.strip():
        print("Error: Input is empty", file=sys.stderr)
        sys.exit(1)

    # Build repository metadata
    repo_metadata = build_repo_metadata(args)

    try:
        # Create ASTChunkBuilder
        if args.verbose:
            print("Initializing ASTChunkBuilder...", file=sys.stderr)

        builder = ASTChunkBuilder(
            max_chunk_size=args.max_chunk_size,
            language=args.language,
            metadata_template=args.metadata_template,
            size_metric=args.size_metric,
            tolerance=args.tolerance,
            preserve_semantics=not args.no_preserve_semantics,
            splitting_mode=args.splitting_mode
        )

        # Chunkify
        if args.verbose:
            print("Processing and chunking code...", file=sys.stderr)

        chunks = builder.chunkify(
            code,
            chunk_overlap=args.chunk_overlap,
            chunk_expansion=args.chunk_expansion,
            repo_level_metadata=repo_metadata
        )

        if args.verbose:
            print(f"Generated {len(chunks)} chunks", file=sys.stderr)
            print(file=sys.stderr)

        # Output chunks
        if args.json:
            # JSON output
            print(json.dumps(chunks, indent=2))
        elif args.output:
            # Write to files
            write_chunks_to_files(chunks, args.output, args.input, args.verbose)
        else:
            # Print to stdout
            print_chunks_to_stdout(chunks, args.verbose)

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()