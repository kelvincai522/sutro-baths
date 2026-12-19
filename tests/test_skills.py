from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SKILLS = Path(__file__).resolve().parents[1] / ".agents" / "skills"
MOTION = SKILLS / "blender-metahuman" / "scripts" / "check_motion.py"
MOVIE = SKILLS / "blender-location-film" / "scripts" / "check_delivery.py"


class SkillChecks(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def invoke(self, expected, *args):
        result = subprocess.run([sys.executable, *args], text=True, capture_output=True)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def motion(self, second, expected, *args):
        path = self.root / "track.csv"
        path.write_text("frame,joint,x,y,z,qw,qx,qy,qz\n1,hand,0,0,0,1,0,0,0\n" + second)
        return self.invoke(expected, MOTION, path, "--max-degrees", "30", *args)

    def test_sign_and_contact(self):
        hold = ("--contact", "hand", "1", "2", "0.01")
        self.motion("2,hand,0,0,0,-1,0,0,0", 0, *hold)
        result = self.motion("2,hand,0.04,0,0,0,1,0,0", 1, *hold)
        self.assertIn("drift", result)
        self.assertIn("step", result)

    def test_roundoff_at_contact_limit(self):
        self.motion("2,hand,0.01200000000000001,0,0,1,0,0,0", 0,
                    "--contact", "hand", "1", "2", "0.012")

    def test_gaps_and_invalid_poses(self):
        self.assertIn("gap", self.motion("3,hand,0,0,0,1,0,0,0", 1))
        for bad in ("2,hand,0,0,0,0,0,0,0", "2,hand,nan,0,0,1,0,0,0", "1,hand,0,0,0,1,0,0,0"):
            self.motion(bad, 2)

    @unittest.skipUnless(shutil.which("ffprobe") and shutil.which("ffmpeg"), "requires FFmpeg")
    def test_movie(self):
        path = self.root / "sample.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                        "testsrc2=size=320x180:rate=24000/1001", "-frames:v", "6",
                        "-c:v", "mpeg4", path], check=True)
        spec = [MOVIE, path, "--width", "320", "--height", "180",
                "--frames", "6", "--fps", "24000/1001"]
        self.invoke(0, *spec)
        for option, error in [(("--width", "640"), "dimensions"), (("--frames", "5"), "frames"),
                              (("--fps", "24"), "frame rate"), (("--require-audio",), "missing audio")]:
            self.assertIn(error, self.invoke(2, *spec, *option))


if __name__ == "__main__":
    unittest.main()
