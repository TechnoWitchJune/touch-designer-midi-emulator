# Virtual MIDI Controller for TouchDesigner

Play TouchDesigner like a MIDI keyboard using only your **computer keyboard and mouse**.
No MIDI hardware needed.

- Keys on your keyboard become piano notes
- Number keys set how hard you "hit" the notes (velocity)
- Hold **C** and move the mouse to bend pitch; hold **V** and move the mouse for the mod wheel
- **Q** works as a sustain pedal
- Optionally sends real MIDI to other apps (Ableton, VCV Rack, synths...)

You run one Python file inside TouchDesigner, and it builds a ready-to-use component
(a `.tox` file) for you. Think of a `.tox` like a prefab: one box you drop into any
project, with all the wiring hidden inside.

---

## 1. Download the script from GitHub

1. Open this repository's page on GitHub in your web browser.
2. Click the file **`build_midi_emulator.py`**.
3. Click the **Download raw file** button (the small down-arrow icon near the top
   right of the file view).
   - Or: click the green **Code** button on the main repo page, then **Download ZIP**,
     and unzip it.
4. Put the file somewhere easy to find, like your Desktop or your TouchDesigner
   project folder.

## 2. Install dependencies

**Good news: there is nothing to install for Python.**
TouchDesigner comes with its own built-in copy of Python, and this script only uses
what is already inside TouchDesigner. You do **not** need to install Python, `pip`,
or any packages on Windows, macOS, or Linux.

The only thing you need is **TouchDesigner** itself (the free Non-Commercial version
works): <https://derivative.ca/download>

### Optional: a virtual MIDI port (only if you want to send MIDI to other apps)

Skip this unless you want the controller to also show up as a MIDI device in other
programs, or your project already listens to a **MIDI In** node you don't want to rewire.

**macOS** (built in, nothing to download)
1. Open **Audio MIDI Setup** (Applications → Utilities).
2. Menu **Window → Show MIDI Studio**.
3. Double-click **IAC Driver**.
4. Tick **Device is online**. Make sure there is at least one bus listed
   (click **+** to add one). Click **Apply**.

**Windows** (needs a small free program)
1. Download and install **loopMIDI** by Tobias Erichsen:
   <https://www.tobias-erichsen.de/software/loopmidi.html>
2. Open loopMIDI, type a name like `Virtual MIDI`, and click **+**.
3. Leave loopMIDI running while you use TouchDesigner.

> **Important:** TouchDesigner only looks for MIDI devices when it starts. Create the
> virtual port **before** opening TouchDesigner (or save and restart it afterwards).

---

## 3. Build the component in TouchDesigner

1. Open TouchDesigner and open your project (or start a new one).
2. Save the project once (**File → Save**). The `.tox` file will be saved next to it.
3. In the network area, press **Tab** to open the node menu, click the **DAT** tab,
   and choose **Text**. A Text node appears.
4. Open `build_midi_emulator.py` in any text editor (Notepad, TextEdit), select
   everything, and copy it.
5. In TouchDesigner, click the Text node, then click the small **edit** button
   (or right-click it → **Edit Contents**), paste, and close the editor.
   - Tip: you can also just drag the `.py` file from your Desktop onto the network;
     TouchDesigner makes a Text node from it automatically. I had to do this to get it to work.
6. Right-click the Text node → **Run Script**.

You should now see a new blue node called **`virtual_midi`**, and a file named
**`virtual_midi.tox`** next to your project in your file directory. To check for messages, open the
**Textport** (menu **Dialogs → Textport and DATs**); it should say
`Built ... and saved ...`.

Running the script again rebuilds the component from scratch (it replaces the old one).

### Using it in other projects

Drag **`virtual_midi.tox`** from your file browser onto any TouchDesigner network.
That's it - no need to run the script again.

---

## 4. Playing it

