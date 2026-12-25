import argparse
import os
import stat
import subprocess
import tempfile
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DIRECTORY = ROOT / "contents" / "home"
MAX_DIMENSION = 480


def replace_with_temp_file(source, temporary):
    os.chmod(temporary, stat.S_IMODE(source.stat().st_mode))
    os.replace(temporary, source)


def compress_image(source):
    temporary = None
    try:
        with Image.open(source) as image:
            image.thumbnail(
                (MAX_DIMENSION, MAX_DIMENSION),
                Image.Resampling.LANCZOS,
            )
            save_options = {
                "format": "PNG",
                "optimize": True,
                "compress_level": 9,
            }
            for metadata in ("icc_profile", "exif"):
                if metadata in image.info:
                    save_options[metadata] = image.info[metadata]

            with tempfile.NamedTemporaryFile(
                prefix=f".{source.stem}.",
                suffix=".png",
                dir=source.parent,
                delete=False,
            ) as output:
                temporary = Path(output.name)

            image.save(temporary, **save_options)

        replace_with_temp_file(source, temporary)
        return True
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def compress_video(source):
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            prefix=f".{source.stem}.",
            suffix=".mp4",
            dir=source.parent,
            delete=False,
        ) as output:
            temporary = Path(output.name)

        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(source),
                "-map",
                "0:v:0",
                "-map",
                "0:a?",
                "-vf",
                (
                    "scale=w='min(480,iw)':h='min(480,ih)':"
                    "force_original_aspect_ratio=decrease:force_divisible_by=2"
                ),
                "-c:v",
                "libx264",
                "-crf",
                "26",
                "-preset",
                "medium",
                "-c:a",
                "aac",
                "-b:a",
                "128k",
                "-movflags",
                "+faststart",
                str(temporary),
            ],
            check=True,
            capture_output=True,
            text=True,
        )

        replace_with_temp_file(source, temporary)
        return True
    except subprocess.CalledProcessError as error:
        details = (error.stderr or "").strip()
        message = details[-2000:] or "ffmpeg failed without diagnostic output"
        raise RuntimeError(message) from error
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Resize PNGs and MP4s in a folder to a maximum 480 px dimension, "
            "compressing and replacing each original file."
        )
    )
    parser.add_argument(
        "directory",
        nargs="?",
        type=Path,
        default=DEFAULT_DIRECTORY,
        help=f"folder to process (default: {DEFAULT_DIRECTORY})",
    )
    args = parser.parse_args()
    directory = args.directory.expanduser().resolve()
    if not directory.is_dir():
        parser.error(f"folder does not exist: {directory}")

    media_files = sorted(
        (
            path
            for path in directory.iterdir()
            if path.is_file() and path.suffix.lower() in {".png", ".mp4"}
        ),
        key=lambda path: path.name.casefold(),
    )
    if not media_files:
        print(f"No PNG or MP4 files found in {directory}")
        return 0

    processed = 0
    failed = 0
    for source in media_files:
        original_size = source.stat().st_size
        try:
            if source.suffix.lower() == ".png":
                compress_image(source)
            else:
                compress_video(source)
            new_size = source.stat().st_size
            print(f"Compressed: {source.name} ({original_size} -> {new_size} bytes)")
            processed += 1
        except (OSError, RuntimeError, Image.DecompressionBombError) as error:
            print(f"FAILED: {source.name}: {error}")
            failed += 1

    print(f"\nFinished: {processed} compressed, {failed} failed.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
