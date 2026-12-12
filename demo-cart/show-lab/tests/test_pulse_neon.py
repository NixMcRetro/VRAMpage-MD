"""Art, loop continuity and hardware sprite budgets for the Pulse preview."""
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import neon


class PulseNeonTests(unittest.TestCase):
    def test_native_tiles_and_palettes(self):
        for scene in neon.SCENES:
            tiles, cells = neon.backdrop(scene, 853, pulse=True)
            self.assertLessEqual(len(tiles), 853*32)
            self.assertEqual(len(cells), 2048)
            for frame in range(96):
                self.assertEqual(len(neon.palette(scene, frame, pulse=True)), 128)
            count = neon.POSES.get(scene, 0)
            if count:
                poses = [neon.pose(scene, i, pulse=True) for i in range(count)]
                self.assertEqual(len(set(poses)), count)
                self.assertEqual({len(p) for p in poses}, {neon.FRAME_BYTES})
                self.assertEqual(tiles[:neon.FRAME_BYTES], poses[0])

    def test_morphs_fit_display(self):
        previous = None
        for frame in range(769):
            sat = neon.swarm(frame % 768, 1400, 768, pulse=True)
            self.assertEqual(len(sat), neon.BALLS*8)
            lines = [0]*224
            positions = []
            for i, (y, size, _, x) in enumerate(struct.iter_unpack('>4H', sat)):
                self.assertEqual(size, 0x500 | (i+1) % neon.BALLS)
                self.assertTrue(128 <= x <= 432 and 128 <= y <= 336)
                for line in range(y-128, y-112):
                    lines[line] += 1
                positions.append((x, y))
            self.assertLessEqual(max(lines)*16, 320)
            # Depth sorting can swap SAT links, so match spatial neighbours.
            if previous:
                for x, y in positions:
                    self.assertTrue(any(abs(x-u)<=7 and abs(y-v)<=7 for u, v in previous))
            previous = positions

    def test_weather_and_moving_horizon(self):
        import afterburn
        tiles, _, *sprites = afterburn.assets(853, pulse=True)
        records = afterburn.motion(*sprites, pulse=True, hills=True)
        self.assertEqual(len(records), 2*(afterburn.WORDS+1)*afterburn.FRAMES)
        travel = set()
        for record in struct.iter_unpack('>'+str(afterburn.WORDS+1)+'H', records):
            travel.add((record[0]+512)%1024-512)
            lines = [0]*224
            for i in range(afterburn.SPRITES):
                y, size, attr, x = record[241+4*i:245+4*i]
                width, height = 1+(size>>10&3), 1+(size>>8&3)
                self.assertTrue(0<x<512)
                self.assertLessEqual(32*((attr&2047)+width*height),len(tiles))
                for line in range(max(0,y-128),min(224,y-128+8*height)):
                    lines[line] += width*8
            self.assertLessEqual(max(lines),320)
        self.assertEqual(travel,set(range(-7,8)))
        for night in (False, True):
            weather = afterburn.weather(night)
            self.assertEqual(len(weather),afterburn.FRAMES*64)
            self.assertEqual(weather[-64:],afterburn.palette(night)[:64])
            self.assertTrue(all(not word&0xf111 for word, in struct.iter_unpack('>H',weather)))
