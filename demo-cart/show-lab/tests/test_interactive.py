"""Build-time constraints for the three-button preview."""
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import afterburn
import interactive
import neon
import psg_lab


class InteractiveTests(unittest.TestCase):
    def test_fixed_camera_and_car(self):
        data = afterburn.motion(1,2,3,4,pulse=True,hills=True,calm=True)
        frames = list(struct.iter_unpack('>297H',data))
        self.assertEqual(len(frames),384)
        straight = 0
        for frame in frames:
            self.assertEqual(frame[0],0)
            self.assertEqual(frame[224],(-96)&1023)
            self.assertEqual((frame[241],frame[244],frame[248]),(295,256,288))
            centre = frame[105:225]
            straight += len(set(centre))==1
            self.assertLessEqual(max(centre)-min(centre),36)
            # A curve may approach the car from either side, without ripples.
            self.assertIn(list(centre),[sorted(centre),sorted(centre,reverse=True)])
        self.assertGreater(straight,170)

    def test_attraction_with_badge(self):
        for t in range(768):
            sat = neon.swarm(t,0,768,pulse=True)
            heights = sorted((y-232)*interactive.ATTRACTION//64 for y,_,_,_ in struct.iter_unpack('>4H',sat))
            # Leave two 16-pixel slots for the 32-pixel indicator.
            self.assertTrue(all(b-a>=16 for a,b in zip(heights,heights[18:])))

    def test_psg_table(self):
        records = list(struct.iter_unpack('>4H',psg_lab.records()))
        self.assertEqual(len(records),10*16*16)
        for i,(pitch,third,fifth,flags) in enumerate(records):
            mode = i//256
            self.assertEqual(bool(pitch),not (mode==6 and i%2))
            self.assertEqual(bool(third and fifth),mode==7)
            self.assertEqual(flags&255,{1:0xe7,2:0xe3}.get(mode,0))
            self.assertLess(flags>>8,41)
            self.assertLess(max(pitch,third,fifth),1024)

    def test_wire_frames(self):
        for tilt,trail in ((0,1),(1,0),(1,1)):
            for f in range(16):
                pixels = interactive.wire(f,tilt,trail)
                self.assertEqual(len(pixels),96)
                self.assertTrue(all(len(row)==96 and max(row)<=15 for row in pixels))
