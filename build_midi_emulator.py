"""
build_midi_emulator.py
======================

Builds a "Virtual MIDI Controller" component inside TouchDesigner and saves it
as virtual_midi.tox. Play notes with your computer keyboard, bend pitch and
move the mod wheel with your mouse -- no MIDI hardware needed.

HOW TO RUN (see README.md for the full walkthrough):
  1. In TouchDesigner, create a Text DAT (or open the Textport: Alt+T / Option+T).
  2. Paste this whole file into the Text DAT.
  3. Right-click the Text DAT -> "Run Script".

The script runs inside TouchDesigner's own built-in Python. It needs no extra
packages. Run it from any network (for example /project1); the component is
created there.

What it builds (all inside one Container COMP named `virtual_midi`):
  keyboard1   Keyboard In DAT  - listens to every key press/release
  kb_callbacks Text DAT        - turns keys into notes, octave, velocity, sustain
  mouse1      Mouse In CHOP    - mouse position for pitch bend / mod wheel
  mouse_exec  CHOP Execute DAT - turns mouse movement into bend / mod values
  zero1       Constant CHOP    - required input for the Event CHOP
  event1      Event CHOP       - polyphonic note engine with ADSR envelopes
  midi_chans  Script CHOP      - outputs MIDI-style channels (ch1n60, ch1c1...)
  midiout1    MIDI Out CHOP    - optional mirror to a real/virtual MIDI port
  out1        Out CHOP         - the component's output (wire this anywhere)
  gui_exec    Panel Execute DAT - makes the on-screen piano/buttons clickable
  seq_exec    Execute DAT      - step sequencer (pattern + clock, up to 1024 steps)
  voice0-7, synth_mix, synth_out - preview synth: sine voices -> speakers
  key_*, btn_*, sl_*  Text COMPs - the on-screen controller itself
"""

COMP_NAME = 'virtual_midi'
SEQ_MAX_STEPS = 1024              # longest sequencer pattern (64 bars)
# Voice pitch = base note x bend (+/-2 semitones) x vibrato (5.5 Hz, depth up
# to +/-0.5 semitone with Mod). Re-evaluated by TouchDesigner every frame.
VOICE_FREQ_EXPR = ("parent().fetch('vfreq%d', 440.0) * 2 ** ((2 * parent().fetch('bend', 0.0)"
                   " + 0.5 * parent().fetch('mod', 0.0) * math.sin(absTime.seconds * 34.5575))"
                   " / 12.0)")
SYNTH_VOICES = 8                  # max notes the preview synth plays at once
TOX_FILE = 'virtual_midi.tox'

# ---------------------------------------------------------------------------
# Code placed inside the component. Kept as strings so this one file is the
# whole project. Each string becomes a Text DAT inside the component.
# ---------------------------------------------------------------------------

KEYBOARD_CALLBACKS = r'''
# Keyboard -> notes. Edited by build_midi_emulator.py; safe to tweak.
# Piano layout: home row = white keys, row above = black keys.
WHITE = {'a': 0, 's': 2, 'd': 4, 'f': 5, 'g': 7, 'h': 9, 'j': 11,
         'k': 12, 'l': 14, ';': 16}
BLACK = {'w': 1, 'e': 3, 't': 6, 'y': 8, 'u': 10, 'o': 13, 'p': 15}
LAYOUT = dict(WHITE, **BLACK)
VEL_KEYS = {str(n): n for n in range(1, 10)}   # 1..9 = soft..loud

comp = parent()

def _midi_on():
    return bool(comp.par.Mirrormidi.eval())

def _chan():
    return int(comp.par.Midichannel.eval())

def _velocity(shift, alt):
    if shift:
        return 127
    if alt:
        return 40
    return int(comp.par.Velocity.eval())

def _refresh():
    op('midi_chans').cook(force=True)   # also redraws the on-screen GUI

# ---- Public API: use these from your own scripts to play sequences --------
#   m = op('virtual_midi/kb_callbacks').module
#   m.play(60)                  # middle C, current velocity, 250 ms
#   m.play(64, vel=110, length_ms=500)
#   m.note_on('mine', 67, 90) ... m.note_off('mine')
def note_on(key, note, vel=None):
    if vel is None:
        vel = int(comp.par.Velocity.eval())
    if key in comp.fetch('held', {}):
        note_off(key)
    _note_on(key, int(note), int(vel))
    _refresh()

def note_off(key):
    _note_off(key)
    _refresh()

def play(note, vel=None, length_ms=250):
    key = 'play_%d_%d' % (int(note), absTime.frame)
    note_on(key, note, vel)
    run("op(args[0]).module.note_off(args[1])", me.path, key,
        delayMilliSeconds=int(length_ms))
    return key

def _note_on(key, note, vel):
    held = comp.fetch('held', {})
    ev_id = op('event1').createEvent(hold=True, index=note,
                                     samples=[vel / 127.0])
    held[key] = (note, ev_id)
    comp.store('held', held)
    notes = comp.fetch('notes', {})
    notes[note] = vel / 127.0
    comp.store('notes', notes)
    if _midi_on():
        op('midiout1').sendNoteOn(_chan(), note, vel)

def _note_off(key):
    held = comp.fetch('held', {})
    if key not in held:
        return
    note, ev_id = held.pop(key)
    comp.store('held', held)
    if comp.par.Sustain.eval():
        sus = comp.fetch('sustained', [])
        sus.append((note, ev_id))
        comp.store('sustained', sus)
        return
    _release(note, ev_id)

def _release(note, ev_id):
    try:
        op('event1').releaseEvent(id=ev_id)
    except Exception:
        pass
    notes = comp.fetch('notes', {})
    # only clear if no other held key is playing the same note
    still = any(n == note for n, _ in comp.fetch('held', {}).values())
    if not still:
        notes.pop(note, None)
    comp.store('notes', notes)
    if _midi_on():
        op('midiout1').sendNoteOff(_chan(), note)

def release_sustained():
    for note, ev_id in comp.fetch('sustained', []):
        _release(note, ev_id)
    comp.store('sustained', [])
    _refresh()

def panic():
    op('event1').releaseEvent()
    comp.store('held', {})
    comp.store('sustained', [])
    comp.store('notes', {})
    if _midi_on():
        op('midiout1').panic()
    _refresh()

def onKey(dat, key, character, alt, lAlt, rAlt, ctrl, lCtrl, rCtrl,
          shift, lShift, rShift, state, time):
    # OFF ignores presses only - releases still count, so nothing stays held
    if state and not comp.par.Active.eval():
        return
    k = (key or '').lower()
    gui = op('gui_exec').module
    if state and gui.wants_key(k):          # typing a lane value: keys go there
        gui.type_key(k, character or '')
        return

    if state:
        if k == 'z':
            comp.par.Octave = max(-1, int(comp.par.Octave.eval()) - 1)
            return
        if k == 'x':
            comp.par.Octave = min(8, int(comp.par.Octave.eval()) + 1)
            return
        if k in VEL_KEYS:
            comp.par.Velocity = int(round(VEL_KEYS[k] * 127 / 9.0))
            return
        if k == 'q':
            # Parameter Execute releases held notes when sustain turns off
            comp.par.Sustain = 1 - int(comp.par.Sustain.eval())
            return
        if k in ('esc', 'escape'):
            panic()
            return

    # C = pitch bend wheel, V = mod wheel (hold key + move mouse)
    comp.store('fine', bool(ctrl))
    if state and ctrl and k in ('c', 'v'):  # Ctrl+C / Ctrl+V = copy / paste
        return
    if k == 'c':
        if state and not comp.fetch('bendhold', False):
            comp.store('bendanchor', float(op('mouse1')['tx']))
            comp.store('bendhold', True)
        elif not state and comp.fetch('bendhold', False):
            comp.store('bendhold', False)
            comp.store('bend', 0.0)            # spring back to centre
            op('mouse_exec').module.send_wheels()
            _refresh()
        return
    if k == 'v':
        if state and not comp.fetch('modhold', False):
            comp.store('modanchor', float(op('mouse1')['ty']))
            comp.store('modstart', comp.fetch('mod', 0.0))
            comp.store('modhold', True)
        elif not state:
            comp.store('modhold', False)       # mod wheel stays put
        return

    if k not in LAYOUT:
        return
    held = comp.fetch('held', {})
    if state and k not in held:          # guard swallows OS key-repeat
        note = LAYOUT[k] + 12 * (int(comp.par.Octave.eval()) + 1)
        if 0 <= note <= 127:
            _note_on(k, note, _velocity(shift, alt))
    elif not state:
        _note_off(k)
    _refresh()
    return

def onShortcut(dat, shortcutName, time):
    return
'''

