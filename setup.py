#!/usr/bin/env python3
"""Setup script for Offendo - Code File Splitter."""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text()

setup(
    name="offendo",
    version="0.1.0",
    description="Automates splitting large source-code files into logically coherent fragments",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Offendo Team",
    python_requires=">=3.8",
    packages=find_packages(exclude=["tests", "tests.*"]),
    package_dir={'': '.'},
    install_requires=[
        "tree-sitter>=0.21.0",
        "tree-sitter-python>=0.21.0",
        "tree-sitter-java>=0.21.0",
        "tree-sitter-c-sharp>=0.21.0",
        "tree-sitter-typescript>=0.21.0",
        "numpy>=1.24.0",
        "pyrsistent>=0.19.0",
    ],
    entry_points={
        "console_scripts": [
            "offendo=offendo.main:main",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Code Generators",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)