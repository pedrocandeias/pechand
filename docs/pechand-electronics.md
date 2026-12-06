<!-- pechand-version: 0.61.0 (2026-12-06) -->
# PEC HAND — electronics for the wrist variant

This document describes a first motorised control for the wrist-powered variant: two servos
(one is a build option) that pull the tendons, one electronics board with an ATtiny3224
microcontroller, a USB serial chip, a charger module and a 5 V boost
(`electronics/kicad/pechand-board`), a set of programmed grips, and three alternative inputs.
It is a bench design. The digital checks recorded for it (firmware builds and simulation, ERC
and DRC of the board, export, mesh and interference of the pod) are listed in sections 7 and 8;
physical status (boards made, hardware runs, prints) is the author's to record. The printed
pod (section 8) is a first geometry for assumed component sizes. Nothing here is a medical device or a claim about function, safety or
comfort.

A Seeed XIAO ESP32 alternative, hand-wired or on its own board
(`electronics/kicad/pechand-board-xiao`), is described in
[`pechand-electronics-xiao.md`](pechand-electronics-xiao.md).

## Files to download

| What | File | Notes |
|---|---|---|
| Printable parts of the wrist variant with the servo pod (default sizes, right hand) | [`pechand-0.56.0-stl-wrist-servo.zip`](https://github.com/pedrocandeias/pechand/releases/download/v0.56.0/pechand-0.56.0-stl-wrist-servo.zip) | 33 parts: hand, `gauntlet`, `servo_tray`, `servo_cover`, `servo_drum` and the pins; electronics not included |
| The model, for other sizes, a left hand or one servo | [`openscad/pechand.scad`](../openscad/pechand.scad) | Export with `drive = "servo"` (section 8) |
| Electronics board, files for a PCB maker | [`pechand-0.52.0-board-pcb-maker.zip`](https://github.com/pedrocandeias/pechand/releases/download/v0.52.0/pechand-0.52.0-board-pcb-maker.zip) | Gerbers, drill files, BOM and position file from [`fab/`](../electronics/kicad/pechand-board/fab) |
| Electronics board, files for milling | [`pechand-0.52.0-board-milling.zip`](https://github.com/pedrocandeias/pechand/releases/download/v0.52.0/pechand-0.52.0-board-milling.zip) | Copper, outline and engraving as Gerber and SVG, drill file, from [`mill/`](../electronics/kicad/pechand-board/mill) |
| Electronics board, KiCad project | [`electronics/kicad/pechand-board/`](../electronics/kicad/pechand-board) | Schematic, board, rule sets, project libraries |
| Firmware | [`firmware/pechand_wrist/`](../firmware/pechand_wrist) | Arduino sketch and `config.h` (section 7) |

The release files are those of 0.52.0; the model and the KiCad project in the repository may be
newer.

## 1. Scope and assumptions

- **Variant:** `arm_style = "wrist"`. The user has a wrist; the hand, palm and tendons are
  unchanged.
- **Goal:** move digits separately, so that the hand can take different grips, with as few
  servos as that allows. Two servos is the default: it is what the printed pod (section 8),
  the electronics board and `config.h` are set up for. One servo is a build option of the
  firmware and the pod; the board has connectors for two.
- **Tendon stroke:** 16.2–16.5 mm for the fingers and 8.3 mm for the thumb in the default
  hand (echoed by the model as the tendon travel required).
- **Tendon force:** not measured. It decides the servo size and must be measured on a printed
  hand before a servo is chosen (section 6).
- **Controller:** the electronics board (sections 4 and 8) with an ATtiny3224 that runs from
  the cell (3.0–4.2 V) and a CH340N USB serial chip, made for the printed pod.

## 2. Architecture

```
 input (one of three) ──> ATtiny3224 ──signals──> servos ──> tendons
        button ───────────┘   │                      │
        18650 cell ───────────┴────── power ─────────┘
```

Servo layouts (`NUM_SERVOS` and `DIGIT_SERVO` in `config.h`):

| Servos | Digits per servo | What it allows | Cost |
|---|---|---|---|
| 1 | all five | Open and close only; all grips are the same | Lightest |
| 2 (default) | thumb+index / middle+ring+little | Power grip, pinch, pinch with the other fingers tucked. No point and no hook: both need the index and the thumb to move differently | About twice the servo mass of one; the thumb+index servo needs two horn radii, because the thumb needs half the stroke |
| 3 | thumb / index / middle+ring+little | Power grip, pinch, pinch with the other fingers tucked, point, hook | About three times the servo mass and peak current of one |
| 5 | one each | The above plus grips in which the middle finger differs from ring and little (tripod) | Heaviest; five servos have to fit on the gauntlet |

The board drives one or two servos (timer TCA0 has two outputs on its pins). The three- and
five-servo rows are firmware layouts for a controller with more servo outputs
([`pechand-electronics-xiao.md`](pechand-electronics-xiao.md)); no pod is modelled for them.

- With three servos, the servo for middle, ring and little should pull its three tendons
  through a small differential bar, so that the three fingers adapt to an object. That bar is
  not designed.
- The thumb only flexes; its opposition is fixed at print time. Grips that need the thumb to
  move sideways (a lateral or key grip) are not possible with this hand.
- **The wrist:** in the body-powered device, wrist flexion pulls the tendons. With motors the
  tendon paths must pass close to the wrist axis (or the wrist must be fixed), otherwise wrist
  movement and the servos act on the same tendons. This change to the gauntlet is not designed.

### Programmed grips

Each grip is a row of the `GRIPS` table in `config.h`: the closure of each digit (0 open,
1 closed) at rest and with the grip closed. The input moves the hand between the two.

| Grip | At rest | Closed | Servos needed |
|---|---|---|---|
| `power` | all open | all digits closed | 1 |
| `pinch` | all open | thumb and index meet, others stay open | 2 |
| `pinch-t` | middle, ring, little tucked | thumb and index meet | 2 |
| `point` | all open | thumb, middle, ring, little closed; index stays out | 3 |
| `hook` | all open | four fingers closed, thumb stays out | 3 |
| `tripod` | ring, little tucked | thumb, index and middle meet | 5 |

- **One button** does everything. What a press does in the button variant is set by
  `BUTTON_MODE` in `config.h`: `BUTTON_MODE_PROPORTIONAL` (default), `BUTTON_MODE_TOGGLE` or
  `BUTTON_MODE_HOLD`. The gestures (all times in `config.h`, starting values for the bench):

  | Gesture | Length | Proportional (default) | Toggle | Hold |
  |---|---|---|---|---|
  | Tap | shorter than `PRESS_MIN_MS` (250 ms) | Counted, nothing on its own | as proportional | as proportional |
  | 2 taps | each starting within `DOUBLE_TAP_MS` (400 ms) of the last | Lock or unlock the button | as proportional | as proportional |
  | 3 taps | as 2 taps | Blink the battery charge (section 7) | as proportional | as proportional |
  | Short press | `PRESS_MIN_MS` to `HOLD_START_MS` (450 ms) | Hand not at rest: open fully. Hand at rest and still: next grip | Toggle rest / closed | Closed while held |
  | Press | `HOLD_START_MS` to `LONG_PRESS_MS` (700 ms) | Close while held (below) | Toggle rest / closed | Closed while held |
  | Hold | from `HOLD_START_MS` until released | Close at `HOLD_CLOSE_RATE` (0.67 of the grip's travel per second, a full close in about 1.5 s) while held; on release the hand stays where it is; a later hold closes further | Next grip at `LONG_PRESS_MS`, only with the hand at rest | Closed while held (no grip change: the hand is already closing when `LONG_PRESS_MS` is reached) |

- **Why the proportional mode moves grip selection.** Holding the button is its closing
  gesture, so a long press cannot also mean "next grip". A short press means "open"; with the
  hand already open there is nothing to open, so the same short press selects the next grip.
  It does so only when the hand is fully open and the servos have stopped, so a second short
  press while the hand is still opening does not change the grip. Nothing moves before a press
  has lasted `HOLD_START_MS` or been released, so a short press never starts to close the hand
  first. The hand stops within the debounce time (`DEBOUNCE_MS`, 30 ms) of the release, and
  `HOLD_CLOSE_RATE` may not exceed `SERVO_SPEED` (the firmware checks it), so the servos keep
  up with the level.
- In the toggle mode and in the sensor variants a **long press** selects the next grip, and
  only while the hand is at rest; in the hold mode the hand is closing by then, so that mode
  keeps the first grip. In every mode grips that need more servos than are
  fitted are skipped, and an optional LED blinks the grip number.
- **Against accidental presses:**
  - a press only counts once it has lasted `PRESS_MIN_MS`; a shorter tap does nothing on its
    own, so a brief knock does not operate the hand;
  - two taps in a row **lock** the button, and two more unlock it. While locked, presses,
    holds and long presses do nothing; the LED stays on and blinks three times when the button
    is pressed. In the sensor variants the sensor still operates the hand and the lock only
    stops grip changes;
  - the cover has a guard ring round the button, which is pressed through a printed cap
    (`button_cap`); the rim stands `button_recess` (1.5 mm) above the cap, so a flat surface
    (table, door, leg) cannot press it; a fingertip can (section 8). Selecting a grip whose
    rest pose tucks some fingers moves those fingers at once.
- LED feedback: the grip number after a grip change, one blink when a press opens the hand
  (proportional) or operates it (toggle), steady on while locked, three blinks for a press
  while locked.
- The closures (0.8 for the pinches, 1.0 elsewhere) are starting values. Since 0.60.0 the
  default thumb of `openscad/pechand.scad` is not set for pinch; since 0.61.0 it forms an open
  ring with the little finger and does not reach the index (pads 24 mm apart at their closest), so `pinch` and `pinch-t` close the thumb
  and index without meeting; they need a thumb set for pinch (for example the 0.59 values,
  listed in `docs/pechand-reference.md`, section 1).
- These are common grip patterns of multi-grip prosthetic hands. Whether this hand holds
  anything with them is a bench-test item.
- Selecting grips from the muscle signal (for example by a double contraction) is not
  implemented.

## 3. The three input variants

All three are selected at build time with `INPUT_MODE` in `firmware/pechand_wrist/config.h`.

| | Button | Wrist sensor | Muscle sensor (EMG) |
|---|---|---|---|
| `INPUT_MODE` | `INPUT_BUTTON` | `INPUT_WRIST` | `INPUT_EMG` |
| Sensor | Momentary push button to ground (the same button that selects the grip) | Linear Hall sensor on a gauntlet arm with a magnet in the palm lug, or a potentiometer on the wrist axis | Surface EMG module with an envelope output (MyoWare 2.0 type) |
| Behaviour | By default the current grip closes by degrees while the button is held and stays where it is released; a short press opens it (`BUTTON_MODE`; toggle and closed-while-held modes also built in); two taps lock the button | Proportional: the current grip follows the wrist angle between two calibrated ends, with a dead band at the open end | The current grip closes while the muscle is contracted above a threshold and opens when it relaxes, or each contraction toggles it (`EMG_LATCH`) |
| Calibration | None | Hold the button at power-up, move the wrist through its range for 6 s | Hold the button at power-up, relax and contract firmly a few times for 6 s |
| Extra mass | Lowest | Low | Highest (module, electrodes, cable) |
| Main unknowns | Where the button sits and what presses it | Sensor placement and magnet distance; whether the wrist range gives a usable signal | Electrode site, skin contact, signal drift and crosstalk; needs the most testing |

Notes:

- The wrist-sensor variant is a force amplifier: the user moves the wrist as before and the
  servo does the pulling. It only makes sense once the tendons no longer cross the wrist at a
  lever arm.
- EMG control from one site is on/off. Proportional or two-site control is not implemented.
- The muscle sensor and the Hall sensor run from the board's VDD, that is the cell voltage
  (3.0–4.2 V), and are read against it: they must accept that range and give an output
  proportional to their supply (section 4). Check the datasheet of the part actually bought.

## 4. Connections

Everything plugs into the electronics board; nothing is soldered between modules except the
two modules on short leads. The board, its layout and its programming are described in
section 8.

![Electronics board: what plugs into each connector](../assets/electronics/board-connections.svg)

The diagram is generated by `tools/electronics/board_diagram.py` (`python3
tools/electronics/board_diagram.py assets/electronics`) from the connector places of the KiCad
layout. It shows connections only: lead lengths and gauges are in section 8 (System
integration).

| Connector | Pins (lower headers: proximal to distal) | What plugs in |
|---|---|---|
| J1, servo 1 (3-pin, upper edge) | signal, servo supply, GND (signal nearest the upper edge) | The distal servo, by its own plug |
| J2, servo 2 (3-pin, upper edge) | as J1 | The proximal servo, by its own plug |
| J3, cell (2-pin) | CELL−, CELL+ | The 18650 cell's leads. CELL− is the cell's negative before the charger module's protection switch, not ground |
| J5, button (2-pin) | BUTTON, GND | The 6 × 6 mm push button in the cover |
| J6, sensor (3-pin) | GND, SEN, VDD | The Hall sensor (wrist variant) or the EMG module (muscle variant); unused with the button input. Also VDD and GND for the UPDI programmer |
| J4, main switch (2-pin) | SW_IN, VBAT | The slide switch in the cover: it closes the supply behind the charger module and the fuse |
| J7, USB-C breakout | VBUS, GND, D+, D− | The device's one USB-C port. Wrist pod: a vertical-mount breakout in the port on top of the cover, joined by four leads of about 80 mm (D+ and D− twisted together); shoulder variant: on foam tape at the proximal end of the board, four short leads |
| U2, charger module | IN+, IN−, two OUT−, OUT+, B+, B− | TP4056-type module on the inner face, joined by seven short leads; its own USB-C is not used |
| D1, status LED | – | On the board; shows through the light hole in the pod wall |
| TP1, UPDI | – | Test pad for the UPDI programmer (bootloader and recovery) |

ATtiny3224 pins (`config.h`):

| ATtiny3224 pin | Connects to | Notes |
|---|---|---|
| `PB0` (pin 9), `PB1` (pin 8) | Servo 1 (J1), servo 2 (J2) | Timer TCA0 outputs WO0/WO1: 50 Hz pulses made in hardware; logic level = cell voltage |
| `PA4` (pin 2) | Sensor signal (J6), through 1 kΩ | Read against VDD: the sensor must run from VDD and give an output proportional to it |
| `PA5` (pin 3) | Button (J5) to GND | Internal pull-up |
| `PA6`, `PA7` (pins 4, 5) | Status LED through 1 kΩ (anode side, cathode side held low) | Grip number, presses, lock, battery |
| `PB2`, `PB3` (pins 7, 6) | CH340N RXD and TXD, each through 4.7 kΩ | USART0 default pins: upload and serial monitor |
| `PA0` (pin 10) | Test pad TP1 | UPDI: bootloader and recovery |
| `VDD` (pin 1) | Cell after fuse, switch, 1 Ω and 10 µF | The cell voltage is read here (internal VDD/10 channel) |

Power:

- The servos never take their supply from the logic side. One 0 Ω part chooses their supply:
  JP1 feeds them from the cell directly (servos rated to run from 3.7–4.2 V), JP2 through the
  MT3608 5 V boost on the board (servos rated 4.8–6 V). Never fit both.
- The servo signal swings to the cell voltage (3.0–4.2 V). Check that the servo used accepts
  it, in particular with JP2, where the servo runs from 5 V.
- The 470 µF capacitor C1 across the servo supply is on the board. Expect the ATtiny to reset
  (brown-out at 2.6 V) if the cell sags when a servo stalls.
- Use a protected cell or rely on the charger module's protection. The fuse F1 (resettable,
  hold about 2 A) is on the board, and the main switch is behind the charger module, so it cuts
  the controller and the servo supply together and the cell charges with the switch off (see
  Charging and System integration in section 8).

The board's schematic, exported from the KiCad project (one A3 sheet, `kicad-cli sch export
svg`; open the file and zoom in to read it):

![Electronics board, schematic](../assets/electronics/board-schematic.svg)

## 5. Bill of materials

**Board parts** (`electronics/kicad/pechand-board/fab/pechand-board-bom.csv`, with the
position file for assembly). Single-sided PCB, 121.5 × 21 × 1.6 mm (`pcb_size`), FR-1/FR-2
milled (files in `mill/`) or from a PCB maker (Gerber and drill files in `fab/`); about 7 g with
its parts.

| Ref | Part | Package | Notes |
|---|---|---|---|
| U1 | ATtiny3224-SSU | SOIC-14 | With Optiboot burned in once over UPDI |
| U4 | CH340N | SOP-8 | USB serial, 5 V from USB |
| U3, L1, D2, C2, C3, R6, R7 | MT3608; 4.7 µH 6 × 6 mm shielded inductor (saturation 3 A or more); SS34 diode; 2 × 22 µF 16 V X5R; 73.2 kΩ and 10 kΩ 1 % | SOT-23-6; SRN6045; SMA; 1206; 0805 | 5 V boost, only for servos rated 4.8–6 V (with JP2) |
| JP1 or JP2 | 0 Ω link | 1206 | Fit one: JP1 servos from the cell, JP2 servos from the boost |
| F1 | Resettable fuse, hold about 2 A, 6 V or more | 1206 | |
| C1 | 470 µF 6.3 V polymer | 7343 | Across the servo supply |
| C4, C6, C7 | 100 nF | 0805 | |
| C5 | 10 µF 10 V X5R | 1206 | ATtiny supply, after R2 |
| R2 | 1 Ω | 1206 | ATtiny supply filter |
| R3, R5 | 4.7 kΩ | 1206 | Serial lines between the CH340N and the ATtiny |
| R4 | 1 kΩ | 1206 | Sensor input |
| R1, D1 | 1 kΩ; LED | 0805; 1206 | Status LED |
| J1, J2, J6 | Right-angle 2.54 mm pin header, 3-pin, SMD | – | Servos (upper edge), sensor (lower edge) |
| J3, J4, J5 | Right-angle 2.54 mm pin header, 2-pin, SMD | – | Cell, main switch, button (lower edge) |
| J7, U2 | USB-C breakout; charger module | – | Purchased modules, on leads (below) |

**Purchased modules and parts.** Masses are approximate catalogue figures, to be replaced by
weighed values.

| Item | Qty | Approx. mass | Notes |
|---|---|---|---|
| Wrist pod: vertical-mount USB-C breakout (receptacle facing up) with VBUS, GND, D+, D− and 5.1 kΩ pull-downs on CC1 and CC2 | 1 | 2 g | Sized for the SparkFun BOB-23055 (listed as 20.32 × 11.43 × 11.70 mm; `usb_vert_size`, receptacle assumed centred): measure the one used. Whether that board carries the CC resistors is not stated in its listing: if it does not, fit two 5.1 kΩ resistors from CC1 and CC2 to GND at the breakout. The Adafruit 5993 has them but, at 30.5 × 15.2 mm, does not fit the tower. Four leads of about 80 mm to J7 |
| Shoulder variant: USB-C receptacle breakout with VBUS, GND, D+, D− pads (5.1 kΩ CC resistors on it) | 1 | 1 g | About 10 × 12 mm assumed (`usb_breakout_size`): measure it; joined by four short leads |
| Single-cell lithium charger module, TP4056 type, USB-C, about 1 A, with protection | 1 | 2 g | Charge current to suit the cell; on the inner face of the board, joined by seven short leads; its own USB-C is not used |
| Servo | 2 (or 1) | 9–20 g each for one or two tendons; 13–60 g for a servo pulling three or five | Size depends on the measured tendon force (section 6) |
| 18650 lithium-ion cell with tags or leads | 1 | 45–50 g | Capacity and current rating to be set from measured current |
| Push button, 6 × 6 mm tactile switch, about 7 mm total height (`button_height`) | 1 | <1 g | Used by all variants (grip selection, control or calibration) |
| Slide switch (SS12D00 type) | 1 | 1 g | Main switch, in the cover, connected to J4 by a lead |
| Linear Hall sensor and 5 mm magnet | 1 | 1 g | Wrist variant; must run from 3.0–4.2 V |
| EMG module with electrodes | 1 | 8–15 g | EMG variant; must run from 3.0–4.2 V |
| 2.54 mm crimp housings and contacts: three 2-pin, one 3-pin | 1 set | 1 g | For the cell, button, switch and sensor leads; the servos keep their own plugs |
| Silicone wire 0.14–0.25 mm² | – | 2 g | Leads from cell, switch, button and sensor to the board; short leads for the two modules |
| UPDI programmer (any USB serial adapter with a 4.7 kΩ resistor or a small Schottky diode, "SerialUPDI") | 1 | – | Once, to burn the bootloader; not part of the device |

## 6. Sizing the servo

Each servo's torque is the total force of the tendons it pulls times the radius at which the tendons leave
the servo horn or spool. For a 16.5 mm stroke over about 120° of horn travel the radius is
about 10 mm.

Measure the force first: on a printed, assembled hand, pull the five tendons together with a
spring scale (or hang weights) until the hand is closed around a typical object, and record
the peak.

| Assumed force per tendon | Total | Torque at 10 mm | Servo class |
|---|---|---|---|
| 5 N, one tendon (thumb or index servo) | 5 N | 0.05 N·m (0.5 kg·cm) | micro, about 9 g |
| 10 N, one tendon | 10 N | 0.1 N·m (1 kg·cm) | micro, about 9–13 g |
| 5 N, three tendons | 15 N | 0.15 N·m (1.5 kg·cm) | micro, about 9–13 g |
| 10 N, three tendons | 30 N | 0.3 N·m (3 kg·cm) | metal gears, about 13–20 g |
| 5 N, five tendons (one-servo layout) | 25 N | 0.25 N·m (2.5 kg·cm) | metal gears, about 13–20 g |
| 10 N, five tendons | 50 N | 0.5 N·m (5 kg·cm) | about 40–60 g |

The two forces are assumptions for illustration, not measurements. A spool smaller than
10 mm lowers the torque but needs more than 120° of rotation. The thumb needs about half
the stroke of a finger, so its horn can be about half as long.

## 7. Firmware

`firmware/pechand_wrist/pechand_wrist.ino` with `config.h`.

- **Build for the board:** megaTinyCore 2.6 or newer, board "ATtiny3224/1624/824/424
  w/Optiboot", 10 MHz internal clock, brown-out 2.6 V, bootloader on the default serial pins,
  entered by software reset only (the full FQBN is in `config.h`). Servo pulses come from timer
  TCA0 in hardware; the calibration is stored in EEPROM; the cell voltage is read as VDD.
  Bootloader, uploads and recovery: section 8, The electronics board.
- The same sketch also builds for a Seeed XIAO ESP32
  ([`pechand-electronics-xiao.md`](pechand-electronics-xiao.md)).

Behaviour:

- 100 Hz loop; every servo moves towards its target at a limited speed (`SERVO_SPEED`).
- Each servo's travel is limited to its own `SERVO_OPEN_US`..`SERVO_CLOSED_US`. These must be
  set on the bench, starting narrow, so that no servo is driven against a finger stop.
- With fewer servos than digits a servo follows the first digit assigned to it. `HAND_LEFT` 1
  swaps the two servos' digits for a left hand (the pod is not mirrored, section 8).
- The sensor is low-pass filtered; the calibration extremes are stored.
- Button: the three modes (`BUTTON_MODE`), minimum press time, lock by two taps and LED
  feedback, as described in section 2. Taps are acted on only once the tap window
  (`DOUBLE_TAP_MS`) has passed: one tap does nothing, two lock or unlock the button, three
  blink the battery charge.
- **Battery readout:** three taps → after a short pause the LED blinks the
  charge in tens of percent, slowly enough to count (10 blinks = 100 %, at least one above the
  cut-off). It works whether the button is locked or not and never moves the hand. The charge
  comes from the voltage through a piecewise-linear table in `config.h`
  (`BATTERY_CURVE_MV`/`_PCT`), an **assumed curve to be checked against the cell used**. The
  voltage is averaged and sampled only while the servos are still.
- **Low battery:** below `BATTERY_WARN_MV` (3.5 V) the LED gives two short blinks every 4 s and
  the hand keeps working; below `BATTERY_CUT_MV` (3.3 V) the hand goes to rest and stays there
  until it is switched off, the LED blinking fast.
- The state is printed over the serial port five times a second (whole numbers only).

Checks recorded (digital only):

- Built with arduino-cli 1.2.0 for the ATtiny3224 (megaTinyCore 2.6.11): 8,962 / 9,277 / 9,349
  bytes of flash and 235 / 227 / 232 bytes of static RAM for the button (proportional mode) /
  wrist / EMG variants; 8,748 bytes and 228 bytes in the toggle mode, 8,764 and 227 in the hold
  mode; no warnings with all warnings on; `HAND_LEFT` 0 and 1 both build. Also built without
  warnings for the XIAO ESP32-S3 and ESP32-C3 (Arduino ESP32 core 3.2.0).
- A simulation on a PC of the proportional button mode (the sketch compiled for the XIAO
  build against stub headers, fake clock and button) passed 19 cases: closing while held from
  450 ms, the level kept on release, closing further, full close, opening by a short press,
  next grip by a short press only with the hand open and still, no grip change on a long
  press, the lock (holds and presses ignored) and three taps without motion; three toggle-mode
  cases (press closes, press opens, long press selects the grip) also passed.
- An earlier simulation of the same kind (before `BUTTON_MODE`) passed 23 cases: single, double and triple taps, the readout at 4.2, 4.0, 3.8, 3.55
  and 3.35 V (10, 8, 5, 1, 1 blinks, servo outputs unchanged), the readout while locked, taps
  too far apart, a press after taps, press, long press, warning and cut-off levels, and the
  upload reset on avrdude's sync bytes.

## 8. Printed pod and assembly

`drive = "servo"` in `openscad/pechand.scad` (wrist variant only) replaces the tensioner block
of the gauntlet by a covered pod. This is a first geometry: it passes the export, mesh and
interference checks for right and left hands, the three inputs and one servo; no other check is
recorded. Its USB-C port is on top of the cover (below, "The USB-C port: one-handed use"). The servos, the electronics board with its
modules and connectors (at their places in the KiCad layout), the cell and the fasteners in the
images are simple shapes of the assumed sizes; they are drawn for illustration and are never exported.

In the shoulder variant (`arm_style = "shoulder"`, since 0.51.0) the electronics move to the
closed upper arm. The ATtiny board, the 18650 cell, the USB-C breakout, the button and the main
switch sit in the `gauntlet` shell under a flat medial lid, `upper_cover`. The board stands in a
groove and two slot posts on the lid, copper side to the back wall, with the same connectors and
servo plugs as in the wrist pod; the LED shows through a light hole. The USB-C socket is reached
through one opening in the posterior half of the proximal end wall (a right-angle plug is
assumed). The button (with its guard ring) and the main switch are on the anterior wall. The
forearm keeps only the servo tray, the two servos and their drums; the servo leads cross the
elbow in a flexible sleeve on the posterior side, anchored on each shell. The sleeve and the
wire routes inside the shells are drawn as aids only (`docs/pechand-variants.md`, section 8).

![Servo pod, closed](../assets/electronics/assembly-closed-a.png)

| Part | Qty | What it is |
|---|---|---|
| `servo_tray` | 1 | Base of the pod. Its floor follows the crown of the gauntlet and its outside is a rounded superelliptical form that runs out into the shell at both ends. Inside: a seat and a cradle for each servo (lying on its side, shaft sideways), two saddles for the cell, two rails up to the split plane under the ends of the USB-C breakout's board, grooves in both end walls and a shallow groove along the floor for the electronics board, a recess and a closed pocket for the charger module, a 2.4 mm light hole over the status LED, two nut traps under the servo seats |
| `servo_cover` | 1 | Upper half of the pod, split from the base on a flat plane through the servo shafts and the axis of the cell. Two screws in the ends; two slots for the tendons at the distal end, over the tendon comb; the USB-C port on top near the proximal end, in a tower under the roof that holds the vertical breakout (the charger module's own USB-C stays behind the proximal end wall); the upper half of the board grooves; a rib over each servo, notched for the wires, and two over the cell; seats for the button and the main switch under the roof; the button's seat holds the switch under a 0.8 mm ledge with a hole for its actuator, above it a round chamber for the flange of the button cap, which sits in the bore of a guard ring on the roof |
| `button_cap` | 1 | Printed cap over the button: an 11.4 mm disc in the 12 mm bore of the guard ring (0.3 mm radial gap per side, `button_cap_gap`), its top 0.5 mm above the roof (`button_cap_proud`) and following the roof's outer face, with a 0.5 mm chamfer; a 14 mm flange under the roof that keeps it from coming out (`button_cap_lip`, 1 mm per side); a 4.2 mm pocket in its underside that sits over the actuator. It moves 0.5 mm (`button_cap_travel`) before its flange lands on the ledge, against an assumed switch travel of 0.25 mm (`button_travel`) plus a 0.1 mm gap at rest |
| `tendon_comb` | 1 | Printed comb in the distal nose: one slot per tendon (1.2 mm wide, open at the top), at the height where the tendon leaves its drum step and in the order the tendons have at the palm; its plate lies in a recess in the base under the split plane and the distal cover screw passes through it. The tendons are laid in from above; the cover's slots close over it. Its slots follow the drums, so it differs between a right and a left hand |
| `servo_drum` | 1 per servo | Stepped drum on the servo horn: one step takes the finger tendons, the other the thumb tendon. The radii are computed from the tendon strokes and `servo_sweep` (7.9 mm and 8.9 mm for 120° at the defaults; since 0.61.0 the thumb needs the longer stroke, so its step is the larger one and sets the pod's height) |
| `gauntlet` | 1 | Without the tensioner block, with two 3.4 mm holes for the pod screws |

![Button cap: the pod top before and after, outside view and section (design study)](../assets/previews/pechand-button-cap.png)

The pod is 149.5 × 82 mm and rises 28.7 mm above the crown at the defaults (base 76 cm³,
cover 47 cm³; 26.5 mm high before the 0.61.0 thumb): the cavity is as long as the 121.5 mm board needs (its ends 2 mm into the end
walls), and its height is set by the drums as before. The extra length is on both sides of
the two servo rows. It is centred on the gauntlet and up to about 5 mm wider than the
gauntlet on each side (6 mm at most is allowed). That is why it sits further from the wrist
than before (`servo_tray_offset` 46 mm instead of 30 mm), where the gauntlet is wider: with two
servos 36 mm would do, with one servo (wider drum) it needs 46 mm. With `drive = "servo"` the
gauntlet is lengthened automatically to carry the pod (one more limb section, the size of the
last one, at 187.5 mm; the servo gauntlet is 195.5 mm long); the body-powered gauntlet is
unchanged. The two servos sit in tandem, off the centre line towards the board's side, with
their drums on opposite sides, so the two groups of tendons run forward on either side without
crossing. The cell lies along the pod on the other side, past the proximal drum; the
electronics board stands on edge along the board's side, outside the distal drum, over the
whole length of the cavity.

### The USB-C port: one-handed use

The user has one hand; the other is the prosthesis. The port must be found, plugged and
unplugged with that one hand, both with the device worn (for example for the serial monitor)
and with it taken off and lying on a table, dorsal side up, for charging (below, Charging).
A USB-C plug needs a push and a pull of the order of 5–20 N (a typical connector rating;
assumed, not measured here), so the question is what takes that force when the hand is busy
with the plug. Options compared (geometric reasoning only, nothing here was tried):

| Option | Worn: plugging with the other hand | Off, on a table | Cable direction, snag risk | Pod height | Board |
|---|---|---|---|---|---|
| (a) End-on opening in the proximal nose, with a local flat face | The push runs along the forearm towards the hand and is taken by the gauntlet on the limb; reachable near the elbow | The push is horizontal: the device slides away unless it is held or braced against a wall; with one hand that is the hand holding the plug | Along the forearm towards the elbow; low | No change | No change (the breakout stays on the board) |
| (b) Opening on top of the cover, plug going in vertically (chosen) | The push is into the forearm, which rests on the lap or a table: one hand is enough. The port is on the centre line, so it is in the same place for both hands | The push presses the device onto the table: nothing has to be held. To unplug, the fingers can pull the plug while the thumb presses on the cover beside the port | Straight up, about 30–40 mm of plug and strain relief above the pod: the highest snag risk while worn, which is meant for short sessions (serial monitor); a right-angle plug lowers it | No change at the defaults: the breakout stands in a tower under the existing roof; the roof is raised only if the receptacle and lead-in would not fit (`pod_zt`, for drums smaller than the default) | Breakout moved off the board onto four leads; the board and its J7 pads are unchanged |
| (c) Opening in a side wall | The push is across the forearm: the arm must be braced against the body or a table edge | The push is horizontal: slides as in (a), unless the device lies on its side, where the rounded pod rolls | Sideways from the forearm, against the trunk or clothing: high | No change, but the pod gets wider (the breakout must turn across the board) | Breakout turned; the pod is not mirrored, so the opening is on the thumb side of a right hand and the little-finger side of a left hand |
| (d) Magnetic USB-C adapter left in the port | The cable snaps on without a push and breaks away under a pull, which protects the port | Same, and nothing has to be held | Depends on where the port is; the breakaway lowers the harm of a snag | The adapter's tip stands a few millimetres out of the opening | No change; but many such adapters carry charge only or do not pass the CC lines, so data (uploads, serial monitor) and the C-to-C power detection depend on the adapter; the tip and its magnet stay exposed and pick up debris |

**Chosen: (b), the port on top.** It is the only option where one hand can plug and unplug
without holding the device, both worn and on the table, and it costs no pod height at the
defaults. Option (d) can be added to it by the user (a magnetic tip that passes data and CC);
it is not designed for.

Off-the-shelf parts that turn the receptacle up, from their listings (sizes not measured
here): vertical-mount USB-C breakouts such as the SparkFun BOB-23055 (20.32 × 11.43 ×
11.70 mm, VBUS, GND, CC1, CC2, D+, D−, shield on a 0.1 in header) and the Adafruit 5993
(30.5 × 15.2 × 11.1 mm, 5.1 kΩ CC resistors, four mounting holes); or a short right-angle
USB-C adapter plugged into the existing breakout, whose sizes vary by maker and which would
hang on the breakout's receptacle as a lever, so the plug's forces would go into its
solder joints. The model uses a vertical-mount breakout of the SparkFun size (`usb_vert_size`).

How it is held: the breakout's board lies on the split plane on two rails of the base, one
under each end, and the cover closes over it. A tower under the roof of the cover has a pocket
for the board, whose two ends (`usb_rim` = 2 mm each) the tower's rims hold from above, room
between the rims for the receptacle and the small parts, and above it the port: as large as
the plug's overmold (`usb_plug_size`, 12.35 × 6.5 mm assumed, plus 0.4 mm per side) down to
the receptacle's mouth, so the overmold can reach the mouth, with a 45° lead-in at the top
(`usb_lead` = 2 mm deep, 2 mm wider per side) that guides the plug in by feel. At the defaults
the mouth is 3.5 mm under the top of the cover. Pushing the plug in loads the rails, pulling it
out loads the rims, and neither goes through the solder joints of the receptacle or the
leads. The four leads leave under the breakout's board between the rails and run across the
base, past the charger module and over the board's upper edge to J7. The port is near the
proximal end, on the centre line, about 48 mm from the button, so the two are not confused by
touch; the tower sits between the muscle-sensor exit and the cell and the proximal servo,
which the model checks.

**One pod for both hands.** With `side = "left"` the hand and gauntlet are mirrored but the pod
is not: tray, cover, drums, board and cell are the same parts as for a right hand, so the same
board fits. On a left hand the board's side is the side away from the thumb, so the tendons
change drums: thumb and index go to the proximal drum and middle, ring and little to the
distal drum (on the board's side), and the tendons still do not cross. Set `HAND_LEFT 1` in
`config.h` to match (servo 1, plug J1, is always the distal servo).

### The electronics board

One board carries all the electronics, so that the servos, the cell, the button, the main
switch and a sensor plug into it and nothing is soldered between modules. KiCad project:
`electronics/kicad/pechand-board` (schematic, board, two design-rule sets, fabrication and
milling outputs; made by `tools/electronics/board.py` and checked by
`tools/electronics/board_outputs.sh`). What plugs into each connector is in section 4.

| Copper face | Inner face |
|---|---|
| ![Electronics board, copper face](../assets/electronics/board-front.png) | ![Electronics board, inner face](../assets/electronics/board-back.png) |

- **Outline:** 121.5 × 21 × 1.6 mm (`pcb_size`), standing on edge in the pod, copper face
  outwards. Its two ends sit in grooves in the end walls of the base and the cover and its lower
  edge in a shallow groove along the floor; no screws.
- **Single-sided**, so that it can be milled on a CNC from FR-1 or FR-2 in a makerspace
  (0.4 mm clearance, 0.6 mm signal and 1.5 mm supply tracks, 0.8–1.2 mm drills, no copper within
  1.5 mm of the ends) as well as ordered from a PCB maker: one copper layer, no vias and no
  crossing links (one 0 Ω part, JP1 or JP2, chooses the servo supply). Parts no finer than SOIC
  and 0805/1206.
- **Outer (copper) face**, proximal to distal: the four holes of J7 for the USB-C breakout's
  leads (in the wrist pod the breakout sits in the port of the cover; in the shoulder variant it
  lies on this face on foam tape), the status LED below them, the CH340N, the ATtiny3224, the two servo headers along
  the upper edge with the servo plugs lying on the board and pointing distally, the upright
  headers along the lower edge (cell, button, sensor, main switch: plugs pointing up, leads
  leaving over the upper edge), and the 5 V boost converter at the distal end. Parts on this
  face stand up to `pcb_side_h[0]` = 6 mm (in the shoulder variant the breakout's receptacle,
  `usb_breakout_size`, assumed 5.8 mm).
- **Inner face** (towards the servos): the TP4056-type charger module at the proximal end,
  between the proximal end wall and the proximal servo, joined by seven short leads to holes in
  the board (IN+, IN−, two OUT−, OUT+, B+, B−). Up to `pcb_side_h[1]` = 5 mm. Its own USB-C is
  not used and sits in a closed pocket behind the end wall.
- **Connectors** (u from the proximal end): servo 1 (J1) at 36 mm and servo 2 (J2) at 55.4 mm,
  their own plugs; cell (J3, 2-pin) at 75.2 mm, button (J5, 2-pin) at 81.7 mm, sensor (J6,
  3-pin, [GND, SEN, VDD] proximal to distal) at 89.6 mm and main switch (J4, 2-pin) at 97.4 mm,
  with 2.54 mm crimp housings. The model checks that the plugs clear the wall and leave 3 mm for
  the leads under the roof.
- **One USB port.** The breakout's VBUS feeds the charger module's IN+ and the CH340N (5 V
  mode); its data lines go to the CH340N. Ground is common through the module (IN− = OUT−).
  Between the 5 V CH340N and the ATtiny, which runs from the cell, both serial lines have a
  4.7 kΩ resistor; with USB unplugged they also keep the ATtiny from feeding the CH340N.
- **Supply:** cell → charger module (B+/B−) → OUT+ → fuse → main switch (J4) → the servo supply
  (directly, JP1, for servos that run from the cell; or through the MT3608 5 V boost, JP2, for
  4.8–6 V servos; never both) and, through 1 Ω and 10 µF, the ATtiny (VDD). CELL− is the cell's
  negative before the module's protection switch; it is not ground.
- **Sensor supply:** the sensor runs from VDD, that is the cell voltage (3.0–4.2 V), and is
  read against VDD. It must accept that range and give an output proportional to its supply,
  for example a linear Hall sensor rated from 2.7 V or a MyoWare 2.0-class EMG module (rated from
  about 2.3 V). Check the module used.
- **Status LED** (front face, 6.0 mm from the proximal end, 3.2 mm above the lower edge) shows
  through the light hole in the side wall: grip number, accepted press, lock, battery readout
  and the low-battery signals (section 7).
- **One board for both hands**, because the pod is not mirrored (above).

**Programming.**

- *Once, bootloader:* with a UPDI programmer (any USB serial adapter with a 4.7 kΩ resistor or
  a small Schottky diode between TX and RX, "SerialUPDI") on test pad TP1 (UPDI) and VDD/GND of
  J6, select the board of section 7 and "Burn Bootloader". The cell must be connected and the
  main switch on, because the ATtiny runs from the cell.
- *Uploads:* through the pod's USB-C port, with the main switch on: the sketch sees avrdude
  start and resets into the bootloader. The same port carries the serial monitor.
- *Recovery:* a sketch that no longer answers on the serial port is replaced over UPDI as
  above ("Upload Using Programmer").

Checks recorded for the board (digital only): KiCad 10 electrical rules check with no message;
design-rule checks with the milling rule set and with a PCB maker's rule set, each with no
violation, no unconnected pad and schematic parity; fabrication and milling files exported.

### Battery

The battery is one 18650 lithium-ion cell (3.6–3.7 V nominal, 4.2 V charged; about 18.5 mm
in diameter and 65 mm long, up to about 70 mm with a protection board or tags), in place of
the small pouch cell of the first pod. Reasons: it can supply the peak current of two stalled
servos through a boost converter, and it holds several times the charge. Costs: about 45–50 g
against about 10 g (catalogue figures), and a pod 19 mm wider.

- `battery_size` is the length and diameter the pod is cut for: 70 × 18.6 mm by default.
  **Measure the cell and set it.** A shorter cell needs a spacer at one end.
- Use a cell with factory-welded tags or leads, or a holder's contacts. Do not solder to the
  bare ends of a cell.
- The cell needs protection against over-discharge, over-charge and short circuit: either a
  protected cell or a charger module that includes protection. The fuse stays.
- A separate charger module is assumed: a single-cell lithium charger of about 1 A with a USB-C socket (`charger_size`,
  28 × 17.5 × 4.8 mm by default, the size of the common TP4056-type modules). Its charge
  current must not exceed what the cell's datasheet allows.

### Input variants

`servo_input` says which of the three inputs the pod is built for. The pod is otherwise the
same.

| `servo_input` | In the pod | Outside the pod |
|---|---|---|
| `button` (default) | A 6 × 6 mm tactile switch under the roof of the cover, between the servos, pressed through the printed `button_cap` in the bore of a guard ring (`button_guard_d`, rim `button_recess` above the cap; the switch height `button_height`, 7 mm, its round 3.5 mm actuator and its travel `button_travel` are assumed) | – |
| `wrist` | The same button (grip selection, calibration) and a 4 mm cable exit at the distal end, on the split plane | Linear Hall sensor on the gauntlet near the wrist, magnet on the palm |
| `emg` | The same button and a 4 mm cable exit at the proximal end | Muscle sensor module and electrodes on the limb, proximal of the gauntlet |

| Button | Wrist-angle sensor | Muscle sensor |
|---|---|---|
| ![Button input](../assets/electronics/input-button.png) | ![Wrist sensor input](../assets/electronics/input-wrist.png) | ![Muscle sensor input](../assets/electronics/input-emg.png) |
| | ![Pod with distal cable exit](../assets/electronics/pod-wrist-closed-a.png) | ![Pod with proximal cable exit](../assets/electronics/pod-emg-closed-b.png) |

The sensor, the magnet, the electrodes and the cable in these images are blocks at an
indicative place. Their mounts are not designed: the model has only the cable exit. Each
sensor plugs into J6 (section 4).

Parameters (Customizer section 12): `servo_input`, `servo_count` (1 or 2), `servo_body`,
`servo_tab`, `servo_shaft_x`, `servo_tab_holes`, `servo_sweep`, `battery_size`,
`charger_size`, `pcb_size`, `pcb_side_h`, `usb_breakout_size` (shoulder variant), `usb_vert_size`, `usb_plug_size`, `usb_lead`, `switch_size`, `button_height`, `button_recess`,
`button_guard_d`, `button_travel`, `button_cap_gap`, `button_cap_proud`, `button_cap_lip`, `button_cap_travel`, `servo_tray_offset`, `servo_fit`, and `servo_step` (which assembly step the
assembled view shows). The servo, cell and charger sizes are assumptions: **measure the parts
you have and set these before printing.** The model stops with a message if the pod does not
fit the gauntlet, a component does not fit under the cover, or the electronics board or the
parts on it do not fit the pod.

Tendon assignment: with two servos on a right hand, thumb and index go to the distal servo
(small and large step) and middle, ring and little share the large step of the proximal servo;
on a left hand it is the other way round (above). With one servo,
the four fingers share the large step and the thumb takes the small one. Tendons that share
the large step lie side by side in it (the groove is as wide as three or four lines) and
each has its own knot hole in the flange. Three and five servos are supported by the firmware
but need a controller with more servo outputs and have no printed pod.

Export and print:

```bash
OPENSCAD=/path/to/openscad tests/export_parts.sh exports-servo -D 'drive="servo"'
```

`servo_tray` prints upside down on the split plane and `servo_cover` on the split plane, both
with supports inside; `servo_drum` prints on the face that meets the horn; `tendon_comb` prints on its plate without support; `button_cap` prints
on the underside of its flange without support (the pocket's 4.2 mm ceiling is bridged). PETG assumed. No
slicer check is recorded.

Purchased for the pod, besides section 5: two M3 × 10 low-head screws and two M3 nuts (pod
to gauntlet), two M3 × 8 screws (cover, self-tapping into 2.7 mm printed holes), the screws
and single-arm horn supplied with each servo, thin double-sided foam tape.

### What holds each part

| Part | Held by |
|---|---|
| Base on the gauntlet | Two M3 screws from inside the gauntlet into nuts trapped under the servo seats |
| Servo | Its seat and cradle, its own two screws through the tabs into pilot holes in the cradle, and a rib of the cover over its body |
| Drum | The servo's horn in the recess of the drum and the horn screw through the drum |
| Tendon | A knot behind its hole in the drum flange; its slot in the tendon comb and the drum groove guide it |
| Tendon comb | Its plate in the recess of the base, under the cover; the distal cover screw passes through it |
| Cell | Two saddles in the base, the end walls of the cavity, and two ribs of the cover |
| Electronics board | Its two ends in grooves in the end walls of the base and the cover, its lower edge in a groove along the floor; the roof of the cover is a few millimetres above its upper edge |
| Main switch | Its seat under the roof of the cover, lever through a slot; glue behind it (no clip is modelled) |
| Wires | The notch in each servo rib of the cover, over the servo bodies |
| Button | Its seat under the roof of the cover, its top against the underside of the ledge; glue or foam behind it (no clip is modelled) |
| Button cap | Its flange, under the roof in the chamber of the seat; the switch below keeps it from falling in. It cannot be taken out once the switch is in |
| USB-C breakout | Its board's two ends between the two rails of the base (below) and the rims of the port tower of the cover (above); the pocket in the tower locates it |
| Cover | Two M3 screws into the ends of the base |

### System integration: where the wires run

Every lead ends in a connector on the electronics board. Everything the user touches is in two
places, all on top: the one USB-C port near the proximal end, and the button and the main switch.

![Wire routes, from above](../assets/electronics/assembly-wiring-a.png)

![Wire routes, oblique view](../assets/electronics/assembly-wiring-b.png)

In these images positive wires are violet (the tendons are red), ground black, signals
yellow, and the servos' own leads are the thick black lines. The wires are drawn by `tools/render/scene_export.scad` for
illustration; lengths and gauges below are estimates to be cut to fit.

| Place | What is there |
|---|---|
| Board's side (thumb side of a right hand), on edge, over the whole cavity | The electronics board: controller and connectors on its outer face, charger module on its inner face |
| Centre line, near the proximal end | The USB-C breakout on its two rails, receptacle up into the port of the cover; its four leads run proximally under it, across the base, past the charger module and over the board's upper edge to J7 |
| Other side | The cell, with both leads brought out at its proximal end |
| Over the servos | The wire channel: a 4 × 3.5 mm notch in each servo rib of the cover (`spine_y`, `spine_w`, `spine_h`), which holds the bundle down on the servo bodies when the cover is closed |

The tendons of the proximal drum run forward along the cell side of the pod, so **no wire
crosses that side forward of the proximal drum**. The cell leads cross along the proximal end
wall, behind the proximal servo, where there is no tendon. Every lead then runs along the
channel, over the upper edge of the board and down its outer face to its connector; the
servo leads reach the distal ends of their plugs.

**The leads.** Each has a plug at the board end, except the USB-C breakout's, which are soldered:

| # | From | To (connector on the board) | Wires | Route |
|---|---|---|---|---|
| 1 | Cell, proximal end | Cell, J3 (2-pin) | 2 | Along the proximal end wall, then the channel |
| 2 | Main switch, in the cover | Switch, J4 (2-pin) | 2 | From the cover into the channel |
| 3 | Button, in the cover | Button, J5 (2-pin) | 2 | From the cover into the channel |
| 4 | Each servo | Servo 1 (distal servo) J1, servo 2 J2 (3-pin), its own plug | own lead | Over the servo body into the channel |
| 5 | Sensor cable (wrist or muscle variant) | Sensor, J6 (3-pin: GND, SEN, VDD) | 3 | From its exit on the split plane into the channel |
| 6 | USB-C breakout, in the port | J7 (four holes, soldered: VBUS, D−, D+, GND) | 4, about 80 mm | Under the breakout towards the proximal end wall, across the base, up past the charger module and over the board's upper edge |

Inside the board, the cell goes to the charger module's `B+`/`B−`; the module's `OUT+` goes
through the fuse out to the main switch and back, then to the servo supply (directly or
through the boost converter) and through 1 Ω to the ATtiny. The main switch is therefore still
behind the charger module: it cuts the controller and the servo supply together and the cell
charges with the switch off.

The button and the switch are in the cover, so two leads tie the cover to the base. Leave
them about 60 mm long, so that the cover can be laid beside the pod while it is open; the
connectors on the board let the cover come off completely.

Not designed: clips for the switch and the button, and a strain relief for the sensor cable.

### Assembly

Assemble and test the board on the bench first: burn the bootloader over UPDI, upload the
button variant with `NUM_SERVOS` set for the servos fitted and `HAND_LEFT` for the hand (two
servos: `DIGIT_SERVO` becomes `{0, 0, 1, 1, 1}` for a right hand, `{1, 1, 0, 0, 0}` for a
left hand), and let each servo go to its open position before fitting a drum.

The images show the pod alone, without the gauntlet, from two sides. The parts added in a
step are held off their places, and an arrow shows how each goes in.

**Step 1 — base.** Use the `gauntlet` exported with `drive="servo"`: only that one has the
two 3.4 mm holes for the pod screws and no tensioner block (the holes are plain, without a
counterbore; the screw heads lie under the liner). Press the two M3 nuts into the traps in the servo seats. Fix the base to
the gauntlet with the two M3 × 10 screws from inside the gauntlet, heads under the liner.

| | |
|---|---|
| ![Step 1, nuts from above](../assets/electronics/assembly-step1a.png) | ![Step 1, screws from below](../assets/electronics/assembly-step1b.png) |

**Step 2 — servos.** Lay each servo on its seat with the tabs against the cradle: the distal
servo with its shaft to the board's side, the proximal one to the other side, both shafts
towards the hand. The servos cover the nuts. Fix each with its own two screws through the
tabs into the pilot holes.

| | |
|---|---|
| ![Step 2, servos](../assets/electronics/assembly-step2a.png) | ![Step 2, servo screws](../assets/electronics/assembly-step3a.png) |

**Step 3 — drums and tendons.** Fit a single-arm horn in the recess of each drum and fix it
with the horn screw. With the servo at its open position, push the drum on the shaft with
the knot holes on top. Put the tendon comb into its recess in the distal nose of the base and
lay each tendon into its own slot from above, in the order the tendons leave the palm (on the
thumb's side, the thumb's slot is the lower one). Lead each tendon on over the top of its drum step, through its own hole
in the flange, and knot it with the digit open and the line just taut. There is no screw
adjuster in this drive: tension is set by the knot and by `SERVO_OPEN_US`.

| | |
|---|---|
| ![Step 3, drums, thumb side](../assets/electronics/assembly-step4a.png) | ![Step 3, drums, other side](../assets/electronics/assembly-step4b.png) |

**Step 4 — electronics board, USB-C breakout and cell.** Slide the electronics board, with the
charger module already fixed and wired on, down into the grooves in the two end walls, copper
face outwards and the charger module's end towards the elbow (the status LED behind the light
hole). Lay the USB-C breakout, its four leads soldered to J7 (D+ and D− twisted), on its two
rails on the centre line near the proximal end, receptacle up, its long side across the pod;
the leads run under it towards the proximal end wall, then past the charger module and over the
board's upper edge. Lay the cell in its two saddles, leads at the proximal
end. Plug the servos (distal servo into J1) and the cell into the board and lay the leads as in
System integration above: one bundle over the servo bodies, nothing across the tendons.

| | |
|---|---|
| ![Step 4, electronics, thumb side](../assets/electronics/assembly-step5a.png) | ![Step 4, electronics, other side](../assets/electronics/assembly-step5b.png) |

**Step 5 — cover.** From inside the cover, put the button cap into the bore of the guard ring,
flange last, so that the flange lies against the roof. Push the button into its seat until its
top meets the ledge, and fix it and the main switch in their seats under the roof of the
cover (switch pins bent flat) and plug their leads into the board. Press the wire bundle into line with the
notches of the two servo ribs.
Check that each tendon is still in its slot of the comb and close the cover over the comb: the tower under its
roof drops over the USB-C breakout, whose receptacle must come up into the port (check it from
above before fixing the cover). Fix the cover with the two M3 × 8 screws. With the hand unloaded, raise `SERVO_CLOSED_US` in small steps until each
digit just closes. Stop if a servo hums against a stop.

| | |
|---|---|
| ![Step 5, cover, thumb side](../assets/electronics/assembly-step6a.png) | ![Step 5, cover, other side](../assets/electronics/assembly-step6b.png) |

![Closed pod, other side](../assets/electronics/assembly-closed-b.png)

### Charging

The pod has one USB-C socket, the breakout's, in the port on top of the cover near the proximal
end. It charges the cell (through the charger module) and carries uploads and the serial monitor
(through the CH340N).

- **With one hand.** Lay the device on the table dorsal side up (pod on top), find the port by
  feel (the lead-in round it, about 48 mm towards the elbow from the button) and push the plug
  straight down: the table takes the push. To unplug, pull the plug up while the thumb presses
  on the cover beside the port. Worn, for uploads or the serial monitor, rest the forearm on the
  lap or a table and plug in the same way; the plug then stands straight up from the forearm,
  so keep such sessions short and take the cable out before moving about (a right-angle plug
  stands lower).

- A load on the cell while it charges takes part of the charge current and can keep the
  charger from ever finishing. The main switch is behind the charger module: charge with the
  main switch off, so that the controller, the converter and the servos draw nothing.
  Uploads need the main switch on (the ATtiny runs from the cell); switch it off again for a
  full charge.
- Only one USB-C socket may be reachable. The charger module's own USB-C stays unused behind
  the proximal end wall; it can be desoldered before assembly. Never feed both at once.
- The charge current is set by the charger module (often by one resistor). Check it against
  the cell's datasheet.
- The charger module's own LEDs face the servos and are not visible; the status LED gives the
  battery charge on three taps (section 7).
- Charge with the device taken off, on a non-flammable surface, and never while it is worn:
  section 9 on lithium cells and on skin contact during charging applies.
- The port and the light hole are not sealed, and the port faces up: water and dust can
  enter there and through the tendon slots.

Still not designed:

- any seal, and a snap or hinge for the cover: it is held by two screws;
- the differential between middle, ring and little, and any screw adjustment of tendon length;
- the tendon path past the wrist axis: the wrist still pulls the tendons as in the
  body-powered device, so wrist movement and the servos act on the same lines;
- pods for three or five servos (the board has connectors for two);
- a place for the 121.5 mm board in the shoulder variant's forearm housing;
- the mounts of the Hall sensor, the magnet and the electrodes, and clips for the button and the switch.

Known weak points of this geometry: each servo is held by two small screws in printed pilot
holes, the drum relies on the fit of an assumed horn shape, three tendons share one groove, the comb's walls between slots are 1 mm thick and up to about 9 mm high,
the pod adds about 121 cm³ of plastic and a cell of about 45–50 g to the gauntlet, is about 150 mm long and overhangs it at the sides, the wires share the cavity with moving
drums and tendons, the cover screws cut their own thread in printed holes, and the USB-C breakout is held only by printed rims and rails sized from a listing (measure it), with the plug standing straight up from the forearm while it is in. Inside the
base and the cover, the servo seats and ribs are faces over open space in print orientation
and will need supports or a change of shape (not checked by the export).

## 9. Limitations and safety

- There is no force, current or position feedback from the hand. The firmware cannot detect
  that the hand is blocked or that something is trapped; the servo will keep pushing to its
  commanded position and may overheat or strip its gears.
- There is no mechanical release. If the electronics stop with the hand closed, the hand
  stays closed until the tendons are slackened by hand. A release has to be designed before
  any use on a person.
- The button (in every mode) and a toggling EMG input (`EMG_LATCH`) can close or open the hand
  on an accidental trigger, and a grip change moves fingers when the new grip's rest pose
  differs. In the proportional mode anything that keeps the button pressed (an object, a
  strap) keeps closing the hand until it is fully closed, and a short knock of more than
  `PRESS_MIN_MS` opens it or changes the grip. The guard
  ring, the minimum press time and the lock reduce accidental button presses; they do not
  stop a deliberate-looking press by an object or a finger, and their values are untuned.
- EMG signals vary with skin, sweat, electrode position and fatigue. Thresholds found on the
  bench are not valid for a user.
- Lithium cells can burn if shorted, crushed or overcharged. The battery needs protection,
  strain relief and an enclosure that keeps it away from the skin.
- Electrical contact with skin (EMG electrodes) while the device is connected to a mains
  charger or a computer is an electrical-safety question that is not addressed here.

## 10. Bench test order

1. Burn the bootloader over UPDI and upload the button variant; servos alone on the bench;
   set the pulse limits; step through the grips.
2. Measure the force of each tendon on a printed hand; choose the servos and horn radii.
3. Connect the servos to the tendons with a temporary rig; check strokes, grips and current.
4. Try the wrist sensor and the EMG module on the bench, reading the values over USB.
5. Only then print and fit the pod of section 8, and revise it from what was measured.
