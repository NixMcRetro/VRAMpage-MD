"""FM/PSG reduction of the supplied sakura06.mid."""
from collections import defaultdict
from pathlib import Path
import json
import night_drive

# Two FM pairs per patch. A breath transient settles into a softer reed,
# the short upper pair on the pluck supplies the pick, and the strings
# sustain through the two-bar chords. Keep the drum kit common to both sets.
PATCHES = (
    ('reed',0x14,((1,28,28,13,3,0x39),(1,13,28,7,1,0x29),
                  (2,35,30,16,4,0x6a),(0x21,22,27,8,2,0x39))),
    ('pluck',0x14,((2,24,31,18,9,0x7b),(1,17,31,13,6,0x69),
                   (5,32,31,22,12,0x9c),(0x21,26,31,16,8,0x79))),
    ('bass',0x1c,((1,32,31,15,5,0x59),(1,13,31,10,5,0x4a),
                  (3,36,31,21,9,0x9a),(2,23,31,14,7,0x7b))),
    ('strings',0x0c,((1,34,25,9,2,0x39),(1,20,23,7,1,0x28),
                     (2,42,26,12,3,0x49),(0x71,24,22,6,1,0x28))),
    *night_drive.PATCHES[4:])

BRIGHT = (
    ('reed',0x1c,((1,23,29,12,3,0x39),(1,14,30,8,2,0x29),
                  (3,30,30,15,5,0x6a),(0x31,21,27,10,3,0x3a))),
    ('pluck',0x24,((2,19,31,17,9,0x7b),(1,18,31,12,6,0x59),
                   (5,24,31,20,10,0x8c),(2,26,31,15,6,0x69))),
    ('bass',0x24,((1,26,31,15,6,0x69),(1,13,31,10,5,0x4b),
                  (2,32,31,18,9,0x99),(2,22,31,15,6,0x7b))),
    ('strings',0x14,((2,30,27,10,2,0x39),(1,21,25,7,1,0x28),
                     (1,34,26,12,3,0x49),(0x31,24,24,7,1,0x28))),
    *night_drive.PATCHES[4:])

ROWS = 1632
VELOCITY = PERCUSSION = b''


def read_score():
    # Quantized MIDI rows by channel, each with note, end row and velocity.
    data = json.loads(Path(__file__).with_name("sakura-notes.json").read_text())
    assert len(data) == ROWS
    return [defaultdict(list, {int(k): list(map(tuple, v)) for k,v in row.items()}) for row in data]


def score(pitch):
    global VELOCITY, PERCUSSION
    rows = read_score()
    out, velocity, percussion = bytearray(), bytearray(), bytearray()
    voices = [None]*9
    counts = [0]*9
    noise = 15
    for i,parts in enumerate(rows):
        for k,voice in enumerate(voices):
            if voice and voice[1] <= i:
                voices[k] = None
        attacks = [None]*9

        def take(k, channels, low=False):
            # A unison in several GS sections needs only one attack. Keep
            # independent pitches from the same chord on spare PSG channels.
            used = {voice[0] for voice in attacks if voice}
            for c in channels:
                notes = [v for v in parts[c] if v[0] not in used]
                if notes:
                    attacks[k] = (min if low else max)(notes)
                    return

        # Source part numbers here are zero-based. Part 7 moves from an
        # octave double to the melody at tick 1920. Part 8 takes the fill.
        if 272 <= i < 800:
            take(0,(7,11,8))
        else:
            take(0,(2,1,7) if i>=800 else (2,1))
        take(1,(12,6,11,8,1,4),low=True)
        take(2,(10,),low=True)
        # Keep the pad in the inner register, underneath the reed. Leave
        # doubles and the upper octave for the lighter PSG articulations.
        used = {v[0] for v in attacks[:3] if v}
        harmony = [v for c in (3,5) for v in parts[c] if v[0] not in used]
        if harmony:
            attacks[3] = min(harmony,key=lambda v:(abs(v[0]-63),-v[1]))
        elif not voices[3]:
            take(3,(8,4),low=True)

        # The closing koto writes two octaves on every 32nd. Articulate
        # the lower one and tie the upper voice until the pitch changes.
        if i>=1360 and parts[12] and not attacks[0]:
            hi = max(parts[12])
            if not voices[0]:
                end = i+1
                while end<ROWS and rows[end][12] and max(rows[end][12])[0]==hi[0]:
                    end += 1
                attacks[0] = (hi[0],end,round(hi[2]*0.8))

        drums = {n:v for n,end,v in parts[9]}
        if 35 in drums: attacks[4] = (36,i+2,drums[35])
        for source,n in ((38,57),(48,48),(45,45),(41,41),(76,76),(74,74),(58,58)):
            if source in drums:
                attacks[5] = (n,i+2,drums[source])
                break
        noise = min(15,noise+4)
        for n in (49,54,70,82):
            if n in drums:
                noise = min(noise, max(9,14-drums[n]//22))

        # Prefer held harmony over stealing voices for every melodic double.
        sounding = {v[0] for v in voices[:4]+attacks[:4] if v}
        for k in range(6,9):
            if voices[k] and voices[k][0] in sounding:
                voices[k] = None
            if voices[k]:
                sounding.add(voices[k][0])
                continue
            for c in (5,3,8,4,7,1,6,11):
                candidates = [v for v in parts[c] if 48<=v[0]<=84 and v[0] not in sounding]
                if candidates:
                    # PSG has no envelope. Let the FM pad carry the long
                    # sustain while the inner voices release in stages.
                    n,end,v = min(candidates)
                    attacks[k] = (n,min(end,i+(20,12,8)[k-6]),v)
                    sounding.add(n)
                    break

        for k,attack in enumerate(attacks):
            if attack:
                voices[k] = attack
                counts[k] += 1
            if k<6:
                out.extend(pitch(attack[0]) if attack else (255,0) if voices[k] else (0,0))
                velocity.append(voices[k][2] if voices[k] else 0)
            else:
                percussion.append(attack[0] if attack else 255 if voices[k] else 0)
        out.extend(bytes(4))
        velocity.extend(bytes(2))
        percussion.append(noise)
    assert len(out)==ROWS*16 and len(velocity)==ROWS*8 and len(percussion)==ROWS*4
    VELOCITY, PERCUSSION = bytes(velocity), bytes(percussion)
    print('FM / PSG attacks',counts[:6],counts[6:])
    return bytes(out)
