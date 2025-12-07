#!/usr/bin/env python3
import os
import shutil
import requests
import zipfile
import re

USER_AGENT = "Mozilla/5.0"


def pause():
    input("Press Enter to continue...")


def download_from_google_drive(file_id, destination):
    """
    Download a file from Google Drive, handling the confirmation token and
    avoiding the HTML interstitial (virus scan) page when files are large.
    Tries multiple endpoints if needed.
    """
    session = requests.Session()

    def looks_like_html(resp):
        ct = (resp.headers.get("Content-Type") or "").lower()
        cd = resp.headers.get("Content-Disposition")
        # Heuristic: HTML content type and no attachment disposition
        return ("text/html" in ct and not cd)

    def extract_form_params(html):
        # Extract hidden input name/value pairs from the provided form snippet
        inputs = re.findall(
            r'<input[^>]+type="hidden"[^>]+name="([^"]+)"[^>]+value="([^"]*)"', html)
        return dict(inputs)

    # 1) Try docs endpoint and extract confirm token via cookies or HTML
    base_docs = "https://docs.google.com/uc?export=download"
    response = session.get(base_docs, params={"id": file_id}, stream=True)
    print("Initial request sent, checking for confirmation token...")

    token = extract_confirm_token(response) or get_confirm_token(response.text)
    if token:
        response = session.get(
            base_docs, params={"id": file_id, "confirm": token}, stream=True
        )

    # 2) If still HTML, attempt to parse a download form and submit it
    if looks_like_html(response):
        params = extract_form_params(response.text)
        if params.get("id") == file_id:
            print("Found HTML form; submitting hidden parameters to force download...")
            # Build request to download endpoint with all collected params
            dl_url = "https://drive.usercontent.google.com/download"
            response = session.get(dl_url, params=params, stream=True,
                                   headers={"User-Agent": USER_AGENT})

    if looks_like_html(response):
        # Provide a diagnostic snippet for the user
        snippet = response.text[:400].replace(
            '\n', ' ') if response.text else 'N/A'
        raise RuntimeError(
            "Google Drive returned HTML repeatedly; cannot obtain file. "
            "Verify the file is shared publicly (Anyone with the link) and not restricted. "
            f"First 400 chars of response: {snippet}"
        )

    save_response_content(response, destination)


def get_confirm_token(content):
    """
    Extract confirmation token from the HTML page if present.
    """
    match = re.search(r'confirm=(\w+)', content)
    if match:
        return match.group(1)
    match = re.search(r'name="confirm"\s+value="(\w+)"', content)
    return match.group(1) if match else None


def extract_confirm_token(response):
    """
    Prefer extracting confirmation token from cookies like 'download_warning'.
    """
    try:
        for k, v in response.cookies.items():
            if k.startswith("download_warning") and v:
                return v
    except Exception:
        pass
    return None


def save_response_content(response, destination):
    """
    Save the response stream to a file.
    """
    CHUNK_SIZE = 32768
    with open(destination, "wb") as f:
        for chunk in response.iter_content(CHUNK_SIZE):
            if chunk:
                f.write(chunk)
    # Basic signature check for ZIP (PK\x03\x04) to fail fast
    with open(destination, "rb") as f:
        sig = f.read(4)
    if sig != b"PK\x03\x04":
        raise RuntimeError(
            "Downloaded file does not have ZIP signature (PK\x03\x04).")


# Function to get the latest version info from the server


def get_latest_info(latest_version_file: str):
    latest_url = f"{latest_version_file}ggift-latest.txt"
    r = requests.get(latest_url, timeout=15)
    r.raise_for_status()
    lines = r.text.strip().splitlines()
    if len(lines) < 2:
        raise ValueError(
            "Incomplete latest version info received, please contact the author.")
    version = lines[0].strip()
    zip_url = lines[1].strip()
    return version, zip_url

# Utility function to safely copy directories


def safe_copytree(src, dst):
    if os.path.exists(src):
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.copytree(src, dst)

# Restore user data from backup to new installation


def restore_user_data(old_installation_path, new_installation_path):
    user_data_folders = ["saves", "screenshots", "xaero"]
    for folder in user_data_folders:
        src_folder = os.path.join(old_installation_path, folder)
        dst_folder = os.path.join(new_installation_path, folder)
        safe_copytree(src_folder, dst_folder)

# Cleanup backup folder


def cleanup_backup(backup_folder):
    if os.path.exists(backup_folder):
        shutil.rmtree(backup_folder)


def update_ggift(link_base: str):
    # Define paths
    # Minecraft versions directory
    versions_path = os.path.join(
        os.path.expanduser("~"), "appdata", "Roaming", ".minecraft", "versions")
    # GGIFT installation folder
    ggift_folder = os.path.join(versions_path, "GGIFT")
    # GGIFT version file
    version_file = os.path.join(ggift_folder, "version.txt")
    # Temporary backup location
    temp_backup = os.path.join(
        os.path.expanduser("~"), ".ggift_updater_backup")

    # Start update process
    try:
        # Fetch latest version info
        new_version, zip_url = get_latest_info(link_base)
        print(f"Latest GGIFT version: {new_version}")

        # Read current version
        if os.path.exists(version_file):
            with open(version_file, "r") as f:
                current_version = f.read().strip()
        else:
            current_version = "000"

        # Compare versions
        if int(current_version) >= int(new_version):
            print(f"Already up to date (current {current_version}).")
            pause()
            return

        print(f"Updating GGIFT from {current_version} to {new_version}...")

        cleanup_backup(temp_backup)
        os.makedirs(temp_backup)

        print(f"Downloading {zip_url}...")
        zip_path = os.path.join(temp_backup, "ggift_update.zip")

        # Extract file_id from the Google Drive link
        import urllib.parse
        parsed = urllib.parse.urlparse(zip_url)
        file_id = urllib.parse.parse_qs(parsed.query).get("id", [None])[0]

        if not file_id:
            raise ValueError("Invalid Google Drive URL")

        print(f"Downloading file ID: {file_id}")
        download_from_google_drive(file_id, zip_path)

        try:
            print("Download complete. Extracting...")
            with zipfile.ZipFile(zip_path, "r") as zip_ref:
                bad_file = zip_ref.testzip()
                if bad_file:
                    raise RuntimeError(
                        f"Corrupted zip file, first bad file: {bad_file}")
                # backup current GGIFT folder to temp before deleting
                if os.path.exists(ggift_folder):
                    print("Backing up old installation...")
                    shutil.copytree(ggift_folder, os.path.join(
                        temp_backup, "ggift_old"))
                    print("Removing old installation...")
                    shutil.rmtree(ggift_folder)
                zip_ref.extractall(versions_path)
        except Exception as e:
            print(f"Extraction failed: {e}")
            if os.path.exists(os.path.join(temp_backup, "ggift_old")):
                print("Restoring old installation...")
                shutil.move(os.path.join(
                    temp_backup, "ggift_old"), ggift_folder)
                print("Restoration complete.")
            cleanup_backup(temp_backup)
            pause()
            exit(1)

        print("Restoring user data...")
        restore_user_data(os.path.join(temp_backup, "ggift_old"), ggift_folder)
        cleanup_backup(temp_backup)
        print("Update complete!")
        pause()

    except Exception as e:
        print(f"Updater failed: {e}")
        print("No changes were made.")
        pause()


if __name__ == "__main__":
    update_ggift(
        "https://drive.usercontent.google.com/uc?id=1VUlj2t-hstrClH3mRCPcNaTr-WHUGWdO&export=download")
