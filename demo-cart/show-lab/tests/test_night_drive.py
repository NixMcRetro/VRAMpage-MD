"""Check the opt-in soundtrack independently of manifest packaging."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import night_drive
import brass_transit


class NightDriveTests(unittest.TestCase):
    def test_complete_fm_loop(self):
        for track in (night_drive, brass_transit):
            with self.subTest(track=track.__name__):
                self.check_loop(track)

    def check_loop(self, track):
        def pitch(token):
            return {'-': b'--', '=': b'=='}.get(token, b'ON')

        score = track.compose(pitch)
        self.assertEqual(len(score), 180 * 8 * 16)
        rows = [score[i:i+16] for i in range(0, len(score), 16)]
        self.assertTrue(all(row[12:] == bytes(4) for row in rows))
        if track is brass_transit:
            for i, row in enumerate(rows):
                self.assertEqual(row[6:8], b'ON' if i % 4 == 2 else b'--')
                self.assertEqual(row[4:6] == b'ON', i % 4 == 0)
        for channel in range(6):
            notes = [row[channel*2:channel*2+2] for row in rows]
            self.assertIn(b'ON', notes)
            self.assertNotEqual(notes[0], b'==')
            self.assertNotIn((b'--', b'=='), zip(notes, notes[1:]))