The controller listens to your keyboard **anywhere** in TouchDesigner (except while
you are typing in a text editor). Turn it off with the **Active** switch when you
want to type normally.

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
| **Q** | Sustain pedal on/off (notes keep ringing until you turn it off) |
| **C** + move mouse left/right | Pitch bend (springs back to centre when you let go of C) |
| **V** + move mouse up/down | Mod wheel (stays where you leave it) |
| **Ctrl** while holding C or V | Fine control (10× slower) |
| **Esc** | Panic: stop all notes |

Holding a key down does not re-trigger the note - key repeat is ignored.

### The settings panel

Click the `virtual_midi` node and look at the parameter panel on the right.

**Controller page**
- **Active** - on/off switch for the whole controller
- **Octave**, **Velocity**, **Sustain** - same as the keys above, but clickable
- **MIDI Channel** - which MIDI channel (1-16) notes are sent on
- **Mouse Sensitivity** - how far the mouse must move for a full bend
- **Panic** - stop all notes

**Output page**
- **Send to MIDI Out port** - also send real MIDI (see section 5)
- **Lowest / Highest note channel** - limit how many note channels the output has
  (e.g. 48 to 84) to keep things tidy
- **Refresh channels** - rebuild the output channels

---

## 5. Connecting it to your project

You have two choices. Pick whichever matches how your project is built.

### Option A - Wire it in directly (easiest, most precise)

The `virtual_midi` node has an output on its right side. Connect it to anything that
takes CHOP channels. It outputs channels named the same way a **MIDI In** CHOP does:

| Channel | Meaning |
|---|---|
| `ch1n60` | Note 60 (middle C) on MIDI channel 1. `0` = off, otherwise velocity from 0 to 1 |
| `ch1c1` | Mod wheel, 0 to 1 |
| `ch1c64` | Sustain pedal, 0 or 1 |
| `ch1bend` | Pitch bend, -1 to 1 (0 = centre) |
| `octave`, `velocity` | Current settings, handy for on-screen labels |

If your project already uses a **MIDI In** CHOP, you can usually replace it with
`virtual_midi` and keep everything after it the same. (The pitch-bend channel name
may differ from what your MIDI In node uses - rename it with a **Rename** CHOP if needed.)

There is also a second output (`out_events`) from an **Event** CHOP: one sample per
playing note with a built-in attack/decay/sustain/release envelope. Useful for
spawning visuals per note.

### Option B - Send real MIDI (no rewiring, works with other apps)

1. Set up a virtual MIDI port (section 2).
2. Dive into `virtual_midi` (select it and press **I**), click **`midiout1`**, and
   choose your IAC / loopMIDI port as its device. Press **U** to go back up.
3. Turn on **Send to MIDI Out port** on the Output page.
4. In your project's **MIDI In** CHOP - or in Ableton, VCV Rack, etc. - choose the
   same port as the input.

Now the controller behaves like a plugged-in MIDI keyboard. MIDI is limited to
128 steps per control, so Option A is smoother when you only need TouchDesigner.

---

## Troubleshooting

- **Nothing happens when I press keys** - check **Active** is on, and that you are
  not typing in a text editor window. Make sure the timeline is playing (the
  play button at the bottom of the window).
- **Notes get stuck** - press **Esc** or the **Panic** button. Check **Sustain** is off.
- **My MIDI port isn't listed** - create it first, then restart TouchDesigner.
- **Other apps don't receive MIDI** - check **Send to MIDI Out port** is on and that
  `midiout1` has the right device selected. TouchDesigner must stay open.
- **Error when running the script** - open the Textport (Dialogs → Textport) and
  copy the red error message when asking for help. Lines starting with `(note)` are
  harmless warnings, not errors.
- **TouchDesigner shortcuts fire while playing** - some keys also do
  things in TouchDesigner's interface. Hover your mouse over an empty part of a
  viewer or panel, or switch **Active** off when editing your project.

## Customising

Everything lives inside `build_midi_emulator.py`. To change the key layout, edit the
`WHITE` and `BLACK` lists near the top, then run the script again.

## License

See [LICENSE](LICENSE).
