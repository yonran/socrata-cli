# soda-cli

An unofficial command-line interface for the [Socrata Open Data API (SODA)](https://dev.socrata.com/).

## Installation

```
pip install socrata-cli
```

Requires Python 3.9+.

## Quickstart

```sh
# Query a dataset (by 4x4 ID or full URL)
socrata dataset query pitq-e56w --where "transaction_date > '2024-01-01'" --limit 50

# Download an entire dataset
socrata dataset download https://data.sfgov.org/resource/pitq-e56w --format csv

# Show dataset metadata
socrata dataset metadata pitq-e56w

# List columns
socrata dataset columns pitq-e56w
```

## Authentication

Create an API Key at `https://<your-domain>/profile/edit/developer_settings`, then add a profile:

```sh
socrata profile add mysf
# prompts for domain, Key ID, and Key Secret
```

Set it as the default:

```sh
socrata profile use mysf
```

Use `--profile public` to make unauthenticated requests.

## Commands

### `socrata dataset query DATASET_REF`

Query a dataset with optional SoQL filters.

| Option | Description |
|---|---|
| `--select` | Columns to return (`$select`) |
| `--where` | Row filter (`$where`) |
| `--order` | Sort order (`$order`) |
| `--group` | Group by (`$group`) |
| `--q` | Full-text search |
| `--limit` | Max rows (default: 1000) |
| `--offset` | Pagination offset |
| `--all` | Fetch all rows (streams, ignores `--limit`) |
| `-f / --format` | `table` (default), `json`, `csv` |
| `-o / --output` | Write to file instead of stdout |

### `socrata dataset download DATASET_REF`

Stream all rows to a file.

| Option | Description |
|---|---|
| `-f / --format` | `csv` (default) or `json` |
| `-o / --output` | Output file (default: `<id>.<fmt>`) |

### `socrata dataset metadata DATASET_REF`

Show dataset name, description, column types, and update timestamps.

### `socrata dataset columns DATASET_REF`

List column names, types, and descriptions.

### `socrata profile`

| Subcommand | Description |
|---|---|
| `add NAME` | Add or update a profile |
| `list` | List all profiles |
| `use NAME` | Set the default profile |
| `remove NAME` | Delete a profile and its credentials |

## Global Options

| Option | Description |
|---|---|
| `-p / --profile` | Profile to use for this invocation |
| `--domain` | Override domain |
| `--timeout` | Request timeout in seconds (default: 10) |

## License

MIT
