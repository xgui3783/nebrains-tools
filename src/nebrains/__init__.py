import re
import sys
from importlib.metadata import PackageNotFoundError, version
from io import BytesIO
from pathlib import Path

import click
import requests
from ebrains_storage import BucketApiClient
from ebrains_storage.bucket import Bucket

from .cli.iam import iam, get_current_token
from .cli.bucket import bucket, parse_dataproxy_url
from .cli.ingestion import ing
from .config import NEBRAINS_TOOLS_CHUNK_SIZE

try:
    __version__ = version("nebrains-tools")
except PackageNotFoundError:
    __version__ = "0.0.0+unknown"


@click.group()
@click.version_option(__version__, "-V", "--version")
def cli():
    """CLI to interact with ebrains services."""
    pass


cli.add_command(iam, "iam")

cli.add_command(bucket, "bucket")

cli.add_command(ing, "ing")


def normalize_filename(name: str) -> str:
    """Normalize a filename so it is safe across most operating systems.

    Strips directory components, replaces characters that are illegal on
    Windows/macOS/Linux with an underscore, and trims trailing dots/spaces.
    """
    name = Path(name).name
    # Characters disallowed on Windows (superset of other OSes).
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name)
    # Windows does not allow trailing dots or spaces.
    name = name.rstrip(". ")
    return name or "download"


@click.command()
@click.argument("url", required=True, type=str)
@click.option(
    "-f",
    "--force",
    is_flag=True,
    default=False,
    help="Overwrite the output file if it already exists.",
)
def _express_download(url: str, force: bool):
    """Download a file given a URL. Will try public link, if fails, use token.

    The output filename is derived from the URL and normalized to be safe
    across most operating systems. If a file with that name already exists,
    the download aborts unless --force is given.
    """
    bucketname, _, fname = parse_dataproxy_url(url)

    output_name = normalize_filename(fname)

    if not force and Path(output_name).exists():
        print(
            f"{output_name} already exists. Use --force to overwrite.",
            file=sys.stderr,
        )
        sys.exit(1)

    with requests.get(url, stream=True) as resp:
        try:
            resp.raise_for_status()
            with open(output_name, "wb") as fp:
                for chunk in resp.iter_content(NEBRAINS_TOOLS_CHUNK_SIZE):
                    fp.write(chunk)
            print(f"Successfully downloaded {url}", file=sys.stderr)
            return
        except requests.exceptions.HTTPError as e:
            if e.response.status_code not in (401,):
                raise

    print("Direct download failed. Using token download", file=sys.stderr)
    token = get_current_token()
    client = BucketApiClient(token=token.token)
    bucket = Bucket(client, bucketname)
    link: str = bucket.get_file(fname).get_download_link()

    with requests.get(link, stream=True) as resp:
        resp.raise_for_status()
        with open(output_name, "wb") as fp:
            for chunk in resp.iter_content(NEBRAINS_TOOLS_CHUNK_SIZE):
                fp.write(chunk)
    print(f"Successfully downloaded {url}", file=sys.stderr)



@click.command()
@click.argument("url", required=True, type=str)
@click.argument("file", required=True, type=str)
def _express_upload(url: str, file: str):
    """Upload a file. Use - at filename to read from stdin."""
    bucketname, fpath, fname = parse_dataproxy_url(url)

    token = get_current_token()
    client = BucketApiClient(token=token.token)
    
    bucket = Bucket(client, bucketname)
    if file == "-":
        print("Reading stdin for upload", file=sys.stderr)
        file = BytesIO(sys.stdin.buffer.read())
        file.seek(0)

    if fname:
        print(f"Uploading to {bucketname=} {fname=}", file=sys.stderr)
        bucket.upload(file, fname)
        print("Success!", file=sys.stderr)
        return

    if fpath is None:
        fpath = ""

    assert not isinstance(
        file, BytesIO
    ), f"dir upload must either contain ?inline=true or use filename"
    upload_path = f"{fpath}{Path(file).name}"
    print(f"Uploading to {bucketname=} {upload_path=}", file=sys.stderr)
    bucket.upload(file, upload_path)
    print("Success!", file=sys.stderr)


cli.add_command(_express_download, "download")
cli.add_command(_express_upload, "upload")
