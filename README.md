# nebrains-tools

**Unofficial** command-line tools for [EBRAINS](https://www.ebrains.eu/) services — IAM
authentication, data-proxy bucket operations, Knowledge Graph snapshots, and dataset
ingestion.

> ⚠️ **Not an official EBRAINS package.** The author is affiliated with EBRAINS and
> works within the consortium, but this is a personal project — it is **not** an
> official EBRAINS product and is **not** endorsed or supported by the EBRAINS / HBP
> consortium. The `ne-` prefix is a deliberate wink: *not-ebrains*. It simply wraps
> public EBRAINS APIs.

This project consolidates what used to be several separate repositories into a single
installable package under the `nebrains` namespace:

- [`ebrains-util`](https://github.com/xgui3783/ebrains-util) — the CLI entry point
- [`ebrains-iam-util`](https://github.com/xgui3783/ebrains-iam-util) → `nebrains.iam`
- [`ebrains_dataproxy_sync`](https://github.com/xgui3783/ebrains_dataproxy_sync) → `nebrains.dataproxy`
- [`ebrains-kg-snap`](https://github.com/xgui3783/ebrains-kg-snap) → `nebrains.kg`
- [`ebrains-ingestion`](https://github.com/xgui3783/ebrains-ingestion) → `nebrains.ingestion`

## Install

```bash
pip install nebrains-tools
```

This installs the `nebrains` command.

## Usage

```bash
nebrains --help

# authenticate (device flow by default)
nebrains iam auth login

# print the current token
nebrains iam auth print

# bucket operations
nebrains bucket -n my-bucket ls
nebrains bucket -n my-bucket upload ./local.txt remote.txt
nebrains bucket -n my-bucket download remote.txt ./local.txt

# express download / upload by data-proxy URL
nebrains download "https://data-proxy.ebrains.eu/api/v1/buckets/<bucket>/<file>"

# dataset ingestion (beta)
nebrains ing ls
```

## Configuration

Behaviour is driven by environment variables (all optional):

| Variable | Purpose |
| --- | --- |
| `EBRAINS_UTIL_USER_PATH` | Directory for cached auth token (default `~/.ebrains_util`) |
| `EBRAINS_UTIL_AUTH_TOKEN` | Pre-supplied bearer token |
| `EBRAINS_UTIL_CLIENT_ID` / `EBRAINS_UTIL_CLIENT_SECRET` | Client-credentials flow |
| `EBRAINS_UTIL_REFRESH_TOKEN` | Refresh-token flow |
| `EBRAINS_UTIL_TOKEN_SCOPE` | Space-separated scopes |
| `EBRAINS_UTIL_CHUNK_SIZE` | Download/upload chunk size in bytes |

## Library layout

The package also exposes the vendored libraries as importable submodules:

- `nebrains.iam` — IAM / OIDC auth helpers
- `nebrains.dataproxy` — data-proxy bucket sync
- `nebrains.kg` — Knowledge Graph snapshot helpers
- `nebrains.ingestion` — ingestion workflow client

## Development

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e .
nebrains --help
```

## License

MIT — see [LICENSE](LICENSE).
