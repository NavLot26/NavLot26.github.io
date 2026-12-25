from pathlib import Path
import subprocess


def convert_folder(folder_path):
    root = Path(folder_path).expanduser().resolve()

    if not root.is_dir():
        print(f"Error: folder does not exist: {root}")
        return

    import pillow_heif
    from PIL import Image

    pillow_heif.register_heif_opener()

    converted = 0
    skipped = 0
    failed = 0

    for source in root.rglob("*"):
        if not source.is_file():
            continue

        suffix = source.suffix.lower()

        if suffix == ".mov":
            destination = source.with_suffix(".mp4")
            if destination.exists():
                print(f"Skipping (output exists): {destination}")
                skipped += 1
                continue

            command = [
                "ffmpeg", "-n", "-i", str(source),
                "-c:v", "libx264", "-crf", "20", "-preset", "medium",
                "-c:a", "aac", "-movflags", "+faststart",
                str(destination)
            ]
            result = subprocess.run(command, capture_output=True, text=True)
            if result.returncode == 0:
                print(f"Converted: {source} -> {destination}")
                converted += 1
            else:
                print(f"FAILED: {source}\n{result.stderr[-1200:]}")
                failed += 1

        elif suffix in {".heic", ".heif"}:
            destination = source.with_suffix(".png")
            if destination.exists():
                print(f"Skipping (output exists): {destination}")
                skipped += 1
                continue

            try:
                with Image.open(source) as image:
                    image.save(destination, format="PNG")
                print(f"Converted: {source} -> {destination}")
                converted += 1
            except Exception as exc:
                print(f"FAILED: {source}: {exc}")
                failed += 1

    print(f"\nFinished: {converted} converted, {skipped} skipped, {failed} failed.")


def delete_remaining_media(folder_path):
    root = Path(folder_path).expanduser().resolve()

    if not root.is_dir():
        print(f"Error: folder does not exist: {root}")
        return

    deleted = 0
    failed = 0

    for source in root.rglob("*"):
        if not source.is_file() or source.suffix.lower() not in {".heic", ".heif", ".mov"}:
            continue

        try:
            source.unlink()
            print(f"Deleted: {source}")
            deleted += 1
        except OSError as exc:
            print(f"FAILED to delete {source}: {exc}")
            failed += 1

    print(f"\nCleanup finished: {deleted} deleted, {failed} failed.")


if __name__ == "__main__":
    folder = "contents/magnetic-levitator"
    convert_folder(folder)
    delete_remaining_media(folder)