MOUSE_EXEC = r'''
# Mouse -> pitch bend (hold C, move mouse left/right) and
#          mod wheel  (hold V, move mouse up/down).
# Movement is relative to where the mouse was when you pressed the key,
# so it feels like grabbing a wheel. Hold Ctrl for fine control.
comp = parent()

def _sens():
    s = float(comp.par.Mousesens.eval())
    if comp.fetch('fine', False):
        s *= 0.1
    return s

def onValueChange(channel, sampleIndex, val, prev):
    mx = float(op('mouse1')['tx'])
    my = float(op('mouse1')['ty'])
    changed = False
    if comp.fetch('bendhold', False):
        ax = comp.fetch('bendanchor', mx)
        bend = max(-1.0, min(1.0, (mx - ax) * _sens()))
        comp.store('bend', bend)
        changed = True
    if comp.fetch('modhold', False):
        ay = comp.fetch('modanchor', my)
        start = comp.fetch('modstart', 0.0)
        mod = max(0.0, min(1.0, start + (my - ay) * _sens() * 0.5))
        comp.store('mod', mod)
        changed = True
    if changed:
        send_wheels()
        op('midi_chans').cook(force=True)
    return

def send_wheels():
    if not comp.par.Mirrormidi.eval():
        return
    ch = int(comp.par.Midichannel.eval())
    bend = comp.fetch('bend', 0.0)
    mod = comp.fetch('mod', 0.0)
    out = op('midiout1')
    out.sendPitchBend(ch, int(round(8192 + bend * 8191)))
    out.sendControl(ch, 1, int(round(mod * 127)))
'''

CHANNEL_SCRIPT = r'''
# Script CHOP: publishes the controller state as MIDI-In-style channels.
#   ch<C>n<N>  note N on MIDI channel C (0 = off, else velocity 0..1)
#   ch<C>c1    mod wheel 0..1
#   ch<C>c64   sustain pedal 0/1
#   ch<C>bend  pitch bend -1..1 (0 = centre)
#   pitch      highest sounding note number (holds its last value in silence)
#   octave, velocity  current settings (handy for on-screen labels)
comp = parent()

def onSetupParameters(scriptOp):
    return

def onPulse(par):
    return

def onCook(scriptOp):
    c = int(comp.par.Midichannel.eval())
    lo = int(comp.par.Notelow.eval())
    hi = int(comp.par.Notehigh.eval())
    notes = comp.fetch('notes', {})
    scriptOp.clear()
    scriptOp.numSamples = 1
    for n in range(min(lo, hi), max(lo, hi) + 1):
        scriptOp.appendChan('ch%dn%d' % (c, n))[0] = notes.get(n, 0.0)
    scriptOp.appendChan('ch%dc1' % c)[0] = comp.fetch('mod', 0.0)
    scriptOp.appendChan('ch%dc64' % c)[0] = float(comp.par.Sustain.eval())
    scriptOp.appendChan('ch%dbend' % c)[0] = comp.fetch('bend', 0.0)
    if notes:
        comp.store('pitch', max(notes))
    scriptOp.appendChan('pitch')[0] = comp.fetch('pitch', 60)
    scriptOp.appendChan('octave')[0] = float(comp.par.Octave.eval())
    scriptOp.appendChan('velocity')[0] = float(comp.par.Velocity.eval()) / 127.0
    gui = op('gui_exec')
    if gui is not None:
        if comp.fetch('wheelsonly', False):
            gui.module.update_wheels()   # automation: just the sliders
        else:
            gui.module.update()          # light up keys, refresh labels
    _update_synth(notes)
    return

def _update_synth(notes):
    # Preview synth: one sine voice (voice0..N) per sounding note, lowest first.
    voices = ops('voice*')
    playing = sorted(notes.items())[:len(voices)] if comp.par.Sound.eval() else []
    # Each voice's frequency is an expression (see VOICE_FREQ_EXPR) adding
    # bend and vibrato every frame; here we only set its base pitch.
    for i, osc in enumerate(voices):
        n, vel = playing[i] if i < len(playing) else (69, 0.0)
        comp.store('vfreq%d' % i, 440.0 * 2 ** ((n - 69) / 12.0))
        osc.par.amp = 0.15 * vel
'''

PAR_EXEC = r'''
# Parameter Execute: reacts to the buttons on the component's panel.
comp = parent()

def onPulse(par):
    if par.name == 'Panic':
        op('kb_callbacks').module.panic()
    elif par.name == 'Rebuildchans':
        op('midi_chans').cook(force=True)
    elif par.name == 'Seqclear':
        op('seq_exec').module.clear()
    return

def onValueChange(par, prev):
    if par.name == 'Active' and not par.eval():
        comp.store('bendhold', False)       # a missed key release can't leave
        comp.store('modhold', False)        # bend / mod stuck "held"
    if par.name == 'Sustain' and not par.eval():
        op('kb_callbacks').module.release_sustained()
    if par.name == 'Seqplay' and par.eval():
        op('seq_exec').module.restart()
    op('midi_chans').cook(force=True)
    return
'''


