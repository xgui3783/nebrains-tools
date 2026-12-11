import os
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from pathlib import Path
from typing import Union

from ebrains_storage import BucketApiClient
from ebrains_storage.bucket import Bucket
from tqdm import tqdm

from nebrains.dataproxy.logger import logger


def sync_down(
    bucket_name: str,
    path_to_sync: Union[Path, str],
    remote_prefix: Union[Path, str] = ".",
):
    """Sync file or folder from remote bucket

    Args:
        bucket_name (str): name of the bucket to sync to
        path_to_sync (str or Path): (local) path where files will be downloaded
        remote_prefix (str or Path): (remote) prefix
    """

    path_to_sync = Path(path_to_sync)
    remote_prefix = Path(remote_prefix)

    # import when it is needed, so that
    from ..iam import get_current_token, TokenDoesNotExistException

    try:
        auth_token = get_current_token().token
    except TokenDoesNotExistException:
        auth_token = None
    client = BucketApiClient(token=auth_token) if auth_token else BucketApiClient()
    bucket = client.buckets.get_bucket(bucket_name=bucket_name)
    all_files = [f for f in bucket.ls(prefix=str(remote_prefix))]

    def download(f):
        fname = Path(f.name)

        dst_fname = path_to_sync / fname
        dst_fname.parent.mkdir(exist_ok=True, parents=True)
        b = f.get_content()
        with open(path_to_sync / fname, "wb") as fp:
            fp.write(b)

    with ThreadPoolExecutor() as exec:
        for p in tqdm(exec.map(download, all_files), total=len(all_files)):
            ...


def sync_up(
    bucket_name: str,
    path_to_sync: Union[Path, str],
    remote_prefix: Union[Path, str] = ".",
    *,
    local_relative_to: Union[Path, str] = None,
    max_workers: int = None,
):
    """Sync file or folder to remote bucket.

    Always overwrites: every local file is uploaded, overriding any existing
    remote file at the same path.

    Args:
        bucket_name (str): name of the bucket to sync to
        path_to_sync (str or Path): (local) path to the file/directory to upload
        remote_prefix (str or Path): (remote) path to prepend
        local_relative_to (str or Path): (local) path to trim
    """

    path_to_sync = Path(path_to_sync)

    # Be more transparent. Old behavior crashes if path_to_sync is absolute
    relative_path = (
        path_to_sync.relative_to(local_relative_to)
        if local_relative_to
        else path_to_sync
    )
    remote_prefix = Path(remote_prefix)

    # import when it is needed, so that
    from ..iam import get_current_token

    token = get_current_token().token
    client = BucketApiClient(token=token)
    print("token", token)

    bucket = Bucket(client, bucket_name)

    if path_to_sync.is_file():
        logger.info("Syncing single file...")
        bucket.upload(str(path_to_sync), str(remote_prefix / relative_path))
        logger.info("Completed!")
        return

    # Depth first
    all_dirs = [
        _dir
        for _dir in os.listdir(path_to_sync)
        if (Path(path_to_sync) / _dir).is_dir()
    ]
    for _dir in all_dirs:
        sync_up(
            bucket_name,
            Path(path_to_sync, _dir),
            remote_prefix,
            local_relative_to=local_relative_to,
            max_workers=max_workers,
        )

    all_files = [
        file
        for file in os.listdir(path_to_sync)
        if (Path(path_to_sync) / file).is_file()
    ]

    def upload(path_to_file: Path, remote_path: Path):
        bucket.upload(str(path_to_file), str(remote_path), timeout=5)
            

    progress = tqdm(total=len(all_files))
    with ThreadPoolExecutor(max_workers=max_workers) as exec:
        all_uploads = [
            (Path(path_to_sync, file), Path(remote_prefix, relative_path, file))
            for file in all_files
        ]

        remaining_jobs = {exec.submit(upload, *args): args for args in all_uploads}
        while len(remaining_jobs) > 0:
            renewed_jobs = {}
            done, pending = wait(remaining_jobs, return_when=FIRST_COMPLETED)
            for job in done:
                # if exception, resubmit job
                if job.exception():
                    args = remaining_jobs[job]
                    logger.warning(f"Uploading {args[0]} failed... retrying...")
                    renewed_jobs[exec.submit(upload, *args)] = args
                else:
                    progress.update()
            for job in pending:
                renewed_jobs[job] = remaining_jobs[job]
            remaining_jobs = renewed_jobs


__all__ = ["sync_up", "sync_down"]
