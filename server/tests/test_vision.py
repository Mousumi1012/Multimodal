import unittest

from PIL import Image

from vision import Camera, _change_mean, _has_image, _same_view, _small_gray


class VisionHelpersTests(unittest.TestCase):
    def test_camera_defaults_bound_sampling_and_context(self):
        camera = Camera()
        self.assertEqual(camera.sample_interval_s, 0.5)
        self.assertEqual(camera.max_keyframes, 1)
        self.assertEqual(camera.image_size, 336)
        self.assertEqual(camera.keyframes.maxlen, 1)

    def test_thumbnail_is_small_grayscale(self):
        gray = _small_gray(Image.new("RGB", (320, 240), "black"))
        self.assertEqual(gray.mode, "L")
        self.assertEqual(gray.size, (64, 64))

    def test_scene_difference_ignores_identical_views(self):
        black = Image.new("L", (64, 64), 0)
        white = Image.new("L", (64, 64), 255)
        self.assertEqual(_change_mean(black, black), 0.0)
        self.assertEqual(_change_mean(white, black), 255.0)
        self.assertTrue(_same_view(black, black.copy()))
        self.assertFalse(_same_view(black, white))

    def test_image_message_detection(self):
        self.assertTrue(_has_image({"content": [{"type": "image_url"}]}))
        self.assertTrue(_has_image({"content": [{"type": "input_image"}]}))
        self.assertFalse(_has_image({"content": [{"type": "text", "text": "hello"}]}))
        self.assertFalse(_has_image({"content": "plain text"}))


if __name__ == "__main__":
    unittest.main()
