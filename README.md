# NavLot26.github.io
Personal Portfolio Website

## Project pages

Project page content lives in `contents/<project-slug>/project.md`. Put that
project's images and videos in the same folder, then reference them with paths
relative to the Markdown file, for example:

```md
![Prototype](prototype.png)

![Demo video](demo.mp4)
```

Markdown headings, paragraphs, ordered and unordered lists, images, and embedded
videos are supported. Add projects to `projects.json` and create a matching
folder with a `project.md`, then generate the pages and navigation with:

```sh
python3 scripts/generate_projects.py
```

The generator also discovers `.mp4` and `.png` files directly inside
`contents/home/` and updates the home-page collage list. Run it after adding or
removing home media.

To resize and compress those home images and videos to a maximum dimension of
480 pixels, run:

```sh
python3 scripts/compress_home_media.py
```

Media already within the 480-pixel dimension limit is skipped, so the script
can be rerun after adding files. This replaces the originals in
`contents/home/`. The script requires Pillow and `ffmpeg` (including `ffprobe`);
an alternate folder can be passed as its first argument.

To compress project MP4 videos and limit either dimension to 1080 pixels, run:

```sh
python3 scripts/compress_project_videos.py
```

Videos already within the 1080-pixel dimension limit are skipped, so the script
can be rerun after adding files. This replaces MP4s in the project folders
listed in `projects.json`, excluding `contents/home/`. It requires `ffmpeg`
(including `ffprobe`).

## Repository layout

- `contents/` contains project Markdown and media.
- `projects/` contains the project-page template and generated project pages.
- `scripts/` contains project-generation, media-conversion, and test scripts.
