# Virtual MIDI Controller for TouchDesigner

Play and sequence TouchDesigner like a MIDI keyboard using only your **computer
keyboard and mouse**. No MIDI hardware needed.

- An on-screen **piano** you can click, or play with your computer keyboard - and hear
- **Velocity, mod wheel and pitch bend** sliders
- A **step sequencer**: click squares on a grid to build a looping pattern
- Sustain, octave shift, and a "stop all notes" button
- Outputs everything as ordinary TouchDesigner channels, so any visual, sound or
  parameter can react to it
- Optionally sends real MIDI to other apps (Ableton, VCV Rack, synths...)

You run one script inside TouchDesigner, and it builds a ready-to-use component
(a `.tox` file). Think of a `.tox` like a prefab: a single box you can drop into any
project, with all the wiring hidden inside.

**All you need is TouchDesigner** (the free Non-Commercial version works):
<https://derivative.ca/download>. Nothing else to install.

## Contents

1. [Get the script](#1-get-the-script)
2. [Build the controller](#2-build-the-controller)
3. [A tour of the controller](#3-a-tour-of-the-controller)
4. [The step sequencer](#4-the-step-sequencer)
5. [Using it in your project (end to end)](#5-using-it-in-your-project-end-to-end)
6. [Sending real MIDI to other apps](#6-sending-real-midi-to-other-apps)
7. [Advanced: playing notes from a script](#7-advanced-playing-notes-from-a-script)
8. [Settings reference](#8-settings-reference)
9. [Troubleshooting](#9-troubleshooting)

---

## 1. Get the script

1. Open this repository's page on GitHub in your web browser.
2. Click the file **`build_midi_emulator.py`**.
3. Click the **Download raw file** button (the small down-arrow icon near the top
   right of the file view).
   - Or: click the green **Code** button on the main repo page, then **Download ZIP**,
     and unzip it.
4. Put the file somewhere easy to find, like your Desktop or your project folder.

## 2. Build the controller

You only do this once. Afterwards you just reuse the `.tox` file it creates.

1. Open TouchDesigner and open your project (or start a new one).
2. **Save the project** once (**File → Save**). The `.tox` file is saved next to it.
3. Drag `build_midi_emulator.py` from your Desktop/Finder/Explorer straight onto the
   network area. TouchDesigner turns it into a **Text** node holding the script.
   I had to do this to get it to work.
   - If dragging doesn't work: press **Tab**, choose the **DAT** tab, pick **Text**.
     Open the script in Notepad/TextEdit, copy everything, then right-click the new
     Text node → **Edit Contents**, paste, and close the editor.
4. Right-click the Text node → **Run Script**.

A new blue node called **`virtual_midi`** appears, showing a small piano and a grid.
A file named **`virtual_midi.tox`** is saved next to your project in your file directory.

To check for messages, open the **Textport** (menu **Dialogs → Textport and DATs**).
It should say `Built ... and saved ...`. Lines starting with `(note)` are harmless.

Running the script again rebuilds the controller from scratch (it replaces the old one,
including any pattern you made - see [Keeping your work](#keeping-your-work)).

### Using it in other projects

Drag **`virtual_midi.tox`** from your file browser onto any TouchDesigner network.
No need to run the script again.

---

## 3. A tour of the controller

```
 [ ON ] [<] Octave 4 [>] [Sustain (Q)] [MIDI Out: off] [Sound: ON] [STOP ALL (Esc)]
 [ Velocity [#####-----] 100 ] [ Mod [----] 0% ] [ Bend [---##---] +0.00 ]
       [W ]  [E ]        [T ]  [Y ]  [U ]        [O ]  [P ]
   [ A ][ S ][ D ][ F ][ G ][ H ][ J ][ K ][ L ][ ; ]
   ...a reminder of every keyboard shortcut...
 [ PLAY ] [ Tempo [###--] 120 BPM ] [ Sync [#---] 160 ms ] [ Clear ] [ Reset ]
 [Notes -oct][Notes +oct]  [-] Length 32 [+]  [<] Bar 1 / 2 [>]  [Follow: ON]
  B4  [ ][ ][ ][ ] [ ][ ][ ][ ] [ ][ ][ ][ ] [ ][ ][ ][ ]
  ...                      (12 rows = one octave)
  C4  [#][ ][ ][ ] [ ][ ][ ][ ] [ ][ ][ ][ ] [ ][ ][ ][ ]
  Mod  [0][.][.][.] [.][.][.][.] [.][.][.][.] [.][.][.][.]
  Bend [.][.][.][.] [.][.][.][.] [.][.][.][.] [.][.][.][.]
```

### Opening it

- **Best:** right-click the `virtual_midi` node → **View...**. It opens as its own
  window you can resize and keep beside your work.
- **Or:** click it right on the node. First turn on the node's small **viewer active**
  button (bottom-right corner of the node).

### Clicking

- **Piano keys** - click to play. Each key shows its computer key and the note it
  plays (e.g. `A / C4`). Keys turn **blue** while they sound, however they were played.
- **ON / OFF** - turns keyboard listening on or off. Turn it **off while you are
  building your project**, so typing node names doesn't play notes.
- **< / >** - octave down / up.
- **Sustain** - notes keep ringing until you turn it off.
- **MIDI Out** - also send real MIDI (see section 6).
- **Sound** - a simple preview tone so you can hear what you play and sequence
  through your computer's speakers. Turn it off when your project makes its own sound.
- **STOP ALL NOTES** - emergency stop for stuck notes.
- **Sliders** - click and drag across them. Pitch bend springs back to the centre
  when you let go, like a real wheel. The mod wheel stays where you leave it.
  With **Sound** on you hear both: Bend slides the pitch, Mod adds vibrato (a pitch
  wobble that gets deeper as you raise it).

### Keyboard shortcuts

The controller hears your keyboard **anywhere** in TouchDesigner (except while typing
in a text editor), as long as it is **ON**.

```
 Black keys:   W  E     T  Y  U     O  P
 White keys:  A  S  D  F  G  H  J  K  L  ;
 Notes:       C  D  E  F  G  A  B  C  D  E
```

| Key | What it does |
|---|---|
| **A S D F G H J K L ;** | White piano keys (C D E F G A B C D E) |
| **W E T Y U O P** | Black piano keys (sharps / flats) |
| **Z / X** | Octave down / up (starts at octave 4, so **A** = middle C) |
| **1 – 9** | Velocity: 1 = softest, 9 = loudest |
| **Shift** + note | Play that note at full velocity (accent) |
| **Alt / Option** + note | Play that note softly |
| **Q** | Sustain on / off |
| **C** + move mouse left/right | Pitch bend (springs back when you let go of C) |
| **V** + move mouse up/down | Mod wheel (stays where you leave it) |
| **Ctrl** while holding C or V | Fine control (10× slower) |
| **Esc** | Stop all notes |

Holding a key down does not re-trigger the note.

---

## 4. The step sequencer

The grid at the bottom plays a looping pattern by itself, so you can build a beat or
melody and keep both hands free for the rest of your project.

- Each **row** is a note (the label on the left shows which). There are 12 rows, one
  for every note in an octave, like a piano roll: darker rows are the black keys and
  each **C** label is highlighted. The sequencer has its own notes - changing the
  keyboard's **Octave** doesn't move your pattern.
- **Notes -oct / Notes +oct** scroll the grid down or up an octave, so a pattern can
  use any notes from the lowest to the highest. A button **lights up green** when there
  are notes hidden in that direction.
- Each **column** is one step (a 16th note). The screen shows one bar of 16 steps at a
  time; the slightly lighter groups of four columns mark the beats.
- **Length - / +** makes the loop shorter or longer, 4 steps at a time (type any
  length from 1 to 1024 on the **Sequencer** settings page). Steps past the end are
  dimmed. Shortening hides notes rather than deleting them, so lengthening again
  brings them back.
- **Bar < / >** shows the previous or next bar. With **Follow: ON**, the grid turns the
  page by itself as the music plays; paging by hand switches Follow off.
- **Click a square** to turn it on (orange). Click again to turn it off.
- **Click and drag** to paint several squares at once. Starting on an empty square
  turns on everything you drag over; starting on an orange square turns them off.
- **PLAY / STOP** starts and stops the loop. A white line sweeps across the grid to
  show where playback is, and the squares being played flash yellow.
- Drag the **Tempo** slider to set the speed (40 – 240 BPM).
- Drag the **Sync** slider if the sound seems behind the white line (see
  [Troubleshooting](#9-troubleshooting)).
- **Clear** empties the grid. **Reset** brings back the starter pattern and the
  sequencer's default settings (tempo, length, bar, follow, notes shown), but keeps
  your **Sync** setting. Both ask "are you sure?" first, because they can't be undone.

A two-bar starter pattern is already filled in, with a bass line one octave down
(press **Notes -oct** to see it). Press **PLAY** to hear it.

Sequenced notes behave exactly like played ones: they light up the piano, appear on
the output, and go out over MIDI if that is on. You can play along on the keyboard
while the pattern runs. Velocity comes from the **Velocity** slider.

### Automation lanes (Mod and Bend)

The two rows under the note grid record **Mod** and **Bend** movements into the
pattern, so the loop can swell, wobble or slide by itself.

- **Click** a lane square to set a value there. Higher in the square = more (for
  Bend, the middle is no bend). **Drag** across squares to draw a curve.
- **Type an exact value:** click a square, press **Enter**, type a number, press
  **Enter** to save. Mod takes **0 to 100**, Bend takes **-100 to +100** (press **-**
  for minus). **Esc** cancels, **← / →** save and move to the next step, and saving
  an empty value removes the point. While you type, keys don't play notes.
- **Ctrl + click / drag** erases points (it also erases notes on the note grid).
- Between points the value moves in a **straight line**, and wraps around from the
  end of the loop to the start. A lane with no points does nothing.
- **Your hand wins:** moving the Mod or Bend slider (or holding V / C) overrides the
  lane while you hold it; let go and the lane takes over again.
- Click a lane's name (**Mod** / **Bend**) to clear just that lane. **Clear** and
  **Reset** include the lanes; the starter pattern has a slow Mod swell.

Lane values go to the same places as the sliders: the `ch1c1` / `ch1bend` channels,
MIDI Out, and the preview sound.

### Keeping your work

Your pattern and settings are saved **inside your project** whenever you save the
project (**File → Save**). To keep a pattern for other projects, right-click
`virtual_midi` → **Save Component .tox...** and save it under a new name.
Re-running the build script resets everything, so only do that to start fresh.

---

## 5. Using it in your project (end to end)

### What comes out of it

The `virtual_midi` node has **two outputs** on its right side. Wire them like any
other node.

**Output 1 - the controller's state** (one channel per item):

| Channel | Meaning |
|---|---|
| `ch1n60` | Note 60 (middle C). `0` = off, otherwise its velocity from 0 to 1 |
| `ch1n61`, `ch1n62`... | Every other note, same idea (`ch1n0` to `ch1n127`) |
| `ch1c1` | Mod wheel, 0 to 1 |
| `ch1c64` | Sustain, 0 or 1 |
| `ch1bend` | Pitch bend, -1 to 1 (0 = centre) |
| `octave`, `velocity` | Current settings, handy for on-screen labels |

These are named exactly like a **MIDI In** CHOP's channels. (`ch1` is the MIDI
channel; change it with **MIDI Channel** in the settings.)

**Output 2 - one entry per playing note**, each with a smooth attack/release envelope.
Use it when you want "one thing per note", e.g. a shape that fades in and out.

### Worked example: a circle that pulses with the music

This takes about five minutes and shows the whole workflow.

1. **Add the controller.** Build it (section 2) or drag in `virtual_midi.tox`.
   Press **PLAY** on its sequencer so notes are coming out.
2. **Pick out the notes.** Press **Tab**, choose **CHOP → Select**. Wire the left
   output of `virtual_midi` into it. In its parameters set **Channel Names** to
   `ch1n*` (the `*` means "all notes").
3. **Combine them.** Add a **Math** CHOP after the Select. On its **OP** page set
   **Combine Channels** to **Maximum**. Now there is one channel that rises whenever
   *any* note plays.
4. **Smooth it.** Add a **Lag** CHOP after the Math and set **Lag** to about `0.1`
   and `0.3`. The value now glides instead of jumping.
5. **Make something to move.** Add a **TOP → Circle**. Click its **Radius**
   parameter and type:

   ```
   0.1 + op('lag1')[0] * 0.3
   ```

   (Use the name of your Lag node if it isn't `lag1`.) The circle now pulses with
   every note.
6. **Add colour from the mod wheel.** In the Circle's **Fill Color** red field, type:

   ```
   op('virtual_midi/out1')['ch1c1']
   ```

   Drag the **Mod** slider and the colour follows.
7. **Show it.** Wire the Circle into a **Null** TOP, and view it or send it to your
   output/projector as usual.

That's the whole pattern: **controller → Select the channels you want → shape them
(Math, Lag, Filter) → reference them in any parameter.**

### Other common recipes

- **No typing:** select a CHOP, click its viewer, then **drag a channel name onto a
  parameter** and choose **CHOP Reference**. TouchDesigner writes the expression.
- **One note = one action:** Select a single note (e.g. `ch1n60`), then add a
  **CHOP Execute DAT** pointing at it. Its `onOffToOn` callback runs your code every
  time that note starts - switch scenes, fire a pulse, swap a video.
- **Different notes do different things:** use several Select CHOPs, one per note or
  range (e.g. `ch1n[60-64]`, or list names like `ch1n60 ch1n62`).
- **Scale a 0–1 value to a range:** use a **Math** CHOP's **Range** page, e.g. map
  0–1 to 0–360 for rotation.
- **Pitch bend as a wobble:** reference `ch1bend` (-1 to 1) in a Transform's rotate
  or offset.
- **Already have a project built for a real MIDI keyboard?** Wire `virtual_midi`'s
  output in where your **MIDI In** CHOP's output went - the channel names match.
  (Only the pitch-bend channel name may differ; fix it with a **Rename** CHOP.) Or
  use real MIDI instead (section 6), which needs no rewiring at all.

### Working tips

- Turn the controller **OFF** while you are building (typing node names would
  otherwise play notes), and **ON** when you want to perform.
- The sequencer keeps playing while the controller is OFF - OFF only stops keyboard
  listening.
- Keep the controller's **View...** window open beside your output window while you
  perform.

---

## 6. Sending real MIDI to other apps

Only needed if you want the controller to show up as a MIDI device in other programs
(Ableton, VCV Rack, a synth), or in a project that reads from a **MIDI In** node you
don't want to rewire.

**Step 1 - create a virtual MIDI cable** (do this *before* opening TouchDesigner, which
only looks for MIDI devices when it starts):

- **Mac** (built in): open **Audio MIDI Setup** (Applications → Utilities) → menu
  **Window → Show MIDI Studio** → double-click **IAC Driver** → tick **Device is
  online** → make sure a bus is listed (click **+** if not) → **Apply**.
- **Windows**: install the free **loopMIDI**
  (<https://www.tobias-erichsen.de/software/loopmidi.html>), type a name like
  `Virtual MIDI`, click **+**, and leave it running.

**Step 2 - point the controller at it:** select `virtual_midi`, press **I** to go
inside, click **`midiout1`**, and choose your IAC / loopMIDI port as its device. Press
**U** to come back out.

**Step 3 - switch it on:** click **MIDI Out** on the controller so it says **ON**.

**Step 4 - listen:** in the other app (or a TouchDesigner **MIDI In** CHOP), choose the
same port as the MIDI input.

Real MIDI has only 128 steps per control, so wiring the outputs directly (section 5)
is smoother when you only need TouchDesigner.

---

## 7. Advanced: playing notes from a script

Anything you can click, a script can do too. This is useful for timed shows or
generated music. Create a **Text DAT**, paste, and right-click → **Run Script**:

```python
# (note number, start time in milliseconds)   60 = middle C
melody = [(60, 0), (64, 250), (67, 500), (72, 750), (67, 1000), (64, 1250)]

for note, start in melody:
    run("op('virtual_midi/kb_callbacks').module.play(%d, length_ms=200)" % note,
        delayMilliSeconds=start)
```

With `m = op('virtual_midi/kb_callbacks').module` and
`s = op('virtual_midi/seq_exec').module`:

| Command | What it does |
|---|---|
| `m.play(60)` | Play note 60 for 250 ms at the current velocity |
| `m.play(60, vel=110, length_ms=500)` | Choose velocity and length |
| `m.note_on('lead', 60)` / `m.note_off('lead')` | Hold a note until released (`'lead'` is any label) |
| `m.panic()` | Stop all notes |
| `s.set_pattern(['x...x...', '', '..x.'], low=60)` | Replace the pattern: row 1 is note `low`, each next row one note higher; `x` = play. Rows can be any length |
| `s.set_note(4, 64, True)` | Turn one note on (step, note number; `False` = off) |
| `s.clear()` | Empty the grid (no confirmation when used from a script) |
| `s.reset()` | Starter pattern + default sequencer settings (Sync kept) |
| `s.set_auto('mod', 4, 0.7)` | Lane point: Mod 0 to 1 / Bend -1 to 1 at step 4 (`None` removes it) |
| `s.clear_lane('bend')` | Empty one lane |
| `op('virtual_midi').par.Seqplay = 1` | Start the sequencer (`0` stops it) |
| `op('virtual_midi').par.Tempo = 90` | Set the tempo |
| `op('virtual_midi').par.Seqlength = 64` | Set the loop length in steps |

---

## 8. Settings reference

Click `virtual_midi` and look at the parameter panel on the right. Most of these are
also on the controller itself.

| Page | Setting | What it does |
|---|---|---|
| Controller | **Active** | Keyboard listening on/off |
| | **Octave**, **Velocity**, **Sustain** | Same as the on-screen controls |
| | **MIDI Channel** | MIDI channel 1–16 (changes the `ch1` in channel names) |
| | **Mouse Sensitivity** | How far the mouse moves for a full bend / mod (C / V keys) |
| | **Preview sound** | Same as the Sound button |
| | **Sound sync offset (ms)** | Same as the **Sync** slider: draws the sequencer's line and flashes this much later, to line up with the sound |
| | **Panic** | Stop all notes |
| Output | **Send to MIDI Out port** | Same as the MIDI Out button |
| | **Lowest / Highest note channel** | Only output these notes (e.g. 48 to 84) for a tidier output |
| | **Refresh channels** | Rebuild the output channels |
| Sequencer | **Play sequencer** | Same as PLAY / STOP |
| | **Tempo (BPM)** | Sequencer speed |
| | **Length (steps)** | Loop length, 1 – 1024 |
| | **Bar shown** | Which bar of 16 steps is on screen |
| | **Follow playback** | Turn the page automatically while playing |
| | **Lowest note shown** | The bottom row of the grid (60 = middle C) |
| | **Clear pattern** | Empty the grid |

---

## 9. Troubleshooting

- **Keys don't play** - check the controller says **ON**, and that you're not typing
  in a text editor window.
- **Typing node names plays notes** - click **ON** to turn it **OFF** while editing.
- **No sound** - check **Sound** is ON and your computer's volume is up. The preview
  plays through your default audio output.
- **The sound is a little behind the sequencer's line** - computers queue audio
  before it reaches the speakers, so the preview sound always arrives slightly late.
  To line them up, press **PLAY** and drag the **Sync** slider (next to Tempo) until
  each beep lands exactly as the line crosses its square.

  This only moves the on-screen line and flashes. The notes sent to your project
  and over MIDI stay on time. Running your project at 60 FPS instead of 30 also
  tightens timing.
- **Notes get stuck** - press **Esc** or **STOP ALL NOTES**. Check **Sustain** is off.
- **Can't click the controller on the node** - use right-click → **View...**, or turn
  on the node's **viewer active** button (bottom-right corner).
- **My MIDI port isn't listed** - create it first, then restart TouchDesigner.
- **Other apps don't receive MIDI** - check **MIDI Out** is ON and that `midiout1` has
  the right device. TouchDesigner must stay open.
- **Error when running the script** - open the Textport (**Dialogs → Textport**) and
  copy the red error message when asking for help. `(note)` lines are harmless.
- **Some TouchDesigner shortcuts fire while playing** - a few keys also do things in
  TouchDesigner's own interface. Move the mouse over the controller's View window
  while playing, or turn the controller OFF when editing.

## Customising

Everything lives in `build_midi_emulator.py`; edit it and run it again.

- **Key layout:** the `WHITE` and `BLACK` lists near the top.
- **Longest sequencer pattern:** `SEQ_MAX_STEPS` near the top (default 1024 steps).

## License

See [LICENSE](LICENSE).