SEQ_EXEC = r'''
# Execute DAT: the step sequencer pattern and clock. Runs once per frame.
# A pattern is a set of (step, note) pairs. The on-screen grid is a window
# onto it: ROWS chromatic notes from `Seqlow` up, COLS steps of bar `Seqbar`.
comp = parent()
ROWS, COLS = 12, 16                 # visible grid size (matches the GUI)

def notes():
    return comp.fetch('seqnotes', set())

def _save(pattern):
    comp.store('seqnotes', pattern)
    _redraw()

def length():
    return max(1, int(comp.par.Seqlength.eval()))

def bars():
    return (length() + COLS - 1) // COLS

def cell(r, c):
    """Visible (row, column) -> (step, note)."""
    return ((int(comp.par.Seqbar.eval()) - 1) * COLS + c,
            int(comp.par.Seqlow.eval()) + r)

def set_note(step, note, on):
    pattern = set(notes())
    if ((step, note) in pattern) != on:
        (pattern.add if on else pattern.discard)((step, note))
        _save(pattern)

def _move_playhead(pos):
    # Glide the line to step position `pos` (float) if that step is on the
    # visible bar; None (or another bar) hides it.
    ph, a, b = op('playhead'), op('seq_0_0'), op('seq_0_1')
    if ph and a and b:
        col = None if pos is None else pos - cell(0, 0)[0]
        visible = col is not None and 0 <= col < COLS
        ph.par.w = 3 if visible else 0
        if visible:
            ph.par.x = a.par.x.eval() + col * (b.par.x.eval() - a.par.x.eval())

# ---- Automation lanes: {lane: {step: value}}, straight lines between points
LANES = {'mod': (0.0, 1.0), 'bend': (-1.0, 1.0)}      # value range per lane
NO_LANES = {'mod': {}, 'bend': {}}

def lanes():
    return comp.fetch('seqlanes', NO_LANES)

def _save_lanes(all_lanes):
    comp.store('seqlanes', all_lanes)
    _redraw()

def set_auto(lane, step, value):
    """Set an automation point (in the lane's range), or remove it with None."""
    pts = dict(lanes()[lane])
    if value is None:
        if pts.pop(step, None) is None:
            return
    else:
        lo, hi = LANES[lane]
        pts[step] = max(lo, min(hi, float(value)))
    _save_lanes(dict(lanes(), **{lane: pts}))

def clear_lane(lane):
    _save_lanes(dict(lanes(), **{lane: {}}))

def lane_value(lane, pos):
    """Value at step position `pos`, wrapping round the loop; None if empty."""
    loop = length()
    pts = sorted((s, v) for s, v in lanes()[lane].items() if s < loop)
    if not pts:
        return None
    if pos < pts[0][0]:
        pos += loop
    ring = pts + [(pts[0][0] + loop, pts[0][1])]
    for (s0, v0), (s1, v1) in zip(ring, ring[1:]):
        if s0 <= pos < s1:
            return v0 + (v1 - v0) * (pos - s0) / (s1 - s0)
    return pts[-1][1]

def apply_wheels(values):
    # Store bend/mod values, send MIDI, and refresh outputs + sliders only.
    changed = {k: v for k, v in values.items() if abs(v - comp.fetch(k, 0.0)) > 1e-4}
    if not changed:
        return
    for k, v in changed.items():
        comp.store(k, v)
    op('mouse_exec').module.send_wheels()
    comp.store('wheelsonly', True)         # light redraw (see midi_chans)
    op('midi_chans').cook(force=True)
    comp.store('wheelsonly', False)

def _play_lanes(pos):
    # A lane is ignored while your hand holds that control (slider or C / V).
    held = lambda k: comp.fetch(k + 'hold', False) or comp.fetch(k + 'drag', False)
    values = {k: lane_value(k, pos) for k in LANES if not held(k)}
    apply_wheels({k: v for k, v in values.items() if v is not None})

def clear():
    comp.store('seqlanes', NO_LANES)
    _save(set())

# Starter pattern: 2-bar melody (a note every 2 steps) with a bass line an
# octave below - scroll down to see it; "Notes -oct" lights up to say so.
DEFAULT_MELODY = [60, 67, 64, 67, 69, 67, 64, 67, 62, 69, 65, 69, 71, 67, 62, 67]
DEFAULT_BASS = {(0, 48), (8, 48), (16, 43), (24, 43)}
DEFAULT_LANES = {'mod': {0: 0.0, 28: 1.0}, 'bend': {}}   # slow vibrato swell
RESET_SETTINGS = ('Seqplay', 'Tempo', 'Seqlength', 'Seqbar', 'Seqfollow', 'Seqlow')

def reset():
    # Starter pattern + default sequencer settings. Sync offset is kept.
    for name in RESET_SETTINGS:
        comp.par[name].val = comp.par[name].default
    comp.store('seqlanes', DEFAULT_LANES)
    _save({(i * 2, n) for i, n in enumerate(DEFAULT_MELODY)} | DEFAULT_BASS)

def set_pattern(rows, low=60):
    """rows: strings, lowest note first; row i is MIDI note low + i.
    'x' = play, anything else = rest. Strings may be any length."""
    _save({(c, low + r) for r, line in enumerate(rows)
           for c, ch in enumerate(line) if ch.lower() == 'x'})

def restart():
    comp.store('seqphase', 0.0)
    comp.store('seqlast', absTime.seconds)
    comp.store('seqstep', -1)
    comp.store('seqview', -1)
    _redraw()

def _redraw():
    gui = op('gui_exec')
    if gui is not None:
        gui.module.update()

def onFrameStart(frame):
    if not comp.par.Seqplay.eval():
        if comp.fetch('seqstep', -1) != -1:
            comp.store('seqstep', -1)
            comp.store('seqview', -1)
            _move_playhead(None)
            if lanes()['bend']:
                apply_wheels({'bend': 0.0})   # don't leave pitch bent when stopped
            _redraw()
        return
    now = absTime.seconds
    last = comp.fetch('seqlast', now)
    steps_per_sec = max(1.0, float(comp.par.Tempo.eval())) / 60.0 * 4
    phase = comp.fetch('seqphase', 0.0) + (now - last) * steps_per_sec
    comp.store('seqlast', now)
    comp.store('seqphase', phase)
    # Notes fire on the true step. The playhead and flashes are drawn
    # `Audiooffset` ms late so they line up with the (buffered) preview sound.
    loop = length()
    view = phase - float(comp.par.Audiooffset.eval()) / 1000.0 * steps_per_sec
    view = view % loop if view >= 0 else None
    view_step = -1 if view is None else int(view)
    bar = view_step // COLS + 1                      # page turns with the line
    if view_step >= 0 and comp.par.Seqfollow.eval() and comp.par.Seqbar.eval() != bar:
        comp.par.Seqbar = bar
    _move_playhead(view)
    if view_step != comp.fetch('seqview', -1):
        comp.store('seqview', view_step)
        _redraw()
    _play_lanes(phase % loop)
    step = int(phase) % loop
    if step == comp.fetch('seqstep', -1):
        return
    comp.store('seqstep', step)
    kb = op('kb_callbacks').module
    note_ms = int(900.0 / steps_per_sec)     # 90% of a step
    for s, note in notes():
        if s == step:
            kb.play(note, length_ms=note_ms)  # redraws via midi_chans
    return

def onFrameEnd(frame):
    return
'''

