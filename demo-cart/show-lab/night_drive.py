"""Night Drive — original 120 BPM six-channel YM2612 score, 16 rows per bar."""

# Two independent operator pairs per voice (algorithm 4). The kick's short
# modulator transient decays into a low sine. Feedback colours the backbeat.
PATCHES = (
    ('glass_lead', 0x14, ((1,25,30,12,4,0x57), (1,17,28,9,3,0x39),
                          (3,35,31,15,6,0x87), (0x31,23,27,10,4,0x49))),
    ('tines', 0x0C, ((5,27,31,16,7,0x87), (1,23,31,12,5,0x59),
                     (2,42,31,15,7,0x87), (0x71,29,30,11,5,0x59))),
    ('rubber_bass', 0x24, ((1,27,31,16,7,0x69), (1,11,31,10,5,0x4B),
                           (2,36,31,19,9,0x99), (2,24,31,15,6,0x7B))),
    ('velvet', 0x0C, ((2,41,29,12,6,0x69), (1,23,27,10,4,0x48),
                      (1,45,28,11,5,0x59), (0x21,30,27,9,4,0x48))),
    ('kick', 0x24, ((3,8,31,27,20,0xFF), (1,4,31,15,14,0xFF),
                    (7,14,31,29,22,0xFF), (2,17,31,23,17,0xFF))),
    ('snare', 0x3C, ((13,1,31,12,5,0x44), (7,16,31,17,14,0xFF),
                     (3,25,31,23,15,0xFF), (1,17,31,19,14,0xFF))),
)

# Bass, fifth, upper guide tones. Keep common tones through chord changes.
CHORDS = {
    'Dm9':   ('D2','A2','F4','C4'),
    'Bbmaj7':('Bb1','F2','F4','A3'),
    'Gm9':   ('G1','D2','F4','Bb3'),
    'Am7':   ('A1','E2','G4','C4'),
    'C6':    ('C2','G2','E4','A3'),
    'Fmaj7': ('F2','C3','E4','A3'),
    'A7':    ('A1','E2','G4','C#4'),
}

# Tuples give the start row, duration in sixteenths and sounding pitch.
# Explicit durations leave air for the delayed replies and chord stabs.
HOOK = (
    ((0,3,'A4'),(3,1,'C5'),(4,5,'D5'),(10,2,'A4'),(13,2,'F4')),
    ((0,3,'G4'),(3,1,'A4'),(4,3,'F4'),(9,2,'D4'),(12,3,'C4')),
    ((0,3,'A4'),(3,1,'C5'),(4,4,'D5'),(9,2,'F5'),(12,3,'E5')),
    ((0,5,'C5'),(7,2,'A4'),(10,2,'G4'),(14,2,'E4')),
    ((0,3,'A4'),(3,1,'C5'),(4,5,'D5'),(10,2,'E5'),(13,2,'F5')),
    ((0,4,'D5'),(6,2,'C5'),(9,3,'A4'),(14,2,'F4')),
    ((0,3,'G4'),(4,2,'Bb4'),(7,4,'D5'),(12,2,'C5')),
    ((0,4,'A4'),(6,2,'G4'),(9,2,'E4'),(12,2,'C#4'),(15,1,'E4')),
)
VERSE = (
    ((2,2,'D4'),(6,3,'F4'),(11,2,'A4'),(14,2,'C5')),
    ((0,6,'A4'),(10,2,'G4'),(13,2,'E4')),
    ((2,2,'F4'),(6,3,'D4'),(11,3,'C4')),
    ((0,5,'E4'),(8,2,'G4'),(11,3,'A4')),
    ((2,2,'C5'),(5,3,'A4'),(10,2,'G4'),(14,2,'F4')),
    ((0,5,'E4'),(7,2,'C4'),(11,3,'D4')),
    ((0,4,'Bb3'),(6,2,'D4'),(9,3,'F4'),(13,2,'G4')),
    ((0,6,'E4'),(10,2,'C#4'),(13,2,'A3')),
)
SOLO = (
    ((0,6,'D5'),(7,1,'E5'),(8,2,'F5'),(11,2,'E5'),(14,2,'C5')),
    ((0,3,'D5'),(4,1,'A4'),(5,1,'Bb4'),(6,4,'A4'),(12,2,'F4')),
    ((1,2,'A4'),(4,2,'C5'),(7,2,'E5'),(10,2,'G5'),(12,4,'F5')),
    ((0,5,'E5'),(6,1,'D5'),(7,1,'C5'),(8,6,'G4')),
    ((0,2,'F4'),(3,2,'A4'),(6,2,'C5'),(9,2,'D5'),(12,3,'F5')),
    ((0,6,'A5'),(7,1,'G5'),(8,3,'F5'),(12,2,'D5')),
    ((0,4,'Bb4'),(6,2,'A4'),(9,2,'G4'),(12,2,'F4')),
    ((0,3,'E4'),(4,3,'G4'),(8,2,'A4'),(11,2,'C#5'),(14,2,'E5')),
)
CHORUS = 'Dm9 Bbmaj7 Fmaj7 C6 Dm9 Bbmaj7 Gm9 A7'.split()
BRIDGE = 'Gm9 Am7 Bbmaj7 C6 Fmaj7 Am7 Gm9 A7'.split()
FORM = (('hook',8),('verse',8),('answer',8),('lift',8),('hook',8),
        ('break',8),('verse',8),('lift',8),('solo',8),('answer',8),
        ('final',8),('turn',2))


