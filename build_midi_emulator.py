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

What it builds (all inside one Base COMP named `virtual_midi`):
  keyboard1   Keyboard In DAT  - listens to every key press/release
  kb_callbacks Text DAT        - turns keys into notes, octave, velocity, sustain
  mouse1      Mouse In CHOP    - mouse position for pitch bend / mod wheel
  mouse_exec  CHOP Execute DAT - turns mouse movement into bend / mod values
  zero1       Constant CHOP    - required input for the Event CHOP
  event1      Event CHOP       - polyphonic note engine with ADSR envelopes
  midi_chans  Script CHOP      - outputs MIDI-style channels (ch1n60, ch1c1...)
  midiout1    MIDI Out CHOP    - optional mirror to a real/virtual MIDI port
  out1        Out CHOP         - the component's output (wire this anywhere)
"""

COMP_NAME = 'virtual_midi'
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
    op('midi_chans').cook(force=True)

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
    if not comp.par.Active.eval():
        return
    k = (key or '').lower()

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
    if k == 'c':
        if state and not comp.fetch('bendhold', False):
            comp.store('bendanchor', float(op('mouse1')['tx']))
            comp.store('bendhold', True)
        elif not state:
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
    scriptOp.appendChan('octave')[0] = float(comp.par.Octave.eval())
    scriptOp.appendChan('velocity')[0] = float(comp.par.Velocity.eval()) / 127.0
    return
'''

PAR_EXEC = r'''
# Parameter Execute: reacts to the buttons on the component's panel.
comp = parent()

def onPulse(par):
    if par.name == 'Panic':
        op('kb_callbacks').module.panic()
    elif par.name == 'Rebuildchans':
        op('midi_chans').cook(force=True)
    return

def onValueChange(par, prev):
    if par.name == 'Sustain' and not par.eval():
        op('kb_callbacks').module.release_sustained()
    op('midi_chans').cook(force=True)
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

    comp = net.create(baseCOMP, COMP_NAME)
    comp.nodeX, comp.nodeY = 0, -300
    comp.color = (0.3, 0.5, 0.9)
    comp.comment = 'Virtual MIDI controller - see README.md'

    build_parameters(comp)
    for key, val in (('held', {}), ('notes', {}), ('sustained', []),
                     ('bend', 0.0), ('mod', 0.0)):
        comp.store(key, val)
    build_network(comp)

    path = project.folder + '/' + TOX_FILE
    comp.save(path)
    print('Built %s and saved %s' % (comp.path, path))
    return comp


build()