GUI_EXEC = r'''
# Panel Execute: makes the on-screen controller clickable and keeps it
# up to date. Widgets are Text COMPs named key_*, btn_* and sl_*.
comp = parent()
KB = lambda: op('kb_callbacks').module

BLUE = (0.25, 0.6, 1.0)
WHITE_KEY, BLACK_KEY = (0.93, 0.93, 0.93), (0.13, 0.13, 0.15)
BTN, BTN_ON = (0.24, 0.24, 0.27), (0.2, 0.6, 0.35)
NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

def _set(w, name, val):
    p = getattr(w.par, name, None)
    if p is not None and p.eval() != val:
        p.val = val

def _col(w, rgb, font=None):
    for ch, v in zip('rgb', rgb):
        _set(w, 'bgcolor' + ch, v)
    if font is not None:
        for ch, v in zip('rgb', font):
            _set(w, 'fontcolor' + ch, v)

def _bar(label, frac, value_text):
    n = 14
    filled = int(round(max(0.0, min(1.0, frac)) * n))
    return '%s  [%s%s]  %s' % (label, '#' * filled, '-' * (n - filled), value_text)

def update():
    octave = int(comp.par.Octave.eval())
    sounding = comp.fetch('notes', {})
    for w in comp.findChildren(name='key_*', depth=1):
        semi = int(w.fetch('semitone', 0))
        note = semi + 12 * (octave + 1)
        is_white = w.fetch('white', True)
        label = '%s\n%s%d' % (w.fetch('letter', '').upper(),
                              NAMES[note % 12], note // 12 - 1)
        _set(w, 'text', label)
        if note in sounding:
            _col(w, BLUE, (1, 1, 1))
        elif is_white:
            _col(w, WHITE_KEY, (0.1, 0.1, 0.1))
        else:
            _col(w, BLACK_KEY, (0.9, 0.9, 0.9))
    on = lambda p: bool(p.eval())
    toggles = (('btn_active', comp.par.Active, 'ON', 'OFF'),
               ('btn_sustain', comp.par.Sustain, 'Sustain: ON', 'Sustain (Q)'),
               ('btn_midi', comp.par.Mirrormidi, 'MIDI Out: ON', 'MIDI Out: off'),
               ('btn_sound', comp.par.Sound, 'Sound: ON', 'Sound: off'),
               ('btn_seqfollow', comp.par.Seqfollow, 'Follow: ON', 'Follow: off'))
    for name, par, txt_on, txt_off in toggles:
        w = op(name)
        if w:
            _set(w, 'text', txt_on if on(par) else txt_off)
            _col(w, BTN_ON if on(par) else BTN)
    if op('lbl_octave'):
        _set(op('lbl_octave'), 'text', 'Octave %d' % octave)
    update_wheels()
    _update_sequencer(octave)

def update_wheels():
    # The three sliders only - cheap enough to run every frame (automation).
    vel = int(comp.par.Velocity.eval())
    mod = comp.fetch('mod', 0.0)
    bend = comp.fetch('bend', 0.0)
    if op('sl_vel'):
        _set(op('sl_vel'), 'text', _bar('Velocity', vel / 127.0, str(vel)))
    if op('sl_mod'):
        _set(op('sl_mod'), 'text', _bar('Mod', mod, '%d%%' % round(mod * 100)))
    if op('sl_bend'):
        _set(op('sl_bend'), 'text',
             _bar('Bend', (bend + 1) / 2, '%+d' % round(bend * 100)))

SEQ_OFF, SEQ_OFF_BEAT = (0.17, 0.17, 0.2), (0.24, 0.24, 0.28)
SEQ_ON, SEQ_HEAD, SEQ_HIT = (0.95, 0.6, 0.15), (0.35, 0.4, 0.5), (1.0, 0.9, 0.4)
SEQ_PAST, LBL_C, LBL = (0.1, 0.1, 0.11), (0.2, 0.3, 0.45), (0.08, 0.08, 0.1)
BLACK_NOTES = {1, 3, 6, 8, 10}         # rows drawn darker, like a piano roll

LANE_COLORS = {'mod': (0.3, 0.75, 0.9), 'bend': (0.75, 0.45, 0.95)}

def lane_text(lane, v):
    # Mod shows 0..100, Bend -100..+100 - the same numbers you type.
    return ('%+d' if lane == 'bend' else '%d') % round(v * 100)

def _update_lanes(s, loop, head):
    # Brightness + number per point; '.' = no point; [x] = selected square.
    sel, typing = comp.fetch('lanesel', None), comp.fetch('lanetyping', None)
    for lane, full in LANE_COLORS.items():
        pts = s.lanes()[lane]
        for c in range(s.COLS):
            w = op('lane_%s_%d' % (lane, c))
            if w is None:
                continue
            step = s.cell(0, c)[0]
            v = pts.get(step)
            if step >= loop:
                rgb, txt = SEQ_PAST, ''
            elif v is None:
                rgb, txt = (SEQ_HEAD if step == head else SEQ_OFF), '.'
            else:
                k = 0.25 + 0.75 * (abs(v) if lane == 'bend' else v)
                rgb, txt = tuple(a * k for a in full), lane_text(lane, v)
            if sel == (lane, step):
                txt = typing + '_' if typing is not None else '[%s]' % txt
            _set(w, 'text', txt)
            _col(w, rgb)
    if op('lbl_seqhelp'):
        _set(op('lbl_seqhelp'), 'text', 'typing: Enter saves, Esc cancels'
             if typing is not None else 'click or drag squares')

def _update_sequencer(octave):
    seq = op('seq_exec')
    if seq is None:
        return
    s = seq.module
    pattern, loop = s.notes(), s.length()
    head = comp.fetch('seqview', -1)       # delayed to match the sound
    low = int(comp.par.Seqlow.eval())
    for r in range(s.ROWS):
        n = low + r
        lbl = op('seqlbl_%d' % r)
        if lbl:
            _set(lbl, 'text', '%s%d' % (NAMES[n % 12], n // 12 - 1))
            _col(lbl, LBL_C if n % 12 == 0 else LBL)
        for c in range(s.COLS):
            w = op('seq_%d_%d' % (r, c))
            if w is None:
                continue
            step, note = s.cell(r, c)
            if step >= loop:
                rgb = SEQ_PAST
            elif (step, note) in pattern:
                rgb = SEQ_HIT if step == head else SEQ_ON
            elif step == head:
                rgb = SEQ_HEAD
            else:
                rgb = SEQ_OFF_BEAT if (c // 4) % 2 == 0 else SEQ_OFF
                if note % 12 in BLACK_NOTES:
                    rgb = tuple(v * 0.75 for v in rgb)
            _col(w, rgb)
    _update_lanes(s, loop, head)
    # light the scroll buttons when notes are hidden above / below the window
    for name, hidden in (('btn_sequp', any(n >= low + s.ROWS for _, n in pattern)),
                         ('btn_seqdown', any(n < low for _, n in pattern))):
        if op(name):
            _col(op(name), BTN_ON if hidden else BTN)
    if op('lbl_seqlen'):
        _set(op('lbl_seqlen'), 'text', 'Length %d' % loop)
    if op('lbl_seqbar'):
        _set(op('lbl_seqbar'), 'text',
             'Bar %d / %d' % (int(comp.par.Seqbar.eval()), s.bars()))
    playing = bool(comp.par.Seqplay.eval())
    if op('btn_seqplay'):
        _set(op('btn_seqplay'), 'text', 'STOP' if playing else 'PLAY')
        _col(op('btn_seqplay'), BTN_ON if playing else BTN)
    tempo = float(comp.par.Tempo.eval())
    if op('sl_tempo'):
        _set(op('sl_tempo'), 'text',
             _bar('Tempo', (tempo - 40) / 200.0, '%d BPM' % round(tempo)))
    sync = comp.par.Audiooffset
    if op('sl_sync'):
        _set(op('sl_sync'), 'text',
             _bar('Sync', sync.eval() / float(sync.max), '%d ms' % sync.eval()))

def _slider(w):
    u = max(0.0, min(1.0, float(w.panel.u)))
    if w.name == 'sl_vel':
        comp.par.Velocity = max(1, int(round(u * 127)))
        return
    if w.name == 'sl_tempo':
        comp.par.Tempo = round(40 + u * 200)
        return
    if w.name == 'sl_sync':
        comp.par.Audiooffset = round(u * comp.par.Audiooffset.max)
        return
    lane = w.name[3:]                      # 'mod' or 'bend'
    comp.store(lane + 'drag', True)        # your hand overrides the lane
    op('seq_exec').module.apply_wheels({lane: u if lane == 'mod' else u * 2 - 1})

FLIP = {'btn_active': 'Active', 'btn_sustain': 'Sustain', 'btn_midi': 'Mirrormidi',
        'btn_sound': 'Sound', 'btn_seqplay': 'Seqplay', 'btn_seqfollow': 'Seqfollow'}
# -/+ buttons: (parameter, step). Limits come from the parameter's own min/max.
NUDGE = {'btn_octdown': ('Octave', -1), 'btn_octup': ('Octave', 1),
         'btn_seqdown': ('Seqlow', -12), 'btn_sequp': ('Seqlow', 12),
         'btn_seqshorter': ('Seqlength', -4), 'btn_seqlonger': ('Seqlength', 4),
         'btn_seqprev': ('Seqbar', -1), 'btn_seqnext': ('Seqbar', 1)}

def _nudge(name, delta):
    par = comp.par[name]
    hi = op('seq_exec').module.bars() if name == 'Seqbar' else par.max
    par.val = int(max(par.min, min(hi, par.eval() + delta)))
    if name == 'Seqbar':
        comp.par.Seqfollow = False          # paging by hand stops auto-follow
    comp.par.Seqbar = min(int(comp.par.Seqbar.eval()), op('seq_exec').module.bars())

def _ctrl(w):
    # Ctrl held? Panel modifier state, else what the keyboard listener saw.
    return bool(getattr(w.panel, 'ctrl', 0)) or comp.fetch('fine', False)

def _paint(w):
    # While dragging, the clicked square keeps reporting u/v (beyond 0..1),
    # so convert to panel pixels and set whichever square is under the mouse.
    # Only squares of the same kind (note grid, or the same lane) are painted.
    px = w.par.x.eval() + w.panel.u * w.par.w.eval()
    py = w.par.y.eval() + w.panel.v * w.par.h.eval()
    s = op('seq_exec').module
    prefix = 'seq_' if w.name.startswith('seq_') else w.name.rsplit('_', 1)[0] + '_'
    for cell in comp.findChildren(name=prefix + '*', depth=1):
        x, y, h = cell.par.x.eval(), cell.par.y.eval(), cell.par.h.eval()
        if not (x <= px < x + cell.par.w.eval() and y <= py < y + h):
            continue
        kind, row, c = cell.name.split('_')
        step = s.cell(0, int(c))[0]
        if step >= s.length():                  # dimmed squares ignore clicks
            return
        erase = comp.fetch('painterase', False)
        if kind == 'seq':
            s.set_note(step, s.cell(int(row), 0)[1], comp.fetch('seqpaint', True))
        elif erase:
            s.set_auto(row, step, None)
        else:                                   # mouse height sets the value
            lo, hi = s.LANES[row]
            s.set_auto(row, step, lo + (hi - lo) * max(0.0, min(1.0, (py - y) / h)))
            comp.store('lanesel', (row, step))  # Enter types an exact value
        return

# ---- Typed entry: click a lane square, press Enter, type, Enter to save ----
ENTER, ESC, BACK = ('enter', 'return', 'numpadenter'), ('esc', 'escape'), ('backspace',)
ARROWS = {'left': -1, 'leftarrow': -1, 'right': 1, 'rightarrow': 1}

def wants_key(k):
    # True while typing, or when Enter is pressed with a lane square selected.
    return (comp.fetch('lanetyping', None) is not None
            or (k in ENTER and comp.fetch('lanesel', None) is not None))

def type_key(k, ch):
    lane, step = comp.fetch('lanesel')
    text, s = comp.fetch('lanetyping', None), op('seq_exec').module
    if text is None:                                # Enter starts typing
        text = ''
    elif k in ESC:
        text = None
    elif k in ENTER or k in ARROWS:
        if text.strip('-') or k in ENTER:           # empty Enter removes the point
            s.set_auto(lane, step, int(text) / 100.0 if text.strip('-') else None)
        text = None
        if k in ARROWS:                             # save and move on, still typing
            step = (step + ARROWS[k]) % s.length()
            comp.store('lanesel', (lane, step))
            comp.par.Seqfollow = False
            comp.par.Seqbar = step // s.COLS + 1
            text = ''
    elif k in BACK:
        text = text[:-1]
    elif ch == '-' and lane == 'bend':
        text = text[1:] if text.startswith('-') else '-' + text
    elif ch.isdigit() and len(text.strip('-')) < 3:
        text += ch
    comp.store('lanetyping', text)
    update()

def _confirm(title, message, action):
    # Pop-up "are you sure?" dialog; True only if the action button is clicked.
    return ui.messageBox(title, message, buttons=['Cancel', action]) == 1

def onOffToOn(panelValue):
    w = panelValue.owner
    if panelValue.name != 'lselect':
        return
    n = w.name
    if not n.startswith('lane_') and comp.fetch('lanesel', None) is not None:
        comp.store('lanesel', None)            # clicking elsewhere deselects
        comp.store('lanetyping', None)
        update()
    if n.startswith('key_'):
        note = int(w.fetch('semitone', 0)) + 12 * (int(comp.par.Octave.eval()) + 1)
        KB().note_on('mouse_' + n, note)
    elif n.startswith('sl_'):
        _slider(w)
    elif n.startswith(('seq_', 'lane_')):
        # Ctrl = erase. Otherwise notes flip to the opposite of the clicked
        # square and lanes take the mouse height; dragging carries it on.
        s = op('seq_exec').module
        _, r, c = n.split('_')
        comp.store('painterase', _ctrl(w))
        comp.store('lanesel', None)            # a new click ends any typing
        comp.store('lanetyping', None)
        comp.store('seqpaint', not _ctrl(w) and n.startswith('seq_')
                   and s.cell(int(r), int(c)) not in s.notes())
        _paint(w)
    elif n.startswith('btn_lane') and _confirm('Clear the %s lane?' % n[8:].title(),
                                              'Every automation point in it will be removed.',
                                              'Clear'):
        op('seq_exec').module.clear_lane(n[8:])
    elif n in FLIP:
        par = comp.par[FLIP[n]]
        par.val = not par.eval()
    elif n in NUDGE:
        _nudge(*NUDGE[n])
    elif n == 'btn_seqclear' and _confirm('Clear the step sequencer?',
                                          'Every note in the pattern will be removed.', 'Clear'):
        op('seq_exec').module.clear()
    elif n == 'btn_seqreset' and _confirm('Reset the step sequencer?',
                                          'The starter pattern and default sequencer settings '
                                          'come back (Sync is kept). Your pattern will be lost.',
                                          'Reset'):
        op('seq_exec').module.reset()
    elif n == 'btn_panic':
        KB().panic()
    return

def onOnToOff(panelValue):
    w = panelValue.owner
    if panelValue.name != 'lselect':
        return
    if w.name.startswith('key_'):
        KB().note_off('mouse_' + w.name)
    elif w.name in ('sl_mod', 'sl_bend'):
        comp.store(w.name[3:] + 'drag', False)   # the lane takes over again
        if w.name == 'sl_bend':                  # spring back like a real wheel
            op('seq_exec').module.apply_wheels({'bend': 0.0})
    return

def onValueChange(panelValue, prev):
    w = panelValue.owner
    if panelValue.name == 'u' and w.name.startswith('sl_') and w.panel.lselect:
        _slider(w)
    elif panelValue.name in ('u', 'v') and w.name.startswith(('seq_', 'lane_')) and w.panel.lselect:
        _paint(w)
    return

def onWhileOn(panelValue):
    return

def onWhileOff(panelValue):
    return
'''

