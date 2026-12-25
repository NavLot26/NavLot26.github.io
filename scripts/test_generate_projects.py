import tempfile
import unittest
from pathlib import Path

from scripts import generate_projects


class MarkdownRenderingTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_root = generate_projects.ROOT
        generate_projects.ROOT = Path(self.temp_dir.name)
        project_dir = generate_projects.ROOT / "contents" / "raycasting-shooter"
        project_dir.mkdir(parents=True)
        (project_dir / "shooter8.png").write_bytes(b"image")
        (project_dir / "shooter1.mp4").write_bytes(b"video")
        home_dir = generate_projects.ROOT / "contents" / "home"
        home_dir.mkdir(parents=True)
        (home_dir / "picture.PNG").write_bytes(b"image")
        (home_dir / "clip.mp4").write_bytes(b"video")
        (home_dir / "notes.md").write_text("not media", encoding="utf-8")
        subdir = home_dir / "nested"
        subdir.mkdir()
        (subdir / "ignored.png").write_bytes(b"image")

    def tearDown(self):
        generate_projects.ROOT = self.original_root
        self.temp_dir.cleanup()

    def test_renders_headings_paragraphs_and_lists(self):
        rendered = generate_projects.render_markdown(
            "# Overview\n\nA **short** paragraph.\n\n- First\n- Second\n\n1. Third",
            "raycasting-shooter",
        )

        self.assertIn("<h1>Overview</h1>", rendered)
        self.assertIn("<p>A <strong>short</strong> paragraph.</p>", rendered)
        self.assertIn("<ul><li>First</li><li>Second</li></ul>", rendered)
        self.assertIn("<ol><li>Third</li></ol>", rendered)

    def test_renders_relative_images_and_videos(self):
        rendered = generate_projects.render_markdown(
            "![Screenshot](shooter8.png)\n\n![Demo](shooter1.mp4)",
            "raycasting-shooter",
        )

        self.assertIn('src="../contents/raycasting-shooter/shooter8.png"', rendered)
        self.assertIn(
            '<source src="../contents/raycasting-shooter/shooter1.mp4" type="video/mp4">',
            rendered,
        )
        self.assertIn(
            '<video autoplay loop muted playsinline preload="metadata">', rendered
        )
        self.assertNotIn("<video controls", rendered)

    def test_inline_video_autoplays_loops_muted_without_controls(self):
        rendered = generate_projects.render_markdown(
            "Watch this: ![Demo](shooter1.mp4)", "raycasting-shooter"
        )

        self.assertIn(
            '<video class="project-inline-video" autoplay loop muted playsinline '
            'preload="metadata">',
            rendered,
        )
        self.assertNotIn("<video controls", rendered)

    def test_rejects_media_outside_the_project_folder(self):
        with self.assertRaises(ValueError):
            generate_projects.render_markdown(
                "![Outside](../home/shooter8.png)", "raycasting-shooter"
            )

    def test_navigation_links_match_page_locations(self):
        projects = [{"slug": "raycasting-shooter", "title": "Raycasting Shooter"}]

        home_navigation = generate_projects.navigation(projects)
        project_navigation = generate_projects.navigation(
            projects, "raycasting-shooter", project_pages=True
        )

        self.assertIn('href="projects/raycasting-shooter.html"', home_navigation)
        self.assertIn('href="../index.html"', project_navigation)
        self.assertIn('href="raycasting-shooter.html"', project_navigation)

    def test_home_media_is_discovered_from_directory(self):
        self.assertEqual(
            generate_projects.home_media_files(), ["clip.mp4", "picture.PNG"]
        )

        updated = generate_projects.update_home_media(
            f"{generate_projects.HOME_MEDIA_START}{generate_projects.HOME_MEDIA_END}",
            generate_projects.home_media_files(),
        )
        self.assertIn(
            '<script id="home-media-files" type="application/json">'
            '["clip.mp4", "picture.PNG"]</script>',
            updated,
        )


if __name__ == "__main__":
    unittest.main()
