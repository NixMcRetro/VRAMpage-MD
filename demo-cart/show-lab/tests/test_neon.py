"""Native art size, rotation and sprite budgets for the neon preview."""
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import neon


class NeonTests(unittest.TestCase):
    def test_pose_tables(self):
        for scene, count in neon.POSES.items():
            frames = {neon.pose(scene, i) for i in range(count)}
            self.assertEqual(len(frames), count)
            self.assertEqual({len(frame) for frame in frames}, {96*96//2})

    def test_sprite_scanlines(self):
        for frame in range(192):
            sat = neon.swarm(frame, 1400, 192)
            lines = [0]*224
            for i, (y, size, _, _) in enumerate(struct.iter_unpack('>4H', sat)):
                self.assertEqual(size, 0x500 | (i+1) % neon.BALLS)
                for line in range(max(0, y-128), min(224, y-112)):
                    lines[line] += 1
            self.assertLessEqual(max(lines)*16, 320)
