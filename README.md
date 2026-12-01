# repomap

> Scan a codebase and generate a compact `CONTEXT.md` so any AI coding agent
> understands your project in 30 seconds, not 30 minutes.

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](#)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](#)

Every time you point Claude Code / Cursor / Codex at an unfamiliar repo, it
burns hundreds of thousands of tokens re-reading files to figure out where the
entry points are, what the classes do, and how things connect.

`repomap` pre-computes that once: it walks the tree, parses Python with `ast`
and JS/TS with heuristics, and writes a tight map of files, classes, functions,
and exports. Drop `CONTEXT.md` at the root and your agent starts oriented.

## Install

```bash
git clone https://github.com/connectjackofficial-source/repomap.git
cd repomap
python -m repomap.cli /path/to/your/repo
```

## Usage

```bash
# generate CONTEXT.md for the current project
python -m repomap.cli .

# write somewhere else
python -m repomap.cli ~/src/awesome-app -o docs/MAP.md

# skip extra directories
python -m repomap.cli . --ignore generated temp

# only scan the top two levels
python -m repomap.cli . --max-depth 2

# machine-readable output for tooling
python -m repomap.cli . --format json -o context.json

# skip files with very few symbols (focus on real modules)
python -m repomap.cli . --min-symbols 3

# per-language file/symbol counts
python -m repomap.cli . --stats
# {"\".py\"": {"files": 12, "symbols": 87}, "\".ts\"": {"files": 4, "symbols": 19}}

# physical repo shape: files and lines by extension (docs/config/data too)
python -m repomap.cli . --file-stats
# {"by_extension": {".py": {"files": 12, "lines": 980}, ".md": {"files": 3, "lines": 40}},
#  "top_dirs": ["src", "tests"], "total_files": 21, "total_lines": 1320}

# biggest files by byte size — first stop when a repo feels heavy
python -m repomap.cli . --largest 5
# {"largest": [{"path": "data/model.bin", "bytes": 5000}, ...]}

# Mermaid flowchart of the map — paste into any Markdown renderer
python -m repomap.cli . --format mermaid -o MAP.md

# cyclomatic complexity of one Python file (McCabe)
python -m repomap.cli . --complexity src/server.py
# {"file": "src/server.py", "functions": [{"name": "listen", "line": 12, "complexity": 6}], ...}

# import graph as Graphviz DOT (cycles highlighted in red)
python -m repomap.cli . --format dot -o imports.dot

# share of public defs that carry a docstring
python -m repomap.cli . --docstrings
# {"defs": 55, "documented": 13, "coverage": 0.236, "undocumented": [...]}
```

`--file-stats` counts **every** file on disk (not just parseable modules),
so it surfaces the repo's true shape — documentation, config, data and
generated files included. Use it to spot repos that are mostly markdown,
or directories that have quietly become dumping grounds. `--largest`
ranks files by byte size, the fastest way to find vendored binaries,
checked-in datasets or runaway logs.

## Example output

```markdown
# my-app - codebase map

**`src/server.py`**
- class Server (methods: listen, route, use)
- def create_app(config)

**`src/db.py`**
- class Pool (methods: query, close)
- const DEFAULT_LIMIT
```

## How it works

| Language | Extraction |
| --- | --- |
| Python | `ast` — classes, methods, functions, constants |
| JS / TS / JSX / TSX | regex — exports, classes, top-level functions |

Skips `.git`, `node_modules`, `__pycache__`, virtualenvs. No network, no
third-party deps.

## Use cases

- Speed up onboarding of new AI coding agents
- Generate a reference doc for contributors
- Spot entry points and public exports before a refactor

## License

[MIT](LICENSE)
