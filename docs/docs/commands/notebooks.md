# Notebooks

Export, import, and diff Databricks notebooks.

## `dbtk notebooks export <path>`

Export a notebook from the workspace to local disk.

```bash
dbtk notebooks export /Repos/team/project/notebook
dbtk notebooks export /Repos/team/project/notebook --format JUPYTER -o notebook.ipynb
```

| Option | Description |
|--------|-------------|
| `--format` | Export format: `SOURCE`, `HTML`, `JUPYTER`, `DBC` (default: SOURCE) |
| `-o, --output` | Local file path (default: print to stdout) |

## `dbtk notebooks import <local-path> <workspace-path>`

Import a local file as a notebook.

```bash
dbtk notebooks import ./notebook.py /Repos/team/project/notebook
dbtk notebooks import ./query.sql /Repos/team/sql/query --language SQL
```

| Option | Description |
|--------|-------------|
| `--format` | Import format (default: SOURCE) |
| `--language` | Notebook language: `PYTHON`, `SQL`, `SCALA`, `R` (default: PYTHON) |

## `dbtk notebooks diff <workspace-path> <local-path>`

Show a unified diff between a workspace notebook and a local file.

```bash
dbtk notebooks diff /Repos/team/project/notebook ./notebook.py
```
