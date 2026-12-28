import json
import os
import stat
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
CONTENTS_DIR = ROOT / "contents"
PROJECTS_FILE = ROOT / "projects.json"
MAX_DIMENSION = 1080


def video_dimensions(source):
    try:
        result = subprocess.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "stream=width,height",
                "-of",
                "csv=s=x:p=0",
                str(source),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.CalledProcessError as error:
        details = (error.stderr or "").strip()
        message = details[-2000:] or "ffprobe failed without diagnostic output"
        raise RuntimeError(message) from error

    try:
        width, height = map(int, result.stdout.strip().splitlines()[0].split("x"))
    except (IndexError, ValueError) as error:
        raise RuntimeError("ffprobe did not return video dimensions") from error
    return width, height


def project_videos():
    projects = json.loads(PROJECTS_FILE.read_text(encoding="utf-8"))["projects"]
    videos = []
    for project in projects:
        project_dir = CONTENTS_DIR / project["slug"]
        if not project_dir.is_dir():
            raise FileNotFoundError(f"Project contents folder does not exist: {project_dir}")
        videos.extend(
            path
            for path in project_dir.rglob("*.mp4")
            if path.is_file()
        )
    return sorted(videos, key=lambda path: str(path).casefold())


def compress_video(source):
    width, height = video_dimensions(source)
    if width <= MAX_DIMENSION and height <= MAX_DIMENSION:
        return False

    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            prefix=f".{source.stem}.",
            suffix=source.suffix,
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
                "-map_metadata",
                "0",
                "-vf",
                (
                    "scale=w='min(1080,iw)':h='min(1080,ih)':"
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

        os.chmod(temporary, stat.S_IMODE(source.stat().st_mode))
        os.replace(temporary, source)
        return True
    except subprocess.CalledProcessError as error:
        details = (error.stderr or "").strip()
        message = details[-2000:] or "ffmpeg failed without diagnostic output"
        raise RuntimeError(message) from error
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main():
    videos = project_videos()
    if not videos:
        print("No MP4 videos found in project contents folders.")
        return 0

    compressed = 0
    skipped = 0
    failed = 0
    for source in videos:
        original_size = source.stat().st_size
        try:
            was_compressed = compress_video(source)
            if not was_compressed:
                print(f"Skipped: {source} (within {MAX_DIMENSION} px limit)")
                skipped += 1
                continue
            new_size = source.stat().st_size
            print(f"Compressed: {source} ({original_size} -> {new_size} bytes)")
            compressed += 1
        except (OSError, RuntimeError) as error:
            print(f"FAILED: {source}: {error}")
            failed += 1

    print(
        f"\nFinished: {compressed} compressed, {skipped} skipped, {failed} failed."
    )
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
