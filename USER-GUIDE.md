# 🎛️ VRAMpage MD - Detailed guide

[Back to project overview](README.md)

A browser workbench for circuit-bending a Sega Mega Drive / Genesis. Experiment
with video memory, Work RAM and FM/PSG sound through a modified emulator.

**[Open VRAMpage MD](https://mcretro.net/projects/vrampage-md/)**,
**[Download v0.5.4](https://github.com/NixMcRetro/VRAMpage-MD/releases/download/v0.5.4/VRAMpage-MD-v0.5.4-browser.zip)**,
[Corresponding Source](https://github.com/NixMcRetro/VRAMpage-MD/releases/download/v0.5.4/VRAMpage-MD-v0.5.4-corresponding-source.zip),
[Checksums](https://github.com/NixMcRetro/VRAMpage-MD/releases/download/v0.5.4/SHA256SUMS.txt)

**v0.5.4** includes Demo Cart v0.4.1 with the corrected Sakura header,
optional scanlines, pointer-operated game focus recovery, and the existing
Discrete/Integrated FM output selection. See the [v0.5.4 release](https://github.com/NixMcRetro/VRAMpage-MD/releases/tag/v0.5.4). Complete corresponding
source and licence notices accompany the package. Earlier public assets remain
unchanged. See the [interactive cart controls](docs/INTERACTIVE-CART.md).
The footer shows the version of the build in use.

The next stable release, v0.5.5, is in preparation. Its default Transaction VRAM mode (where supported), Subtle scanlines, activity monitoring, Recovery checkpoint controls and mobile Return to Emulator link are described in the [v0.5.5 release notes](docs/RELEASE-NOTES-v0.5.5.md). The download above is still the published v0.5.4 package.

## 🎮 Built-In Cartridges

The v0.5.4 release starts **VRAMpage MD Demo Cart v0.4.1** automatically.
It starts FM at boot, supports D-pad scene skipping, and includes **05 PSG Sound**
and **06 FM Music Loop**. Use Left or Right in the FM panel to switch between
**Brass Transit**, **Night Drive** and **SAKURA06.MID**. Select **02 Midnight Cat** for the rotating
cat or **07 Afterburn** for the highway.

The **Choose Cartridge** menu also offers:
- **VRAMpage MD Colour Test** — our original silent colour-pattern cartridge.
- **Load Your Own ROM…** — select a compatible Mega Drive ROM; it stays local.

Your explicit choice takes priority, including while another cartridge is
loading. Built-in choices persist for this browser-tab session; choosing a local
file prevents automatic demo loading after refresh without storing your file.
The demo starts its 180-second show after the menu idles. Use directions to
select a scene and **A/B/C/START** to run it. It retains the approved captain
portrait/logo and Prism Reactor controls:
**A** cycles bend strengths, **B** recovers graphics, **C** maximises distortion,
and **START** opens the menu.

The [approved manifest](site/cartridges.json) owns cartridge versions, sources,
build instructions, checksums and licensing. Every future complete browser ZIP
and static bundle includes its verified cartridges; generated ROM binaries are
not committed. See [cartridge maintenance](docs/BUILT-IN-CARTRIDGES.md).
Cartridge and application versions are independent. Source commits alone do
not update published downloads or the live website.

## 🎮 Try It

In the development workbench, open **First Experiment** beneath the keyboard
shortcuts for a guided VRAM contact experiment and recovery links. It does not
apply any fault automatically. Faults may produce rapid flashing, sudden loud
sounds, freezes, or corruption that persists after disconnection. Keep volume
low; use Colour Test for a silent starting point.

In development builds with the reorganised workbench, open **Display & System**
for raw output, region, FM output model, and scanlines. Subtle scanlines are
selected by default in development builds; Off and Classic remain available.
Raw output and undersampled pictures bypass the presentation effect.
The heading shows when a change
needs **Clean Restart**. On a narrow screen, **Faults** jumps to the chip panels.
In development builds, **Return to Emulator** in the Patchbay takes you back to
the screen and restores keyboard focus without changing the running session.
Use **Recovery** for Disconnect All Faults, CPU Reset, and Clean Restart. The
**Advanced Contacts** and **Advanced Audio** panels hold the additional sound
RAM, encoder, and register-input controls.

Open the live app and try the built-in demo, then choose **Enable Sound**. Cartridge files
stay in your browser and are not uploaded. Use your own legally usable ROM, or
start with the free original test program:

> [!TIP]
> **[Download the Colour-Test ROM](https://mcretro.net/assets/downloads/2026/10/vrampage-md/VRAMpage-MD-Colour-Test.bin)**,
> [ROM and Python Source ZIP](https://mcretro.net/assets/downloads/2026/10/vrampage-md/VRAMpage-MD-Colour-Test.zip),
> [About the Project](https://mcretro.net/vrampage-md-bending-bits/)
>
> The 64 KiB test ROM uses original code and graphics. It is silent, so use another
> cartridge for FM/PSG experiments. Commercial games are not included in this
> repository or the browser package.

## ⚡ What Can You Bend?

In development builds, Work RAM and FM/PSG activity are selected by default.
VRAM activity is also selected. Transaction is preferred for the first 60
completed frames of a clean cartridge boot when VDP Mode 5 is supported;
Frame remains available as a manual choice and the compatibility fallback.
A user model or fault action, pause, or checkpoint ends the startup attempt.
In Frame mode, use **Switch to Transaction & Enable** to monitor VRAM.
You can turn each activity monitor off independently of faults.

| Chip | Experiments |
| --- | --- |
| **VRAM** | Cut modelled video-memory address lines or bridge a pair. |
| **SRAM (Work RAM)** | Alter address/data lines; hold A11–A15 write contacts or apply eight-frame pulses. |
| **FM / PSG** | Alter each chip's input writes independently, or use its **Randomiser** button. |

Save configurations, compare exported experiments, or use **Session Checkpoint**
in **Recovery** (development builds). Try **Force Resume**, **CPU Reset** and
**Clean Restart** there too.

These are experimental digital models, not electrically accurate motherboard
simulations. A fault can stop a game or leave corrupted memory/sound state after
it is removed. **CPU Reset** preserves RAM and sound-chip state, although
restarted game code can overwrite RAM. **Clean Restart** fully reboots.

Click the game screen or Tab to it to direct Return/Enter to Mega Drive Start.
Pointer clicks on Enable Sound, Pause, and Fullscreen return focus to the game;
keyboard activation of those controls retains their normal accessibility behaviour.
If Enter activates a focused website control, release it, focus the screen, and
press it again. The C key also sends Mega Drive A.
After a successful manual CPU Reset or Clean Restart the development build
returns keyboard focus to the game unless you moved to another control.
See the [controls and recovery guide](docs/RUNNING-LOCALLY.md).

The app includes [Work RAM Write Inhibit](docs/WORK-RAM-WRITE-INHIBIT.md),
which retains old upper/lower bytes by suppressing selected writes. It also includes an optional
[Z80 RAM Write Bridge](docs/Z80-RAM-WRITE-BRIDGE.md) for sound-driver memory.
It is off by default and is not included in earlier v0.5.0 downloads.
The app also offers optional [RGB Encoder Input Contacts](docs/RGB-ENCODER-INPUTS.md),
an output-only approximation separate from memory and sound faults.
The app also offers [Region Selection](docs/REGION-PROFILES-PLAN.md):
NTSC-U remains the default; stage another region and apply it with Clean Restart.
These controls remain available in v0.5.4. **FM Output Model** stages a choice
between Discrete (default) and Integrated; Clean Restart or a new cartridge
applies it. CPU Reset and Restore Checkpoint retain the active model.

### Keyboard Target, Faults, and Chip Activity

Press **0** to move the **Keys 1–9** badge between VRAM, Work RAM, FM, and
PSG. **Fault Active** stays with the affected chip when you change keyboard
target. In **Bridge Pair** mode, the first pin gets a dashed border and a
prompt to choose a second pin. Select the first pin again to cancel that
selection. An existing fault stays active while you choose the new pair.

In a development build, turn on **Show Audio Input Activity** below the FM
and PSG diagrams. A hollow **Recent Write** dot marks each input used by a recent
byte write. A filled **Bit Changed** dot marks bits that differed between
consecutive writes. FM includes register selection and value writes. The monitor reads
incoming bytes before faults are applied, so a bridged or forced-low pin can
still show activity. Sustained sound can continue between writes.

The older v0.4.0 show uses PSG percussion alongside FM, so both panels can
light together. Demo Cart v0.4.0 also offers optional PSG in **08 SAKURA06.MID**. A brief
PSG flash can occur when the cartridge sends mute commands at startup or when
entering the PSG demo.

For **SRAM (Work RAM)**, enable **Activity** and select **Address** or **Data**.
The dots follow the selected read/write direction. A filled dot marks a bit
that changed. [Work RAM activity details](docs/WORK-RAM-DATA.md#work-ram-activity-monitor)

**Show VRAM Activity** is disabled in **Frame** mode because it cannot track
individual accesses. With a cartridge running in Mega Drive VDP Mode 5, choose
**Switch to Transaction & Enable**. This also changes how VRAM faults are applied.
You can instead select **VRAM → Model → Transaction** and tick **Show VRAM Activity**.
Turning the monitor off leaves the model on **Transaction**. Select **Frame**
to return to frame projection.

The dots show recent modelled CPU and DMA address activity. A filled dot marks
an address-bit change. [VRAM activity details](docs/TRANSACTION-VRAM-SEMANTICS.md#vram-activity-monitor)

The monitors start off and clear when paused. They require a development build
with the runtime core. [Audio activity build](https://github.com/NixMcRetro/VRAMpage-MD/pull/124)

## 💻 Run Locally

Download and extract the complete **v0.5.4 browser ZIP** above. From its
**VRAMpage-MD** folder, run:

| System | Command |
| --- | --- |
| Windows | `py -3 scripts/serve.py` |
| macOS / Linux | `python3 scripts/serve.py` |

Keep the terminal open while using the app; press **Ctrl+C** to stop the server.
On macOS, **START.command** is an optional shortcut. Hosted use needs only a
browser; local use also needs Python 3. No emulator compilation is needed for
the complete package. GitHub's **Code → Download ZIP** is source-only.
[Launch help and troubleshooting](docs/RUNNING-LOCALLY.md).

## 🧩 Source and Credits

- **VRAMpage MD:** Nix McRetro, with Codex assistance for the workbench, fault
  models, recovery and testing.
- **Genesis Plus GX:** [Eke-Eke](https://github.com/ekeeke/Genesis-Plus-GX),
  building on the original Genesis Plus by Charles Mac Donald.
- **WebAssembly port:** [h1romas4/wasm-genplus](https://github.com/h1romas4/wasm-genplus),
  pinned at `6090aff9e9b2f578cd28882bd4571d2e35b1d674`.
- **Core components:** Nuked OPN2 by Alexey Khokholov (Nuke.YKT), Musashi by
  Karl Stenerud, and the Z80 emulator by Juergen Buchmueller. Further component
  credits and full terms are in [Third-Party Notices](THIRD-PARTY-NOTICES.md).

The emulator's upstream terms include **non-commercial distribution** and
**complete corresponding-source requirements**. Runnable packages include the
modified emulator source and notices. Those terms do not grant rights to games.

## 📚 Further Reading

[Build from Source](docs/DEPLOYMENT.md), [Documentation](docs/README.md),
[Testing](docs/TESTING.md), [Roadmap](ROADMAP.md), [Changelog](CHANGELOG.md)

For historical downloads, including the preserved
[v0.4.1 package](https://github.com/NixMcRetro/VRAMpage-MD/releases/download/v0.4.1/VRAMpage-MD-v0.4.1-macos.zip),
see [Release History](docs/RELEASE-HISTORY.md). Development here does not
automatically deploy to McRetro.net; website releases are managed separately.
