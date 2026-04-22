import sys
from pathlib import Path


def _project_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return Path(__file__).resolve().parent.parent


PROJECT_ROOT = _project_root()

LOGO_PATH = PROJECT_ROOT.joinpath("assets", "logo.png")
ASSETS_DIR = PROJECT_ROOT.joinpath("assets")


def project_path(*parts: str) -> Path:
    return PROJECT_ROOT.joinpath(*parts)


def asset_path(filename: str) -> Path:
    return ASSETS_DIR.joinpath(filename)
