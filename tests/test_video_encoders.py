"""A compiled encoder is offered only when a short local encode succeeds."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from flinteye_app import video_encoders


class EncoderProbeTests(unittest.TestCase):
    def test_filters_out_a_failed_hardware_probe_and_refreshes_cached_results(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            binary = str(Path(sys.executable).resolve())
            cache = video_encoders.EncoderProbeCache()
            size = (640, 480)
            pretend_platform = ("h264_vaapi", "h264_nvenc", "libx264")
            with (patch.object(video_encoders.sys, "platform", "linux"),
                  patch.object(video_encoders, "_render_nodes", return_value=("/dev/dri/renderD129",)),
                  patch.object(video_encoders, "preferred_encoders_for_platform", return_value=pretend_platform),
                  patch.object(video_encoders, "get_available_encoders", return_value=set(pretend_platform)) as listed,
                  patch.object(video_encoders, "_verify_encode", side_effect=[True, True, False, True, True, True]) as tested):
                first = cache.get(binary, cwd=str(work), size=size)
                self.assertEqual([(entry.name, entry.kind) for entry in first],
                                 [("libx264", "cpu"), ("h264_vaapi", "gpu")])
                self.assertEqual(tested.call_args_list[1].args, (binary, "h264_vaapi", "/dev/dri/renderD129"))
                self.assertEqual(cache.get(binary, cwd=str(work), size=size), first)
                self.assertEqual(listed.call_count, 1)
                refreshed = cache.get(binary, cwd=str(work), size=size, refresh=True)
                self.assertEqual({entry.name for entry in refreshed}, set(pretend_platform))
                self.assertEqual(listed.call_count, 2)

    def test_vaapi_and_qsv_use_hardware_frames_and_explicit_choices_remain_explicit(self):
        with patch.object(video_encoders.sys, "platform", "linux"):
            self.assertIn("vaapi=flinteye_video:/dev/dri/renderD129",
                          video_encoders.encoder_device_args("h264_vaapi", "/dev/dri/renderD129"))
            self.assertIn("qsv=flinteye_video:hw,child_device_type=vaapi,child_device=/dev/dri/renderD129",
                          video_encoders.encoder_device_args("h264_qsv", "/dev/dri/renderD129"))
        self.assertEqual(video_encoders.encoder_upload_filter("h264_vaapi"), "format=nv12,hwupload")
        self.assertEqual(video_encoders.encoder_output_args("h264_vaapi"), ["-c:v", "h264_vaapi"])
        self.assertEqual(video_encoders.build_encoder_candidates({"libx264", "h264_vaapi"}, "h264_vaapi"), ["h264_vaapi"])
        with self.assertRaisesRegex(ValueError, "not available"):
            video_encoders.build_encoder_candidates({"libx264"}, "h264_vaapi")
