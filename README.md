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
  an empty value removes the point. While you type, keys don't play notes. (Typing
  needs the controller switched **ON**.)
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

### TouchDesigner in two minutes

If you're new to TouchDesigner, these are the only ideas the rest of this section uses.

- **Nodes.** A TouchDesigner project is a network of boxes called *nodes* (or
  *operators*), wired together. Each node does one job. They come in families, shown by
  colour and by the last letters of their type name:

  | Family | Works with | Examples here |
  |---|---|---|
  | **CHOP** | Numbers that change over time ("channels") | Select, Math, Lag |
  | **TOP** | Images | Circle |
  | **DAT** | Text and code | Text, CHOP Execute |
  | **COMP** | Containers holding other nodes | `virtual_midi` itself |

- **Adding a node.** Move the mouse over an empty part of the network and press
  **Tab**. A menu opens with a row of family tabs along the top (**COMP, TOP, CHOP,
  SOP, MAT, DAT...**). Click a family, then click the node you want (or type its name
  to find it), then click in the network to place it. New nodes are named with a
  number, e.g. `select1`, `math1` - the name is written on the node.
- **Wiring.** Data flows **left to right**. A node's **inputs are small tabs on its
  left edge**, its **outputs are tabs on its right edge**. To connect two nodes,
  drag from the right-edge tab of the first to the left-edge tab of the second. A
  line appears between them.
  - Container nodes such as `virtual_midi` also have tabs on their **top and bottom**
    edges. Those link containers to each other - **ignore them** in this guide.
- **Parameters.** Click a node to see its settings in the **parameter panel** (on the
  right of the window). Settings are grouped into pages; the page names run along
  the top of the panel.
- **Expressions.** Instead of a number, you can type a short formula into a setting,
  such as `op('lag1')[0]` ("the value of `lag1`'s first channel"). Press **Enter** and
  the box changes colour to show it is now an expression. It updates live.
- **Seeing a node's result.** Each node shows a small preview on its face. To see it
  big, right-click the node → **View...**.

### What comes out of the controller

Everything the controller does is available as channels inside the `virtual_midi`
node, in a CHOP called **`out1`**. You reach it from anywhere in the same network as
`virtual_midi/out1`.

| Channel | Meaning |
|---|---|
| `ch1n60` | Note 60 (middle C). `0` = off, otherwise its velocity from 0 to 1 |
| `ch1n61`, `ch1n62`... | Every other note, same idea (`ch1n0` to `ch1n127`) |
| `ch1c1` | Mod wheel, 0 to 1 (slider, V key, or Mod lane) |
| `ch1c64` | Sustain, 0 or 1 |
| `ch1bend` | Pitch bend, -1 to 1, 0 = centre (slider, C key, or Bend lane) |
| `pitch` | Note number of the highest note playing (60 = middle C); keeps its last value in silence |
| `octave`, `velocity` | Current settings, handy for on-screen labels |

These are named exactly like a **MIDI In** CHOP's channels (`ch1` is the MIDI
channel; change it with **MIDI Channel** in the settings).

There is also a second CHOP, **`out_events`**, with one entry per playing note and a
smooth attack/release envelope - for "one thing per note" effects. The beginner
examples below don't need it.

### Worked example: a circle that pulses with the music

You'll build this, starting from a brand-new project. It takes about ten minutes.

- The circle **grows on every note** and shrinks back between notes.
- Its colour **shifts from blue to red** as the Mod wheel rises (the starter pattern's
  Mod lane does this by itself).

```
virtual_midi/out1 ··> select1 ──> math1 ──> lag1 ··> circle1 (size)
virtual_midi/out1 ···························> circle1 (colour)

──>  a wire you draw          ··>  a setting that reads the values by name
```

**1. Start a project with the controller in it**

1. In TouchDesigner choose **File → New**. You get TouchDesigner's starter project.
   If it already contains some example nodes, leave them alone - they don't affect
   this.
2. **File → Save As...** and save it in a new folder.
3. Add the controller: run the build script (section 2), or drag `virtual_midi.tox`
   onto the network. A node called **`virtual_midi`** appears.

**2. Start the music, then free up your keyboard**

1. Right-click `virtual_midi` → **View...** to open the controller window.
2. Click **PLAY** in the sequencer. You hear the starter pattern.
3. Click the **ON** button (top left) so it says **OFF**. The music keeps playing, but
   your keyboard now types normally. *Skip this and typing node names would play
   notes and trigger shortcuts.*
