from pathlib import Path
import unittest

from streamlit.testing.v1 import AppTest


class PhotoCounterTests(unittest.TestCase):
    def test_example_at_two_thresholds(self):
        app = AppTest.from_file(str(Path(__file__).with_name("app.py")), default_timeout=90).run()
        for threshold, expected in [(0.25, {"person": 1, "sports ball": 1}), (0.80, {"person": 1})]:
            with self.subTest(threshold=threshold):
                app.slider[0].set_value(threshold).run()
                app.button[0].click().run()
                self.assertFalse(app.exception)
                self.assertFalse(app.error)
                counts = app.table[0].value.set_index("종류")["개수"].to_dict()
                self.assertEqual(counts, expected)
                self.assertIn(f"총 {sum(counts.values())}개 · {len(counts)}종", [m.value for m in app.markdown])

    def test_upload_without_file(self):
        app = AppTest.from_file(str(Path(__file__).with_name("app.py")), default_timeout=90).run()
        app.radio[0].set_value("내 사진").run()
        self.assertFalse(app.exception)
        self.assertTrue(app.info)
        self.assertFalse(app.table)
