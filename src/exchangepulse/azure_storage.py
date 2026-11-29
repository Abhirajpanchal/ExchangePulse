from __future__ import annotations
import os
from pathlib import Path

def upload_directory_to_adls(local_dir: Path, filesystem: str = "market-data", account_url: str | None = None, destination_prefix: str = "bronze") -> int:
    """Upload files to an ADLS Gen2 filesystem using Azure DefaultAzureCredential."""
    try:
        from azure.identity import DefaultAzureCredential
        from azure.storage.filedatalake import DataLakeServiceClient
    except ImportError as exc:
        raise RuntimeError("Install Azure dependencies: pip install -e .[azure]") from exc
    account_url = account_url or os.getenv("AZURE_STORAGE_ACCOUNT_URL")
    if not account_url:
        account = os.getenv("AZURE_STORAGE_ACCOUNT_NAME")
        if not account: raise ValueError("Set AZURE_STORAGE_ACCOUNT_URL or AZURE_STORAGE_ACCOUNT_NAME")
        account_url = f"https://{account}.dfs.core.windows.net"
    service = DataLakeServiceClient(account_url=account_url, credential=DefaultAzureCredential())
    fs = service.get_file_system_client(filesystem)
    from azure.core.exceptions import ResourceExistsError
    try:
        fs.create_file_system()
    except ResourceExistsError:
        pass  # The filesystem already exists.
    count = 0
    for path in Path(local_dir).rglob("*"):
        if path.is_file():
            relative = path.relative_to(local_dir).as_posix()
            remote = f"{destination_prefix.rstrip('/')}/{relative}"
            file_client = fs.get_file_client(remote)
            with path.open("rb") as stream: file_client.upload_data(stream, overwrite=True)
            count += 1
    return count