def compose(pitch):
    song = bytearray()
    for section, bars in FORM:
        for bar in range(bars):
            bridge = section in ('verse','lift','break')
            chord = ('Gm9','A7')[bar] if section == 'turn' else (BRIDGE if bridge else CHORUS)[bar]
            root, fifth, top, low = CHORDS[chord]
            octave = root[:-1] + str(int(root[-1])+1)
            lead, keys, bass, pad, kick, snare = tracks = [['-']*16 for _ in PATCHES]

            def note(track, start, length, name):
                assert 0 <= start < start+length <= 16
                assert track[start:start+length] == ['-']*length
                track[start:start+length] = [name] + ['=']*(length-1)

            quiet = section == 'break' and bar < 4
            if section not in ('break','turn'):
                melody = SOLO if section == 'solo' else VERSE if bridge else HOOK
                for start, length, name in melody[bar]:
                    if section == 'lift' and name[-1] in '34':
                        name = name[:-1]+str(int(name[-1])+1)
                    note(lead, start, length, name)
            elif section == 'turn':
                note(lead,0,7,top)
            else:
                note(lead, 6, 6, low)

            # Offbeat electric piano with a sustained lower harmony.
            for step in ((0,10) if quiet else (2,6,11,14) if bar%2 else (2,7,10)):
                note(keys, step, min(3 if quiet else 2,16-step), top)
            note(pad,0,7 if bridge else 5,low)
            if section in ('answer','final'):
                for start, length, name in HOOK[bar]:
                    if 2 <= start < 13:
                        note(pad, start+3, min(2,length,13-start), name)
            else:
                note(pad,8,6,low)
            note(bass,0,4 if quiet else 3,root)
            if not quiet:
                note(bass,4,1,octave)
                note(bass,6,2,fifth)
                note(bass,9,3,root)
                note(bass,13,1,fifth)
                if bar%2:
                    note(bass,15,1,octave)
            else:
                note(bass,8,5,fifth)
            if not quiet:
                kicks = (0,4,8,12) if section in ('lift','final') else (0,6,9,14) if bar%2 else (0,6,10)
                for step in kicks:
                    note(kick,step,2,'A1')
                for step in ((4,10,12,14) if bar==7 else (4,12)):
                    note(snare,step,2,'D3')
            for row in zip(*tracks):
                for token in row:
                    song.extend(pitch(token))
                song.extend(bytes(4))
    assert len(song) == 90*16*16
    return bytes(song)
