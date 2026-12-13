import unittest
from tools import frame, shoot, verify


class Workflow(unittest.TestCase):
    def test_limits(self):
        self.assertEqual(frame.limits(False), 1440)
        self.assertEqual(frame.limits(True), 288)
        for bad in ("--shore 289", "0", "1441", "35 --last 12"):
            args = frame.parser().parse_args(["Example.blend", "--dry-run", *bad.split()])
            with self.assertRaises(ValueError):
                frame.invocation(args)

    def test_render_is_local(self):
        args = frame.parser().parse_args(["local project.blend", "24", "--dry-run", "--shore", "--preview"])
        cmd = frame.invocation(args)
        self.assertIn("--disable-autoexec", cmd)
        self.assertEqual(cmd[-1], "preview")
        self.assertEqual(cmd[-6], "shore")
        self.assertEqual(cmd[-4:-2], ["24", "24"])

    def test_caps(self):
        for shore in (True, False):
            for f in range(1, frame.limits(shore)+1):
                cap, floor, threshold = shoot.exposure(shore, f)
                self.assertLess(floor, cap)
                self.assertLess(threshold, .05)
        self.assertEqual(shoot.exposure(False, 433), (88, 11, .036))
        self.assertEqual(shoot.exposure(False, 506), (116, 14, .032))
        self.assertEqual(shoot.exposure(True, 279), (84, 10, .04))

    def test_missing_video(self):
        with self.assertRaisesRegex(ValueError, "Missing video"):
            verify.validate({"streams":[]}, "hall")


def fixture(edition):
    n = verify.FRAMES[edition]
    seconds = n / 24
    timing = {"start_time": "0", "duration": str(seconds)}
    w, h = (1920, 1080) if edition == "hd" else (3840, 2160)
    picture = dict(timing, codec_type="video", width=w, height=h, r_frame_rate="24/1",
                   avg_frame_rate="24/1", nb_frames=str(n), codec_name="h264",
                   pix_fmt="yuv420p", color_space="bt709", color_transfer="bt709",
                   color_primaries="bt709")
    if edition == "hdr":
        picture.update(codec_name="hevc", codec_tag_string="hvc1", pix_fmt="yuv420p10le",
                       color_space="bt2020nc", color_transfer="smpte2084", color_primaries="bt2020")
    audio = dict(timing, codec_type="audio", codec_name="aac", sample_rate="48000",
                 time_base="1/48000", duration_ts=n*2000, channels=2)
    captions = dict(codec_type="subtitle", codec_name="mov_text", disposition={"default": 0})
    cuts = []
    if edition != "shore":
        start = 12. if edition == "combined" else 0.
        cuts = [start + i*60/11 for i in range(12)]
        if start:
            cuts.insert(0, 0.)
    chapters = [dict(start_time=a, end_time=b, tags={"title": str(i)})
                for i, (a, b) in enumerate(zip(cuts, cuts[1:]))]
    return dict(streams=[picture, audio, captions], chapters=chapters, format=timing)


class Delivery(unittest.TestCase):
    def test_each_edition(self):
        for edition in verify.FRAMES:
            with self.subTest(edition=edition):
                verify.validate(fixture(edition), edition)

    def test_color(self):
        movie = fixture("hdr")
        movie["streams"][0]["color_transfer"] = "bt709"
        with self.assertRaisesRegex(ValueError, "color metadata"):
            verify.validate(movie, "hdr")

    def test_join(self):
        movie = fixture("combined")
        movie["chapters"][0]["end_time"] = movie["chapters"][1]["start_time"] = 12.1
        with self.assertRaisesRegex(ValueError, "Shore to hall"):
            verify.validate(movie, "combined")

    def test_audio_length(self):
        movie = fixture("shore")
        movie["streams"][1]["duration_ts"] -= 1
        with self.assertRaisesRegex(ValueError, "mix length"):
            verify.validate(movie, "shore")


if __name__ == "__main__":
    unittest.main()
