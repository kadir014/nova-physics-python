import os
import platform
import shutil
import urllib.request
import tarfile
import json
import io
from pathlib import Path


if platform.system() == "Darwin":
    # OSX stuff
    import ssl
    ssl._create_default_https_context = ssl._create_unverified_context


BASE_PATH = Path(__file__).resolve().parent
BUILD_PATH = BASE_PATH / "build"
NOVA_PATH = BUILD_PATH / "nova-physics"


def download_nightly() -> None:
    """ Download the latest Nova Physics commit. """

    print(
        "    \n"
        "    fetch_nova.py:\n"
        "    =========================================\n"
        "    Downloading latest commit of Nova Physics\n"
        "    \n"
        "    https://github.com/kadir014/nova-physics\n"
        "    =========================================\n"
        "    \n"
    )

    response = urllib.request.urlopen(
        f"https://github.com/kadir014/nova-physics/archive/refs/heads/main.tar.gz"
    )

    data = response.read()

    with tarfile.open(mode="r:gz", fileobj=io.BytesIO(data)) as tar:
        tar.extractall(BUILD_PATH)

    os.rename(BUILD_PATH / "nova-physics-main", BUILD_PATH / "nova-physics")

    print(
        "    \n"
        "    fetch_nova.py:\n"
        "    =========================================\n"
        "    Downloaded and extracted successfully.\n"
        "    =========================================\n"
        "    \n"
    )


def download_stable() -> None:
    """ Download the latest stable release of Nova Physics. """

    print(
        "    \n"
        "    fetch_nova.py:\n"
        "    =========================================\n"
        "    Downloading latest stable release of Nova Physics\n"
        "    \n"
        "    https://github.com/kadir014/nova-physics\n"
        "    =========================================\n"
        "    \n"
    )

    # Get the latest stable release information via GH API
    response = urllib.request.urlopen(
        "https://api.github.com/repos/kadir014/nova-physics/releases/latest"
    )

    release = json.loads(response.read())
    url = release["tarball_url"]

    response = urllib.request.urlopen(url)
    data = response.read()

    with tarfile.open(mode="r:gz", fileobj=io.BytesIO(data)) as tar:
        tar.extractall(BUILD_PATH)

    # GitHub names the extracted directory after the tag/commit
    extracted_path = next(
        path for path in BUILD_PATH.iterdir()
        if path.is_dir() and
        (path.name.startswith("nova-physics-") or path.name.startswith("kadir014-nova-physics-"))
    )

    os.rename(extracted_path, BUILD_PATH / "nova-physics")

    print(
        "    \n"
        "    fetch_nova.py:\n"
        "    =========================================\n"
        "    Downloaded and extracted successfully.\n"
        "    =========================================\n"
        "    \n"
    )


def ensure_nova_source() -> None:
    """ Ensure the C library exists, download otherwise. """

    BUILD_PATH.mkdir(parents=True, exist_ok=True)

    if os.environ.get("NOVA_BUILD_FORCE_DOWNLOAD") is not None:
        if os.path.exists(NOVA_PATH):
            shutil.rmtree(NOVA_PATH)
    
        if os.path.exists(BUILD_PATH / "nova-physics-main"):
            shutil.rmtree(BUILD_PATH / "nova-physics-main")

    if NOVA_PATH.exists():
        print(
            "    \n"
            "    fetch_nova.py:\n"
            "    =========================================\n"
            "    Using the existing Nova repository.\n"
            "    =========================================\n"
            "    \n"
        )
        return

    build_type = os.environ.get("NOVA_BUILD", "stable").lower()

    if build_type == "nightly":
        download_nightly()
    elif build_type == "stable":
        download_stable()
    else:
        raise ValueError(
            f"Invalid NOVA_BUILD value: '{build_type!r}'. "
            "Expected 'stable' or 'nightly'."
        )


if __name__ == "__main__":
    ensure_nova_source()