import unittest

from src.main import SampleScheduler


class TestSampleScheduler(unittest.TestCase):
    def test_exact_distribution(self):
        # Common pairs
        pairs = [
            (16000, 30),
            (44100, 30),
            (48000, 60),
            (22050, 25),
        ]
        for sr, fps in pairs:
            with self.subTest(sr=sr, fps=fps):
                sched = SampleScheduler(sr, fps)
                seconds = 3
                total_frames = fps * seconds
                total = sum(sched.next() for _ in range(total_frames))
                expected = sr * seconds
                # Allow at most 1 sample drift due to integer division
                self.assertLessEqual(abs(total - expected), 1)


if __name__ == "__main__":
    unittest.main()

