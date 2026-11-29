from pathlib import Path
from exchangepulse.azure_storage import upload_directory_to_adls

if __name__ == "__main__":
    count = upload_directory_to_adls(Path("data/raw"))
    print(f"Uploaded {count} files to ADLS Gen2.")