# ---------------------------------------------------------------------------
# Builder helpers
# ---------------------------------------------------------------------------

def _setpar(o, name, value):
    """Set a parameter if it exists. Names vary a little between TD builds,
    so a missing one is reported rather than crashing the whole build."""
    p = getattr(o.par, name, None)
    if p is None:
        print('  (note) %s has no parameter "%s" - skipped' % (o.path, name))
        return
    p.val = value


def _first(pargroup):
    # appendX() returns a ParGroup in newer builds, a list of Par in older ones
    try:
        return pargroup[0]
    except TypeError:
        return pargroup


def _add_int(page, name, label, default, lo, hi):
    p = _first(page.appendInt(name, label=label))
    p.min, p.max = lo, hi
    p.normMin, p.normMax = lo, hi
    p.clampMin = p.clampMax = True
    p.default = default
    p.val = default
    return p


def _add_toggle(page, name, label, default):
    p = _first(page.appendToggle(name, label=label))
    p.default = default
    p.val = default
    return p


def build_parameters(comp):
    page = comp.appendCustomPage('Controller')
    _add_toggle(page, 'Active', 'Active', True)
    _add_int(page, 'Octave', 'Octave (Z / X)', 4, -1, 8)
    _add_int(page, 'Velocity', 'Velocity (keys 1-9)', 100, 1, 127)
    _add_toggle(page, 'Sustain', 'Sustain (Q)', False)
    _add_toggle(page, 'Sound', 'Preview sound', True)
    _add_int(page, 'Audiooffset', 'Sound sync offset (ms)', 160, 0, 500)
    _add_int(page, 'Midichannel', 'MIDI Channel', 1, 1, 16)
    p = _first(page.appendFloat('Mousesens', label='Mouse Sensitivity'))
    p.min, p.normMin, p.normMax = 0.0, 0.0, 5.0
    p.clampMin = True
    p.default = p.val = 1.0
    _first(page.appendPulse('Panic', label='Panic (Esc) - all notes off'))

    page2 = comp.appendCustomPage('Output')
    _add_toggle(page2, 'Mirrormidi', 'Send to MIDI Out port', False)
    _add_int(page2, 'Notelow', 'Lowest note channel', 0, 0, 127)
    _add_int(page2, 'Notehigh', 'Highest note channel', 127, 0, 127)
    _first(page2.appendPulse('Rebuildchans', label='Refresh channels'))

    page3 = comp.appendCustomPage('Sequencer')
    _add_toggle(page3, 'Seqplay', 'Play sequencer', False)
    _add_int(page3, 'Seqlength', 'Length (steps)', 32, 1, SEQ_MAX_STEPS)
    _add_int(page3, 'Seqbar', 'Bar shown', 1, 1, SEQ_MAX_STEPS // 16)
    _add_toggle(page3, 'Seqfollow', 'Follow playback', True)
    _add_int(page3, 'Seqlow', 'Lowest note shown', 60, 0, 127 - 11)
    p = _first(page3.appendFloat('Tempo', label='Tempo (BPM)'))
    p.min, p.max, p.normMin, p.normMax = 40, 240, 40, 240
    p.clampMin = p.clampMax = True
    p.default = p.val = 120
    _first(page3.appendPulse('Seqclear', label='Clear pattern'))


def _text(comp, name, code, x, y):
    d = comp.create(textDAT, name)
    d.text = code.strip() + '\n'
    d.nodeX, d.nodeY = x, y
    return d


def build_network(comp):
    # --- inputs -----------------------------------------------------------
    kb_cb = _text(comp, 'kb_callbacks', KEYBOARD_CALLBACKS, 0, 200)
    kb = comp.create(keyboardinDAT, 'keyboard1')
    kb.nodeX, kb.nodeY = -200, 200
    _setpar(kb, 'callbacks', kb_cb.name)

    mouse = comp.create(mouseinCHOP, 'mouse1')
    mouse.nodeX, mouse.nodeY = -200, 0
    mexec = comp.create(chopexecuteDAT, 'mouse_exec')
    mexec.text = MOUSE_EXEC.strip() + '\n'
    mexec.nodeX, mexec.nodeY = 0, 0
    _setpar(mexec, 'chops', mouse.name)
    _setpar(mexec, 'valuechange', True)
    for flag in ('offtoon', 'ontooff', 'whileon', 'whileoff'):
        _setpar(mexec, flag, False)

    # --- note engine ------------------------------------------------------
    zero = comp.create(constantCHOP, 'zero1')
    zero.nodeX, zero.nodeY = 0, -200
    event = comp.create(eventCHOP, 'event1')
    event.nodeX, event.nodeY = 200, -200
    event.inputConnectors[0].connect(zero)   # Event CHOP needs an input

    # --- outputs ----------------------------------------------------------
    chans_cb = _text(comp, 'midi_chans_callbacks', CHANNEL_SCRIPT, 200, 400)
    chans = comp.create(scriptCHOP, 'midi_chans')
    chans.nodeX, chans.nodeY = 400, 200
    _setpar(chans, 'callbacks', chans_cb.name)

    midiout = comp.create(midioutCHOP, 'midiout1')
    midiout.nodeX, midiout.nodeY = 400, 0
    _setpar(midiout, 'cookalways', True)  # see README: keep it cooking

    out = comp.create(outCHOP, 'out1')
    out.nodeX, out.nodeY = 600, 200
    out.inputConnectors[0].connect(chans)

    out_ev = comp.create(outCHOP, 'out_events')
    out_ev.nodeX, out_ev.nodeY = 600, -200
    out_ev.inputConnectors[0].connect(event)

    # --- preview synth: voices -> mix -> speakers --------------------------
    mix = comp.create(mathCHOP, 'synth_mix')
    mix.nodeX, mix.nodeY = 400, -600
    _setpar(mix, 'chopop', 'add')
    for i in range(SYNTH_VOICES):
        v = comp.create(audiooscillatorCHOP, 'voice%d' % i)
        v.nodeX, v.nodeY = 200, -400 - i * 60
        _setpar(v, 'amp', 0.0)
        v.par.frequency.expr = VOICE_FREQ_EXPR % i
        v.outputConnectors[0].connect(mix)
    speakers = comp.create(audiodeviceoutCHOP, 'synth_out')
    speakers.nodeX, speakers.nodeY = 600, -600
    speakers.inputConnectors[0].connect(mix)

    pexec = comp.create(parameterexecuteDAT, 'par_exec')
    pexec.text = PAR_EXEC.strip() + '\n'
    pexec.nodeX, pexec.nodeY = 400, 400
    _setpar(pexec, 'op', comp.path)
    _setpar(pexec, 'pars', '*')
    _setpar(pexec, 'builtin', False)
    _setpar(pexec, 'custom', True)
    _setpar(pexec, 'valuechange', True)
    _setpar(pexec, 'onpulse', True)

    chans.cook(force=True)


# ---------------------------------------------------------------------------
# On-screen GUI
# ---------------------------------------------------------------------------

LANES_H = 70                      # two automation lane rows + gaps
SEQ_H = 410 + LANES_H             # height of the sequencer area (bottom)
GUI_W, GUI_H = 860, 340 + SEQ_H
KEY_W, KEY_GAP = 80, 4
# (computer key, semitone above the octave's C, is_white)
GUI_KEYS = [('a', 0, 1), ('s', 2, 1), ('d', 4, 1), ('f', 5, 1), ('g', 7, 1),
            ('h', 9, 1), ('j', 11, 1), ('k', 12, 1), ('l', 14, 1),
            (';', 16, 1),
            ('w', 1, 0), ('e', 3, 0), ('t', 6, 0), ('y', 8, 0), ('u', 10, 0),
            ('o', 13, 0), ('p', 15, 0)]
HELP_TEXT = ('Play: A S D F G H J K L ; (white)   W E T Y U O P (black)   '
             'Z / X octave   1-9 velocity\n'
             'Q sustain   hold C + move mouse = pitch bend   '
             'hold V + move mouse = mod wheel   Esc = all notes off')

_missing = set()


def _quiet(o, name, value):
    """Like _setpar, but warns once per parameter name (GUI makes many)."""
    p = getattr(o.par, name, None)
    if p is None:
        if name not in _missing:
            _missing.add(name)
            print('  (note) panel parameter "%s" not found - skipped' % name)
        return
    try:
        p.val = value
    except Exception as e:      # e.g. a menu option named differently
        if name not in _missing:
            _missing.add(name)
            print('  (note) could not set "%s": %s' % (name, e))


def _widget(comp, name, x, y, w, h, text='', size=14, rgb=(0.24, 0.24, 0.27),
            oy=0):
    """A clickable label: Text COMP placed in panel pixels (0,0 = bottom left)."""
    t = comp.create(textCOMP, name)
    y += oy
    for par, val in (('x', x), ('y', y), ('w', w), ('h', h), ('text', text),
                     ('fontsizex', size), ('alignx', 'center'),
                     ('aligny', 'center'), ('wordwrap', True),
                     ('bgcolorr', rgb[0]), ('bgcolorg', rgb[1]),
                     ('bgcolorb', rgb[2]), ('bgalpha', 1.0),
                     ('fontcolorr', 0.95), ('fontcolorg', 0.95),
                     ('fontcolorb', 0.95)):
        _quiet(t, par, val)
    t.nodeX, t.nodeY = 900 + (x // 2), y * 2
    return t


def build_sequencer_gui(comp):
    """Bottom area: 12 x 16 window onto the pattern, two control rows above."""
    rows, steps = 12, 16                 # must match ROWS, COLS in SEQ_EXEC
    y = 326 + LANES_H
    _widget(comp, 'btn_seqdown', 10, y, 90, 34, 'Notes -oct', 13)
    _widget(comp, 'btn_sequp', 106, y, 90, 34, 'Notes +oct', 13)
    _widget(comp, 'btn_seqshorter', 210, y, 36, 34, '-', 18)
    _widget(comp, 'lbl_seqlen', 250, y, 110, 34, 'Length 16', 14,
            rgb=(0.08, 0.08, 0.1))
    _widget(comp, 'btn_seqlonger', 364, y, 36, 34, '+', 18)
    _widget(comp, 'btn_seqprev', 414, y, 36, 34, '<', 18)
    _widget(comp, 'lbl_seqbar', 454, y, 120, 34, 'Bar 1 / 1', 14,
            rgb=(0.08, 0.08, 0.1))
    _widget(comp, 'btn_seqnext', 578, y, 36, 34, '>', 18)
    _widget(comp, 'btn_seqfollow', 628, y, 120, 34, 'Follow: ON', 13)
    y = 366 + LANES_H
    _widget(comp, 'btn_seqplay', 10, y, 100, 36, 'PLAY', 16)
    _widget(comp, 'sl_tempo', 118, y, 230, 36, 'Tempo', 13)
    _widget(comp, 'sl_sync', 356, y, 230, 36, 'Sync', 13)
    _widget(comp, 'btn_seqclear', 594, y, 70, 36, 'Clear', 14)
    _widget(comp, 'btn_seqreset', 670, y, 70, 36, 'Reset', 14)
    _widget(comp, 'lbl_seqhelp', 748, y, 102, 36,
            'click or drag squares', 11,
            rgb=(0.08, 0.08, 0.1))
    cell_w, cell_h, gap, x0, y0 = 45, 22, 4, 66, 10 + LANES_H
    # automation lanes under the note grid: Mod on top, Bend at the bottom
    for i, lane in enumerate(('bend', 'mod')):
        ly = 10 + i * 34
        _widget(comp, 'btn_lane' + lane, 10, ly, 50, 30, lane.title(), 12)
        for c in range(steps):
            _widget(comp, 'lane_%s_%d' % (lane, c), x0 + c * (cell_w + gap), ly,
                    cell_w, 30, '.', 10)
    for r in range(rows):
        cy = y0 + r * (cell_h + 4)
        _widget(comp, 'seqlbl_%d' % r, 10, cy, 50, cell_h, '', 11,
                rgb=(0.08, 0.08, 0.1))
        for c in range(steps):
            _widget(comp, 'seq_%d_%d' % (r, c), x0 + c * (cell_w + gap), cy,
                    cell_w, cell_h, '', 8)
    # created last so it draws on top; width 0 = hidden until PLAY
    _widget(comp, 'playhead', x0, 10, 0, LANES_H + rows * (cell_h + 4) - 4, '', 8,
            rgb=(1.0, 1.0, 1.0))


def build_gui(comp):
    for par, val in (('w', GUI_W), ('h', GUI_H), ('bgcolorr', 0.08),
                     ('bgcolorg', 0.08), ('bgcolorb', 0.1), ('bgalpha', 1.0)):
        _quiet(comp, par, val)

    def W(*a, **k):                # controller sits above the sequencer
        return _widget(comp, *a, oy=SEQ_H, **k)

    # top row: buttons
    y = 285
    W('btn_active', 10, y, 90, 45, 'ON', 16)
    W('btn_octdown', 110, y, 50, 45, '<', 20)
    W('lbl_octave', 165, y, 110, 45, 'Octave 4', 16,
            rgb=(0.08, 0.08, 0.1))
    W('btn_octup', 280, y, 50, 45, '>', 20)
    W('btn_sustain', 340, y, 115, 45, 'Sustain (Q)', 15)
    W('btn_midi', 463, y, 130, 45, 'MIDI Out: off', 15)
    W('btn_sound', 601, y, 105, 45, 'Sound: ON', 15)
    W('btn_panic', 714, y, 136, 45, 'STOP ALL (Esc)', 15,
            rgb=(0.55, 0.15, 0.15))

    # second row: drag sliders
    y = 235
    W('sl_vel', 10, y, 275, 40, 'Velocity', 13)
    W('sl_mod', 293, y, 275, 40, 'Mod', 13)
    W('sl_bend', 576, y, 274, 40, 'Bend', 13)

    # piano: black-key row sits above the white keys, in the gaps
    for letter, semi, white in GUI_KEYS:
        name = 'key_' + ('semicolon' if letter == ';' else letter)
        if white:
            i = [k for k in GUI_KEYS if k[2]].index((letter, semi, white))
            x, y, w, h = 10 + i * (KEY_W + KEY_GAP), 60, KEY_W, 85
        else:
            # centre the black key on the gap after the white key below it
            below = [k[1] for k in GUI_KEYS if k[2]].index(semi - 1)
            x = 10 + (below + 1) * (KEY_W + KEY_GAP) - 30
            y, w, h = 150, 56, 75
        k = W(name, x, y, w, h, letter.upper(), 13)
        k.store('letter', letter)
        k.store('semitone', semi)
        k.store('white', bool(white))

    W('lbl_help', 10, 6, 840, 46, HELP_TEXT, 11,
            rgb=(0.08, 0.08, 0.1))

    build_sequencer_gui(comp)

    # one Panel Execute DAT handles clicks on every widget
    panels = [c for c in comp.children if c.name.split('_')[0] in
              ('key', 'btn', 'sl', 'seq', 'lane')]
    gexec = comp.create(panelexecuteDAT, 'gui_exec')
    gexec.text = GUI_EXEC.strip() + '\n'
    gexec.nodeX, gexec.nodeY = 600, 400
    _setpar(gexec, 'panels', ' '.join(p.name for p in panels))
    _setpar(gexec, 'panelvalue', 'lselect u v')
    for flag, val in (('offtoon', True), ('ontooff', True),
                      ('valuechange', True), ('whileon', False),
                      ('whileoff', False)):
        _setpar(gexec, flag, val)

    sexec = comp.create(executeDAT, 'seq_exec')
    sexec.text = SEQ_EXEC.strip() + '\n'
    sexec.nodeX, sexec.nodeY = 600, 600
    for flag, val in (('framestart', True), ('frameend', False),
                      ('start', False), ('create', False)):
        _setpar(sexec, flag, val)
    gexec.module.update()


def _target_network():
    """Where to build: the network holding this script's Text DAT, or
    /project1 when run from the Textport."""
    try:
        here = me.parent()          # 'me' exists when run from a DAT
        if here is not None and here.path != '/':
            return here
    except NameError:
        pass
    return op('/project1') or op('/')


def build():
    net = _target_network()
    old = net.op(COMP_NAME)
    if old is not None:
        print('Replacing existing %s' % old.path)
        old.destroy()

    comp = net.create(containerCOMP, COMP_NAME)
    comp.nodeX, comp.nodeY = 0, -300
    comp.color = (0.3, 0.5, 0.9)
    comp.comment = 'Virtual MIDI controller - see README.md'

    build_parameters(comp)
    for key, val in (('held', {}), ('notes', {}), ('sustained', []),
                     ('bend', 0.0), ('mod', 0.0)):
        comp.store(key, val)
    build_network(comp)
    build_gui(comp)
    comp.viewer = True            # show the GUI right on the node
    comp.op('seq_exec').module.reset()   # starter pattern + default settings

    path = project.folder + '/' + TOX_FILE
    comp.save(path)
    print('Built %s and saved %s' % (comp.path, path))
    return comp


build()
