# VRAMpage MD Demo Cart v0.4.0

The 32 Mbit cart starts automatically in VRAMpage MD. Start with
low volume for sustained tones. The automatic show includes rotating patterns.

## Three-button controls

| Mega Drive | Browser keyboard |
| --- | --- |
| D-pad | Arrow keys |
| A | C |
| B | X |
| C | Z or Space |
| Start | Enter |

FM starts on the title screen. Leave it idle for about ten seconds to watch
the three-minute show, or select a demo and press a button to launch it.
While watching, press Left or Up to skip back and Right or Down to skip ahead.
Release the launch button and tap A, B or C again to take control. Look for
**MANUAL** at the top centre. The scene keeps running until you press Start to
return to the menu. Sound labs have their own controls from the moment they open.

## Visuals

| Scene | D-pad | A | B | C |
| --- | --- | --- | --- | --- |
| 01 Spiral Tunnel | Left/Right change signed speed. Up or Down switches zoom | Freeze or resume | Colour, monochrome or green | Restore classic settings |
| 02 Midnight Cat | Hold Left/Right to spin, release to coast. Down shrinks, Up restores size | Face forward and blink | Change eye colour | Spin clockwise |
| 03 Sprite Storm | Move the formation centre | Hold to pull inward | Hold to push outward | Burst and regroup |
| 04 Prism Reactor | Left/Right change rotation or step while frozen. Up or Down switches between nested cubes and an octahedron on a different axis | Freeze or resume | Cycle palettes | Toggle trails |
| 07 Afterburn | Steer Left/Right. Up or Down switches day and night | Brake while held, tap to reduce cruising speed | Tap to accelerate | Hold for turbo |

For reverse rotation in 01, tap Left twice from the default speed. For a
still frame in 04, press A and tap Left or Right. Afterburn has a fixed
horizon, long straights and gentle corners. Steering moves the car within
the road scene. There are no collisions, races or scoring.

## 05 PSG Sound Lab

Up and Down select square wave, white noise, periodic noise, ascending or
descending sweep, alternating tones, pulse, chord, arpeggio or channel
isolation. Left and Right select a pitch step from 00 to 15. The number
is a setting, not a value in Hz. B selects Tone 1, 2, 3 or noise.
Noise patterns use the noise channel clocked from Tone 3. Chords use all
three tone channels. C steps attenuation from 00 (loudest) to 15 (silent)
and wraps. Start resumes the selected FM track.

**Try a circuit bend.** Select ascending sweep and press A for Repeat.
Watch the PSG data indicators while changing a bit. Press A again for Hold.
Hold stops the sequence on its current step and stops continuous PSG writes.
The chip keeps playing its last command, which can be silence on a pulsed
pattern. Repeat refreshes the tone and level commands each frame. Noise
control is written less frequently so its sequence can run. The trace
illustrates the intended commands. It cannot measure a faulted output.

## 06 FM Music Loop

Up and Down select a voice, tempo or two-bar loop. On a voice, press A
to solo it, B to mute it and C to lock the current pitch. A resting voice
starts at A4. The cartridge retriggers the locked note once per beat so
decaying patches stay audible. Left and Right change pitch in semitones
while locked. Unlock to switch among Brass Transit, Night Drive and SAKURA06.MID.
The note and nominal Hz displays describe programmed pitches.

On Tempo, Left and Right adjust the speed from 60 to 180 BPM in steps of
15. On 2 Bar Loop, either direction toggles repetition of the current
32-step phrase. Switching tracks or exiting clears the lab settings.

## Service screens

At the title press **A+B+C+Start together** (keyboard C+X+Z+Enter).
Some keyboards cannot register all four keys at once. Use a controller
if needed. Cycle screens with the D-pad. Start exits.

1. VRAM checkerboard
2. RGB bars
3. Tile address pattern
4. Sprite priority overlap
5. Work RAM countdown with a green pass or red failure marker
6. Controller inputs. Hold B and tap C for the next page.
7. PSG isolation. Press A to open the PSG lab and select channel isolation.
8. FM isolation. Press A to open Pulse Deck and solo a channel.

The RAM check writes and reads 256 words at FF1000–FF11FF. It only covers
this scratch area. The patterns are visual aids, not a comprehensive
hardware diagnosis.

## 08 SAKURA06.MID

Nix McRetro sequenced the original MIDI in the 1990s. In the garden,
Left and Right set wind direction and Up and Down change petal density.
A cycles day, dusk, night, the piano roll and automatic lighting.
B switches warm and bright FM. C adds or removes PSG accompaniment.
Start returns to the title. The song is also available in 06.
