"""Brass Transit — original B-flat ska-jazz tune, 120 BPM, 90 bars."""
from night_drive import PATCHES as NIGHT_PATCHES

# Fast brass attacks, a softer second horn, plucked bass and two carriers
# at 2:3 for the clipped fifth on each upbeat. Share the FM drum kit.
PATCHES = (
    ('trumpet', 0x24, ((1,19,26,14,2,0x39),(1,17,25,7,2,0x2B),
                        (2,27,27,16,3,0x49),(0x31,22,25,8,3,0x3B))),
    ('low_brass', 0x1C, ((1,23,25,13,3,0x38),(1,21,24,8,3,0x3B),
                         (2,30,26,14,4,0x48),(1,28,24,9,3,0x3B))),
    ('upright', 0x14, ((1,32,31,16,8,0x78),(1,12,31,11,6,0x5B),
                       (3,31,31,21,9,0x98),(2,24,31,15,7,0x8B))),
    ('upstroke', 0x1C, ((6,29,31,20,10,0x9C),(2,20,31,16,11,0x8E),
                        (3,31,31,19,10,0x9C),(3,23,31,16,11,0x8E))),
    *NIGHT_PATCHES[4:],
)

# One bar per line. Dots are rests, equals sustain the previous note.
# Each pair is a horn voicing. A single pitch leaves the lower player free.
HEAD = (
    'D5/Bb4 . F5/D5 = . D5 C5/A4 .',
    '. Bb4 G4 . . Bb4/D4 D5/G4 .',
    'C5/G4 = . Eb5/C5 . G5/Eb5 = .',
    'F5/D5 . Eb5/C5 . C5/A4 = . A4/F4',
    'Bb4/F4 . D5/Bb4 = . F5/D5 . G5/Eb5',
    'G5/Eb5 . F5/D5 . Eb5/C5 . D5/Bb4 .',
    'C5/A4 = . A4/F4 . C5/A4 D5/Bb4 .',
    'Bb4/F4 = = . . . . C5/A4',
)
BRIDGE = (
    '. G4 Bb4 C5 D5 = . F5',
    'Eb5/C5 = . C5 . Bb4/G4 . G4/Eb4',
    'A4/F4 . C5/A4 . F5 = E5 Eb5',
    'D5/Bb4 = = . . F4 G4 A4',
    'Bb4/G4 . D5/Bb4 . G5 = . F5',
    'E5/C5 = . D5 . C5/G4 . G4/E4',
    'A4/F4 . Bb4/G4 . C5/A4 . Eb5/C5 .',
    'D5/Bb4 . C5/A4 . . . . A4/F4',
)
SOLO = (
    'F4 G4 Bb4 C5 D5 = . F5',
    'G5 = F5 D5 . Bb4 A4 G4',
    '. Eb4 G4 Bb4 C5 Eb5 G5 =',
    'A5 G5 F5 Eb5 C5 = . A4',
    'Bb4 = . D5 F5 G5 Ab5 A5',
    'Bb5 = G5 Eb5 . D5 C5 Bb4',
    'A4 C5 Eb5 F5 . Eb5 C5 A4',
    'Bb4 = = . . F4 G4 A4',
)
# Quarter-note walking lines with approach notes into the next bar.
WALK = (
    'Bb2 D3 F3 F#3', 'G2 Bb2 D3 Db3', 'C3 Eb3 G3 Gb3', 'F2 A2 C3 B2',
    'Bb2 A2 G2 F2', 'Eb2 G2 Bb2 E2', 'F2 A2 C3 A2', 'Bb2 D3 C3 B2',
)
MIDDLE = (
    'Eb2 G2 Bb2 B2', 'C3 Bb2 G2 Gb2', 'F2 A2 C3 A2', 'Bb2 D3 F3 F#3',
    'G2 Bb2 D3 Db3', 'C3 E3 G3 Gb3', 'F2 A2 C3 Eb3', 'F2 Eb2 C3 A2',
)
FORM = ('head','bridge','reply','solo','head','dub','bridge','solo','reply','shout','head','tag')


def compose(pitch):
    song = bytearray()
    for section in FORM:
        lines = BRIDGE if section == 'bridge' else SOLO if section == 'solo' else HEAD
        for bar, line in enumerate(lines[:2] if section == 'tag' else lines):
            walk = (MIDDLE if section == 'bridge' else WALK)[bar].split()
            if section == 'tag':
                walk = ('C3 Eb3 G3 Gb3', 'F2 A2 C3 A2')[bar].split()
                line = ('Eb5/C5 . G5/Eb5 . C5/G4 = . .', 'A4/F4 . C5/A4 . F5/C5 . . .')[bar]
            horns = line.split()
            assert len(horns) == 8
            high, low = ['-']*16, ['-']*16
            for i, token in enumerate(horns):
                if token in ('.','=') or (section == 'dub' and bar < 4):
                    continue
                end = i+1
                while end < 8 and horns[end]=='=':
                    end += 1
                length = 2*(end-i) if end>i+1 or section=='shout' else 1
                for track, note in zip((high,low),token.split('/')):
                    track[2*i:2*i+length] = [note]+['=']*(length-1)
            if section == 'reply' and bar%2:
                high, low = low, high
            if section == 'solo':
                low[6] = low[14] = walk[0][:-1]+'4'
            for row, (hi,lo) in enumerate(zip(high,low)):
                beat = row // 4
                bass = (walk[beat], '=', '=', '-')[row%4]
                chop = walk[0][:-1]+'3' if row%4==2 else '-'
                kick = 'Bb1' if row in (0,8) or (bar%2 and row==6) else '-'
                snare = 'D3' if row in (4,12) or (bar==7 and row in (10,14)) else '-'
                if section == 'dub' and bar < 4:
                    kick = 'Bb1' if row==8 else '-'
                for token in (hi,lo,bass,chop,kick,snare):
                    song.extend(pitch(token))
                song.extend(bytes(4))
    assert len(song)==90*16*16
    return bytes(song)
