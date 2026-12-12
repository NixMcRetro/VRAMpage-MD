"""Check Afterburn's VDP tables without the emulator."""
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import afterburn


class RoadTests(unittest.TestCase):
    def test_motion(self):
        patterns, cells, *sprites = afterburn.assets(854)
        self.assertEqual(len(cells), 4096)
        self.assertLessEqual(len(patterns), 0xC000)
        motion = afterburn.motion(*sprites)
        self.assertEqual(len(motion), 2*afterburn.WORDS*afterburn.FRAMES)
        frames = set()
        for words in struct.iter_unpack('>'+str(afterburn.WORDS)+'H', motion):
            frames.add(words[:224])
            for i in range(afterburn.SPRITES):
                y, size, attr, x = words[240+4*i:244+4*i]
                self.assertEqual(size & 127, (i+1)%afterburn.SPRITES)
                count = (1+((size>>10)&3))*(1+((size>>8)&3))
                self.assertLessEqual(32*((attr&2047)+count), len(patterns))
                self.assertTrue(0 < y < 512)
                if x == 512:
                    # A departing right lamp wraps to X=0. The VDP masks later
                    # sprites there, so none may share its 32 scanlines.
                    self.assertGreaterEqual(i, 8)
                    for later in words[244+4*i::4]:
                        self.assertGreaterEqual(abs(later-y), 32)
                else:
                    self.assertTrue(0 < x < 512)
        self.assertGreater(len(frames), 350)