4. Don't want to hear the loop repeating while you work? Click **Sound: ON** so it says
   **Sound: off**. The pattern keeps playing silently and the circle still reacts.

**3. Pick out the notes - Select CHOP**

1. With the mouse over an empty spot to the right of `virtual_midi`, press **Tab** →
   click the **CHOP** tab → click **Select**. Click to place it. It's named `select1`.
2. In its parameter panel, set:
   - **CHOP:** `virtual_midi/out1` (this reads the controller's output - no wire needed)
   - **Channel Names:** `ch1n*` (`*` means "every note")
3. Check: `select1`'s preview shows lines jumping up as notes play.

**4. Turn "any note playing" into one value - Math CHOP**

1. **Tab → CHOP → Math**, and place it to the right of `select1`.
2. Wire them: drag from the **tab on the right edge of `select1`** to the **tab on the
   left edge of `math1`**.
3. Click `math1`. In its parameter panel, open the **OP** page and set **Combine
   Channels** to **Maximum**.
4. Check: `math1` now shows a single line that jumps up whenever *any* note plays.

**5. Make it a smooth pulse - Lag CHOP**

1. **Tab → CHOP → Lag**, and place it to the right of `math1`.
2. Wire the **right-edge tab of `math1`** to the **left-edge tab of `lag1`**.
3. The **Lag** setting has two boxes: how long rising takes and how long falling takes
   (in seconds). Type `0.05` in the first and `0.3` in the second.
4. Check: `lag1`'s line now rises quickly and fades out gently.

**6. Draw the circle - Circle TOP**

1. **Tab → TOP → Circle**, and place it below the others. It doesn't need a wire - its
   settings will read `lag1` by name.
2. **Radius** has two boxes side by side (one for the circle's X size, one for its Y
   size). In **both**, type the line below and press **Enter**:

   ```
   0.05 + op('lag1')[0] * 0.25
   ```

   It means "a small circle, plus up to 0.25 more while notes play". The boxes change
   colour to show they are expressions.

**7. Colour it with the Mod wheel**

**Fill Color** has three boxes: red, green and blue. Type one line into each:

| Box | Type this | Meaning |
|---|---|---|
| Red | `op('virtual_midi/out1')['ch1c1']` | More red as Mod rises |
| Green | `0.2` | A little green, always |
| Blue | `1 - op('virtual_midi/out1')['ch1c1']` | Less blue as Mod rises |

Check: in the controller window, the **Mod** slider creeps up by itself while the
sequencer plays (its starter lane rises from 0 to 100% over each loop), and the
circle follows from blue to red.

**8. Watch it**

Right-click `circle1` → **View...** and put that window beside the controller window.

- The circle pulses with every note.
- Over each loop it shifts from blue to red, following the Mod lane.
- Drag the **Mod** slider to take over by hand; let go and the lane carries on.

**If something doesn't work**

- **A box turns red or shows an error:** check the node name in the expression matches
  the name on the node (e.g. `lag1`, not `lag2`), and that the quotes are straight
  `'` quotes.
- **Nothing moves:** make sure the sequencer is still playing (the button says
  **STOP** while it plays).
- **The colour never changes:** watch the controller's **Mod** slider while it plays.
  If it doesn't move, rebuild the controller with the latest script, then switch the
  controller **ON** and **OFF** once (that releases a stuck V-key hold). If the slider
  moves but the circle doesn't, re-check the Fill Color expressions.
- **The circle is stretched:** you typed the Radius expression into only one of its
  two boxes (X and Y).

**Try next**

- **Bend moves it sideways:** in the Circle's **Center** first box, type
  `op('virtual_midi/out1')['ch1bend'] * 0.3`, then drag the **Bend** slider.
- **React to one note only:** change `select1`'s Channel Names to `ch1n60` (middle C).

The pattern you just used works for anything in TouchDesigner: **pick the channels you
want (Select) → shape them (Math, Lag) → type an expression into any setting.**

### Second example: a dot that follows the melody

Example 1 reacts to *whether* notes play and *how hard*: its size follows velocity
(switch the controller ON and press **1** for soft or **9** for loud while the pattern
plays, and watch it change). This one
also uses **which note** plays: a dot glides left and right with the pitch, and slides
exactly as far as you bend. It builds on example 1's project and takes about five
minutes.

```
virtual_midi/out1 ··> select2 ──> lag2 ··> circle2 (left/right)  ─┐
virtual_midi/out1 ································> (bend)       ├──> add1
lag1 (from example 1) ····························> (size)       │
circle1 (from example 1) ─────────────────────────────────────────┘
```

**1. Get the pitch - Select CHOP**

1. **Tab → CHOP → Select**, placed below example 1's nodes. It's named `select2`.
2. Set **CHOP** to `virtual_midi/out1` and **Channel Names** to `pitch`.
3. Check: its line steps up and down with the melody. `pitch` is the note number of
   the highest note playing (60 = middle C, 61 = C#, ...). Between notes it holds its
   last value.

**2. Make it glide - Lag CHOP**

1. **Tab → CHOP → Lag** to the right of `select2`. Wire `select2`'s right-edge tab to
   `lag2`'s left-edge tab.
2. Set both **Lag** boxes to `0.08`. The value now slides between notes instead of
   jumping.

**3. Draw the dot - Circle TOP**

1. **Tab → TOP → Circle** (`circle2`). Fill in these settings, pressing **Enter** after
   each:

   | Setting | Box | Type this |
   |---|---|---|
   | **Radius** | X and Y (both) | `0.03 + op('lag1')[0] * 0.05` |
   | **Center** | first (X) | `(op('lag2')['pitch'] - 66) * 0.035 + op('virtual_midi/out1')['ch1bend'] * 0.07` |
   | **Center** | second (Y) | `0.3` |

2. What the Center X line means: each note moves the dot `0.035` sideways, centred
   between C4 and B4 (`66` is the middle of that octave). Pitch bend moves the pitch up
   to 2 notes, so it moves the dot up to `2 × 0.035 = 0.07` - the dot always sits where
   the sound actually is.

**4. Show both circles together - Add TOP**

1. **Tab → TOP → Add** (`add1`). It has **two** input tabs on its left edge, one above
   the other.
2. Wire `circle1`'s right-edge tab into one of them, and `circle2`'s into the other.
3. Right-click `add1` → **View...**. The big circle pulses and changes colour, the dot
   above it traces the melody.

**5. Play with it**

Switch the controller **ON** (top-left button) and try:

- **Keys A to K** - the dot jumps to each note you play (A = C on the far left,
  K = the next C on the right).
- **Hold C and move the mouse**, or drag the **Bend** slider - the dot slides with the
  bent pitch and springs back when you let go.
- **Draw in the Bend lane** - the sequencer now bends the melody on its own, and the
  dot follows.
- **Z / X (octave)** moves the notes a whole octave, which takes the dot off screen.
  To follow a different octave, change the `66` in Center X (12 lower per octave down).

Switch it **OFF** again before typing in TouchDesigner.

### Other common recipes

Each of these uses the same building blocks as the example.

- **No typing:** click `select1` (or any CHOP) and hover its preview to see channel
  names. Drag a channel name onto a setting and choose **CHOP Reference** from the
  menu that pops up. TouchDesigner writes the expression for you.
- **One note = one action:** set a Select CHOP to a single note (e.g. `ch1n60`), then
  add **Tab → DAT → CHOP Execute** and set its **CHOPs** setting to that Select. Its
  code has an `onOffToOn` section that runs every time the note starts: switch scenes,
  fire a pulse, swap a video.
- **Different notes do different things:** use several Select CHOPs, one per note or
  range (e.g. `ch1n[60-64]`, or list names like `ch1n60 ch1n62`).
- **Scale a 0–1 value to another range:** on a **Math** CHOP's **Range** page, map
  `From Range` 0–1 to `To Range` e.g. 0–360 for rotation.
- **Already have a project built for a real MIDI keyboard?** Point it at
  `virtual_midi/out1` instead of your **MIDI In** CHOP (or wire `virtual_midi`'s
  right-edge output where the MIDI In's output went). The channel names match; only
  the pitch-bend name may differ, which a **Rename** CHOP fixes. Or use real MIDI
  (section 6), which needs no rewiring at all.

### Working tips

- **Turn the controller OFF while building** (typing node names would otherwise play
  notes), and **ON** when you want to play it. The sequencer keeps playing while it's
  OFF - OFF only stops it listening to your keyboard.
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
generated music. Add a Text node (**Tab → DAT → Text**), right-click it → **Edit Contents**, paste
this in, close the editor, then right-click it → **Run Script**:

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
