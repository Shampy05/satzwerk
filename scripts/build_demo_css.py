"""Compile the demo page's CSS with the pinned Tailwind standalone CLI (`make css`).

The CLI is downloaded once into `.bin/`, checked against its published SHA-256,
and run over `src/ai/demo_html.py`. The output is committed together with a
stamp of its inputs, so `tests/ai/test_demo_css.py` can tell when it is stale
without needing the CLI.
"""

from __future__ import annotations

import argparse
import hashlib
import platform
import subprocess
import sys
import urllib.request
from pathlib import Path

TAILWIND_VERSION = "3.4.17"
CLI_CHECKSUMS = {
    "macos-arm64": "a1d0c7985759accca0bf12e51ac1dcbf0f6cf2fffb62e6e0f62d091c477a10a3",
    "macos-x64": "6cbdad74be776c087ffa5e9a057512c54898f9fe8828d3362212dfe32fc933a3",
    "linux-arm64": "69b1378b8133192d7d2feb12a116fa12d035594f58db3eff215879e4ad8cf39b",
    "linux-x64": "7d24f7fa191d2193b78cd5f5a42a6093e14409521908529f42d80b11fde1f1d4",
}

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "web" / "tailwind.config.js"
INPUT = ROOT / "web" / "demo.input.css"
SOURCE = ROOT / "src" / "ai" / "demo_html.py"
OUTPUT = ROOT / "src" / "ai" / "demo.css"
STAMP = ROOT / "src" / "ai" / "demo.css.sha256"
BIN_DIR = ROOT / ".bin"


def input_digest() -> str:
    """Hash everything the compiled CSS depends on."""
    digest = hashlib.sha256(f"tailwindcss {TAILWIND_VERSION}\n".encode())
    for path in (CONFIG, INPUT, SOURCE):
        digest.update(path.relative_to(ROOT).as_posix().encode() + b"\0")
        digest.update(path.read_bytes() + b"\0")
    return digest.hexdigest()


def is_current() -> bool:
    return STAMP.exists() and STAMP.read_text().strip() == input_digest()


def platform_key() -> str:
    system = {"Darwin": "macos", "Linux": "linux"}.get(platform.system())
    machine = {
        "arm64": "arm64",
        "aarch64": "arm64",
        "x86_64": "x64",
        "AMD64": "x64",
    }.get(platform.machine())
    key = f"{system}-{machine}"
    if key not in CLI_CHECKSUMS:
        raise SystemExit(
            f"No pinned Tailwind CLI for {platform.system()} {platform.machine()}"
        )
    return key


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ensure_cli() -> Path:
    key = platform_key()
    expected = CLI_CHECKSUMS[key]
    cli = BIN_DIR / f"tailwindcss-{TAILWIND_VERSION}-{key}"
    if cli.exists() and sha256_file(cli) == expected:
        return cli
    BIN_DIR.mkdir(exist_ok=True)
    url = (
        "https://github.com/tailwindlabs/tailwindcss/releases/download/"
        f"v{TAILWIND_VERSION}/tailwindcss-{key}"
    )
    print(f"Downloading {url}")
    partial = cli.with_suffix(".partial")
    with urllib.request.urlopen(url, timeout=120) as response:
        partial.write_bytes(response.read())
    actual = sha256_file(partial)
    if actual != expected:
        partial.unlink()
        raise SystemExit(
            f"Checksum mismatch for {url}: got {actual}, expected {expected}"
        )
    partial.chmod(0o755)
    partial.replace(cli)
    return cli


def build() -> None:
    cli = ensure_cli()
    subprocess.run(
        [
            str(cli),
            "--config",
            str(CONFIG),
            "--input",
            str(INPUT),
            "--output",
            str(OUTPUT),
            "--minify",
        ],
        cwd=ROOT,
        check=True,
    )
    OUTPUT.write_text(OUTPUT.read_text().strip() + "\n")
    STAMP.write_text(input_digest() + "\n")
    print(f"Wrote {OUTPUT.relative_to(ROOT)} ({OUTPUT.stat().st_size} bytes)")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="Fail if the compiled CSS is stale"
    )
    args = parser.parse_args(argv)
    if args.check:
        if is_current():
            return 0
        print("src/ai/demo.css is stale. Run `make css`.", file=sys.stderr)
        return 1
    build()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
