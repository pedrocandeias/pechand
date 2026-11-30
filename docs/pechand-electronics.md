<!-- pechand-version: 0.50.0 (2026-11-30) -->
# PEC HAND — electronics for the wrist variant

This document describes a first motorised control for the wrist-powered variant: two servos
by default (one, three or five are build options) that pull the tendons, an electronics board
with an ATtiny3224 microcontroller and a USB serial chip (or, hand-wired, a Seeed XIAO ESP32), a
set of programmed grips, and three alternative inputs. It is a
bench design. The digital checks recorded for it (firmware builds and simulation, ERC and
DRC of the boards, export, mesh and interference of the pod) are listed in sections 7 and 8;
physical status (boards made, hardware runs, prints) is the author's to record. The printed
pod (section 8) is a first geometry for assumed component sizes. Nothing here is a medical device or a claim about function, safety or
comfort.

## 1. Scope and assumptions

- **Variant:** `arm_style = "wrist"`. The user has a wrist; the hand, palm and tendons are
  unchanged.
- **Goal:** move digits separately, so that the hand can take different grips, with as few
  servos as that allows. Two servos is the default: it is what the printed pod (section 8),
  the wiring diagrams, the KiCad schematics and `config.h` are set up for. One, three and five
  servos are firmware options; the pod is modelled for one or two servos only.
- **Tendon stroke:** 16.2–16.5 mm for the fingers and 8.3 mm for the thumb in the default
  hand (echoed by the model as the tendon travel required).
- **Tendon force:** not measured. It decides the servo size and must be measured on a printed
  hand before a servo is chosen (section 6).
- **Controller:** the electronics board of section 8 with an ATtiny3224 (runs from the cell,
  3.0–4.2 V) and a CH340N USB serial chip, made for the printed pod. A Seeed XIAO ESP32-S3 or
  ESP32-C3 (3.3 V logic) remains supported by the same firmware for hand-wired builds and for
  the earlier XIAO board (`electronics/kicad/pechand-board-xiao`).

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

- A **long press** of the button selects the next grip, and only while the hand is at rest.
  Grips that need more servos than are fitted are skipped. An optional LED blinks the grip
  number.
- **Against accidental presses** (all times in `config.h`, starting values for the bench):
  - a press only counts once it has lasted `PRESS_MIN_MS` (250 ms); a shorter tap does nothing
    on its own, so a brief knock does not operate the hand;
  - two taps in a row (the second starting within `DOUBLE_TAP_MS`, 400 ms) **lock** the button,
    and two more unlock it. While locked, presses and long presses do nothing; the LED stays on
    and blinks three times when the button is pressed. In the sensor variants the sensor still
    operates the hand and the lock only stops grip changes;
  - the cover has a guard ring round the button whose rim stands `button_recess` (1.5 mm)
    above the actuator, so a flat surface (table, door, leg) cannot press it; a fingertip can
    (section 8). Selecting a grip whose rest pose tucks some fingers moves those fingers at once.
- The closures (0.8 for the pinches, 1.0 elsewhere) are starting values. Where the thumb and
  index actually meet has to be found on the bench; the model only shows that they meet
  between pose 0.5 and 1.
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
| Behaviour | Each press of at least `PRESS_MIN_MS` toggles the current grip between rest and closed, or closed while held (`BUTTON_TOGGLE`); two taps lock the button | Proportional: the current grip follows the wrist angle between two calibrated ends, with a dead band at the open end | The current grip closes while the muscle is contracted above a threshold and opens when it relaxes, or each contraction toggles it (`EMG_LATCH`) |
| Calibration | None | Hold the button at power-up, move the wrist through its range for 6 s | Hold the button at power-up, relax and contract firmly a few times for 6 s |
| Extra mass | Lowest | Low | Highest (module, electrodes, cable) |
| Main unknowns | Where the button sits and what presses it | Sensor placement and magnet distance; whether the wrist range gives a usable signal | Electrode site, skin contact, signal drift and crosstalk; needs the most testing |

Notes:

- The wrist-sensor variant is a force amplifier: the user moves the wrist as before and the
  servo does the pulling. It only makes sense once the tendons no longer cross the wrist at a
  lever arm.
- EMG control from one site is on/off. Proportional or two-site control is not implemented.
- The muscle sensor and the Hall sensor must be types that run from 3.3 V and keep their
  output within 0–3.3 V. Check the datasheet of the part actually bought.

## 4. Wiring

On the electronics board (section 8) the connections are made by the board itself; the plugs
are listed there. Its controller pins:

| ATtiny3224 pin | Connects to | Notes |
|---|---|---|
| `PB0` (pin 9), `PB1` (pin 8) | Servo 1 (plug J1), servo 2 (plug J2) | Timer TCA0 outputs WO0/WO1: 50 Hz pulses made in hardware; logic level = cell voltage |
| `PA4` (pin 2) | Sensor signal (J6), through 1 kΩ | Read against VDD: the sensor must run from VDD and give an output proportional to it |
| `PA5` (pin 3) | Button (J5) to GND | Internal pull-up |
| `PA6`, `PA7` (pins 4, 5) | Status LED through 1 kΩ (anode side, cathode side held low) | Grip number, presses, lock, battery |
| `PB2`, `PB3` (pins 7, 6) | CH340N RXD and TXD, each through 4.7 kΩ | USART0 default pins: upload and serial monitor |
| `PA0` (pin 10) | Test pad TP1 | UPDI: bootloader and recovery |
| `VDD` (pin 1) | Cell after fuse, switch, 1 Ω and 10 µF | The cell voltage is read here (internal VDD/10 channel) |

Hand-wired XIAO builds:

| XIAO pin | Connects to | Notes |
|---|---|---|
| `D2`, `D3` (`D4`, `D5`, `D6`) | Servo signals, in servo order: thumb+index and middle+ring+little by default (three servos use `D2`–`D4`; five use all) | 3.3 V logic; most hobby servos accept it, check the one used |
| `A0` | Wrist sensor or EMG envelope output | 0–3.3 V only |
| `D7` | Button to GND | Internal pull-up; long press selects the grip; held at power-up it starts calibration in the sensor variants |
| `A1` | Battery through a 1:2 divider (two equal resistors, 100 kΩ or more) | Optional, `BATTERY_SENSE` |
| `D10` | Status LED to GND through a resistor (`PIN_LED`) | Optional: grip number, accepted press, steady while the button is locked |
| `3V3`, `GND` | Sensor supply | Sensors only |
| `BAT+`, `BAT−` pads | Battery line, behind the charger module, main switch and fuse | Supply of the board (see Charging in section 8) |

Wiring diagrams, one per input variant (generated by `tools/electronics/wiring.py`):

![Wiring, button input](../assets/electronics/wiring-button.svg)

![Wiring, wrist-angle sensor input](../assets/electronics/wiring-wrist.svg)

![Wiring, muscle sensor input](../assets/electronics/wiring-emg.svg)

KiCad schematics of the same connections, one project per input variant, are in
`electronics/kicad/` (`pechand-button`, `pechand-wrist`, `pechand-emg`; `.kicad_sch` in the
KiCad 7 file format, readable by newer versions, each with a minimal `.kicad_pro`). They are
generated by `tools/electronics/kicad.py`; change the script, not the files. The symbols are
simple blocks embedded in each schematic, nets are joined by labels, and no footprints are
assigned: they record the hand-wired XIAO connections, including the status LED on `D10` and
the battery divider on `A1`. The laid-out boards have their own KiCad projects (section 8).
Checked by re-reading the files with a separate parser (nets, overlaps); opening them in KiCad
and its electrical rules check were not run.

Pin choice: `A0`, `A1` and `A2` are the analog inputs that work on both the S3 and the C3 with
Wi-Fi on. The battery reading was on `A2` before 0.46.0, which is the same pad as `D2`, the
first servo; it is now on `A1`, and the button moved from `D1` to `D7`. `D7` (and `D6`, a servo)
are the UART pins: using them assumes that `Serial` runs over the USB port (USB CDC on boot).
`D8` and `D9` are avoided because they are boot pins on the ESP32-C3. On the C3, `A0` (GPIO2)
is also a boot pin: a sensor that holds it low at power-up could stop the board from starting,
which the board layout has to prevent (to be checked on the bench).

The wiring diagrams and the KiCad schematics above are for hand-wired XIAO builds; the board of
section 8 has its own KiCad project. The diagrams show two servos, as in the printed pod. The optional battery divider and the
status LED are not drawn in them (they are in the KiCad schematics). They show connections
only: wire gauge, connectors and layout are not specified.

Power:

- **Do not power the servos from the XIAO's 3V3 or 5V pins.** Their stall current is far above
  what the board's regulator can supply, and with several servos the peaks add up. Take servo power from the battery, directly or
  through a boost converter, and join the grounds.
- A servo rated for 4.8–6 V needs a 5 V boost converter from the single cell. A servo rated
  to run from 3.7–4.2 V can be fed from the cell directly, which saves the converter.
- Put a capacitor of a few hundred µF across the servo supply, close to the servo, and expect
  the board to reset (brown-out) if the supply sags when the servo stalls.
- Use a battery with protection, and put a main switch and a fuse or resettable fuse sized
  for the servos in the positive lead, behind the charger module. The switch then cuts the
  board and the servo supply together, and the cell charges with the switch off (see Charging
  and System integration in section 8).

## 5. Bill of materials

Masses are approximate catalogue figures, to be replaced by weighed values.

| Item | Qty | Approx. mass | Notes |
|---|---|---|---|
| Electronics board: single-sided PCB, 121.5 × 21 × 1.6 mm (`pcb_size`), FR-1/FR-2 milled or from a PCB maker | 1 | 7 g | `electronics/kicad/pechand-board` (Gerber, drill, BOM and position files in `fab/`, milling files in `mill/`) |
| ATtiny3224-SSU (SOIC-14) | 1 | <1 g | With Optiboot burned in once over UPDI |
| CH340N (SOP-8) | 1 | <1 g | USB serial, 5 V from USB |
| USB-C receptacle breakout with VBUS, GND, D+, D− pads (5.1 kΩ CC resistors on it) | 1 | 1 g | About 10 × 12 mm assumed (`usb_breakout_size`): measure it; joined by four short leads |
| Single-cell lithium charger module, TP4056 type, USB-C, about 1 A, with protection | 1 | 2 g | Charge current to suit the cell; on the inner face of the board, joined by seven short leads; its own USB-C is not used |
| Servo | 2 (1, 3 or 5) | 9–20 g each for one or two tendons; 13–60 g for a servo pulling three or five | Size depends on the measured tendon force (section 6) |
| 18650 lithium-ion cell with tags or leads | 1 | 45–50 g | Capacity and current rating to be set from measured current |
| 5 V boost: MT3608, 4.7 µH 6 × 6 mm shielded inductor (saturation 3 A or more), SS34 diode, 2 × 22 µF 1206, 73.2 kΩ and 10 kΩ 1 % | 1 set | 1 g | On the board; only for servos rated 4.8–6 V (fit JP2), otherwise JP1 and leave the boost off |
| Resettable fuse 1206 (hold about 2 A), capacitor 470 µF 6.3 V polymer (7343) | 1 each | 1 g | On the board |
| Resistors: 1 Ω, 2 × 4.7 kΩ, 1 kΩ (1206); 1 kΩ (0805); one 0 Ω link (1206, JP1 or JP2) | – | <1 g | Full list in `fab/pechand-board-bom.csv` |
| Capacitors 3 × 100 nF (0805), 10 µF (1206); LED (1206) | – | <1 g | On the board |
| Push button, 6 × 6 mm tactile switch, about 7 mm total height (`button_height`) | 1 | <1 g | Used by all variants (grip selection, control or calibration) |
| Linear Hall sensor and 5 mm magnet | 1 | 1 g | Wrist variant; must run from 3.0–4.2 V |
| EMG module with electrodes | 1 | 8–15 g | EMG variant; must run from 3.0–4.2 V |
| Slide switch (SS12D00 type) | 1 | 1 g | In the cover, connected to the board by a lead |
| Right-angle 2.54 mm pin headers, SMD: two 3-pin (servos, along the upper edge), three 2-pin (cell, button, switch) and one 3-pin (sensor) along the lower edge | 1 set | 1 g | The servos keep their own plugs |
| 2.54 mm crimp housings and contacts: three 2-pin, one 3-pin | 1 set | 1 g | For the cell, button, switch and sensor leads |
| Silicone wire 0.14–0.25 mm² | – | 2 g | Leads from cell, switch, button and sensor to the board; short leads for the two modules |
| UPDI programmer (any USB serial adapter with a 4.7 kΩ resistor or a small Schottky diode, "SerialUPDI") | 1 | – | Once, to burn the bootloader; not part of the device |

For a hand-wired build with a Seeed XIAO ESP32-S3 or -C3 instead of the board, see section 4
and the KiCad schematics there.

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

`firmware/pechand_wrist/pechand_wrist.ino` with `config.h`. One sketch builds for both
controllers; the board chosen in the Arduino IDE decides:

- **ATtiny3224** (the electronics board): megaTinyCore 2.6 or newer, board "ATtiny3224/1624/824/424
  w/Optiboot", 10 MHz internal clock, brown-out 2.6 V, bootloader on the default serial pins,
  entered by software reset only (the full FQBN is in `config.h`). Servo pulses come from timer
  TCA0 in hardware; the calibration is stored in EEPROM; the cell voltage is read as VDD.
- **Seeed XIAO ESP32-S3 or -C3** (hand-wired builds, earlier XIAO board): Arduino ESP32 core 3.x,
  LEDC servo pulses, calibration in flash. No battery input (`BATTERY_SENSE` 0).

Common to both:

- 100 Hz loop; every servo moves towards its target at a limited speed (`SERVO_SPEED`).
- Each servo's travel is limited to its own `SERVO_OPEN_US`..`SERVO_CLOSED_US`. These must be
  set on the bench, starting narrow, so that no servo is driven against a finger stop.
- With fewer than five servos a servo follows the first digit assigned to it. `HAND_LEFT` 1
  swaps the two servos' digits for a left hand (the pod is not mirrored, section 8).
- The sensor is low-pass filtered; the calibration extremes are stored.
- Button: minimum press time, lock by two taps and LED feedback, as described in section 2.
  Taps are acted on only once the tap window (`DOUBLE_TAP_MS`) has passed: one tap does
  nothing, two lock or unlock the button, three blink the battery charge.
- **Battery readout** (ATtiny board): three taps → after a short pause the LED blinks the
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

- Built with arduino-cli 1.2.0: ATtiny3224 (megaTinyCore 2.6.11) 8,854 / 9,455 / 9,527 bytes of
  flash and 227 / 226 / 231 bytes of static RAM for the button / wrist / EMG variants; XIAO-S3
  322,566 bytes and XIAO-C3 308,884 bytes (esp32 core 3.2.0); no warnings with all warnings on;
  `HAND_LEFT` 0 and 1 both build.
- A simulation on a PC (the sketch compiled against stub headers, fake clock, button and cell
  voltage) passed 23 cases: single, double and triple taps, the readout at 4.2, 4.0, 3.8, 3.55
  and 3.35 V (10, 8, 5, 1, 1 blinks, servo outputs unchanged), the readout while locked, taps
  too far apart, a press after taps, press, long press, warning and cut-off levels, and the
  upload reset on avrdude's sync bytes.

## 8. Printed pod and assembly

`drive = "servo"` in `openscad/pechand.scad` (wrist variant only) replaces the tensioner block
of the gauntlet by a covered pod. This is a first geometry: it passes the export, mesh and
interference checks for right and left hands, the three inputs and one servo; no other check is
recorded. The servos, the electronics board with its
modules and connectors (at their places in the KiCad layout), the cell and the fasteners in the
images are simple shapes of the assumed sizes; they are drawn for illustration and are never exported.

The shoulder variant (`arm_style = "shoulder"`, since 0.47.0) uses the same servos, drums,
cell, button and main switch, with the button input and the same firmware, but inside its
forearm part instead of a pod: the servos stand on a tray that closes the medial side of the
forearm, the board stands in front of them and the cell lies behind them
(`docs/pechand-variants.md`, section 8). Its housing still holds the 74 × 19 mm envelope of the earlier,
pre-layout XIAO board design (`sf_pcb_size`): the 121.5 mm ATtiny board does not fit it yet (the
housing is 107 mm long and the button and the main switch share the board's wall).

![Servo pod, closed](../assets/electronics/assembly-closed-a.png)

| Part | Qty | What it is |
|---|---|---|
| `servo_tray` | 1 | Base of the pod. Its floor follows the crown of the gauntlet and its outside is a rounded superelliptical form that runs out into the shell at both ends. Inside: a seat and a cradle for each servo (lying on its side, shaft sideways), two saddles for the cell, grooves in both end walls and a shallow groove along the floor for the electronics board, a recess and a closed pocket for the charger module, a 2.4 mm light hole over the status LED, two nut traps under the servo seats |
| `servo_cover` | 1 | Upper half of the pod, split from the base on a flat plane through the servo shafts and the axis of the cell. Two screws in the ends; slots for the tendons at the distal end; one opening at the proximal end for a USB-C plug into the board's breakout (the charger module's own USB-C stays behind the end wall); the upper half of the board grooves; a rib over each servo, notched for the wires, and two over the cell; seats for the button and the main switch under the roof, the button inside a guard ring |
| `servo_drum` | 1 per servo | Stepped drum on the servo horn: the large step takes finger tendons, the small step the thumb tendon. The radii are computed from the tendon strokes and `servo_sweep` (7.9 mm and 4.0 mm for 120° at the defaults) |
| `gauntlet` | 1 | Without the tensioner block, with two 3.4 mm holes for the pod screws |

The pod is 149.5 × 85 mm and rises 26.5 mm above the crown at the defaults (base 73 cm³,
cover 44 cm³): the cavity is as long as the 121.5 mm board needs (its ends 2 mm into the end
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
`tools/electronics/board_outputs.sh`). The earlier board for a XIAO ESP32 is kept in
`electronics/kicad/pechand-board-xiao`.

![Electronics board, copper face](../assets/electronics/board-front.png)

- **Outline:** 121.5 × 21 × 1.6 mm (`pcb_size`), standing on edge in the pod, copper face
  outwards. Its two ends sit in grooves in the end walls of the base and the cover and its lower
  edge in a shallow groove along the floor; no screws.
- **Single-sided**, so that it can be milled on a CNC from FR-1 or FR-2 in a makerspace
  (0.4 mm clearance, 0.6 mm signal and 1.5 mm supply tracks, 0.8–1.2 mm drills, no copper within
  1.5 mm of the ends) as well as ordered from a PCB maker: one copper layer, no vias and no
  crossing links (one 0 Ω part, JP1 or JP2, chooses the servo supply). Parts no finer than SOIC
  and 0805/1206.
- **Outer (copper) face**, proximal to distal: the USB-C breakout (on foam tape, joined by four
  short leads), the status LED below it, the CH340N, the ATtiny3224, the two servo headers along
  the upper edge with the servo plugs lying on the board and pointing distally, the upright
  headers along the lower edge (cell, button, sensor, main switch: plugs pointing up, leads
  leaving over the upper edge), and the 5 V boost converter at the distal end. Parts on this
  face stand up to `pcb_side_h[0]` = 6 mm (the breakout's receptacle, `usb_breakout_size`,
  assumed 5.8 mm).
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
| `button` (default) | A 6 × 6 mm tactile switch under the roof of the cover, between the servos, its actuator through a 3.8 mm hole inside a guard ring (`button_guard_d`, rim `button_recess` above the actuator; the switch height `button_height`, 7 mm, is assumed) | – |
| `wrist` | The same button (grip selection, calibration) and a 4 mm cable exit at the distal end, on the split plane | Linear Hall sensor on the gauntlet near the wrist, magnet on the palm |
| `emg` | The same button and a 4 mm cable exit at the proximal end | Muscle sensor module and electrodes on the limb, proximal of the gauntlet |

| Button | Wrist-angle sensor | Muscle sensor |
|---|---|---|
| ![Button input](../assets/electronics/input-button.png) | ![Wrist sensor input](../assets/electronics/input-wrist.png) | ![Muscle sensor input](../assets/electronics/input-emg.png) |
| | ![Pod with distal cable exit](../assets/electronics/pod-wrist-closed-a.png) | ![Pod with proximal cable exit](../assets/electronics/pod-emg-closed-b.png) |

The sensor, the magnet, the electrodes and the cable in these images are blocks at an
indicative place. Their mounts are not designed: the model has only the cable exit. The
wiring of each variant is in section 4.

Parameters (Customizer section 12): `servo_input`, `servo_count` (1 or 2), `servo_body`,
`servo_tab`, `servo_shaft_x`, `servo_tab_holes`, `servo_sweep`, `battery_size`,
`charger_size`, `pcb_size`, `pcb_side_h`, `usb_breakout_size`, `switch_size`, `button_height`, `button_recess`,
`button_guard_d`, `servo_tray_offset`, `servo_fit`, and `servo_step` (which assembly step the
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
but have no printed pod.

Export and print:

```bash
OPENSCAD=/path/to/openscad tests/export_parts.sh exports-servo -D 'drive="servo"'
```

`servo_tray` prints upside down on the split plane and `servo_cover` on the split plane, both
with supports inside; `servo_drum` prints on the face that meets the horn. PETG assumed. No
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
| Tendon | A knot behind its hole in the drum flange; the groove and the slot in the cover guide it |
| Cell | Two saddles in the base, the end walls of the cavity, and two ribs of the cover |
| Electronics board | Its two ends in grooves in the end walls of the base and the cover, its lower edge in a groove along the floor; the roof of the cover is a few millimetres above its upper edge |
| Main switch | Its seat under the roof of the cover, lever through a slot; glue behind it (no clip is modelled) |
| Wires | The notch in each servo rib of the cover, over the servo bodies |
| Button | Its seat under the roof of the cover; glue or foam behind it (no clip is modelled) |
| Cover | Two M3 screws into the ends of the base |

### System integration: where the wires run

Every lead ends in a connector on the electronics board. Everything the user touches is in two
places: the one USB-C socket at the proximal end, and the button and the main switch on top.

![Wire routes, from above](../assets/electronics/assembly-wiring-a.png)

![Wire routes, oblique view](../assets/electronics/assembly-wiring-b.png)

In these images positive wires are violet (the tendons are red), ground black, signals
yellow, and the servos' own leads are the thick black lines. The wires are drawn by `tools/render/scene_export.scad` for
illustration; lengths and gauges below are estimates to be cut to fit.

| Place | What is there |
|---|---|
| Board's side (thumb side of a right hand), on edge, over the whole cavity | The electronics board: USB-C breakout, controller and connectors on its outer face, charger module on its inner face; the USB-C socket in the opening at the proximal end |
| Other side | The cell, with both leads brought out at its proximal end |
| Over the servos | The wire channel: a 4 × 3.5 mm notch in each servo rib of the cover (`spine_y`, `spine_w`, `spine_h`), which holds the bundle down on the servo bodies when the cover is closed |

The tendons of the proximal drum run forward along the cell side of the pod, so **no wire
crosses that side forward of the proximal drum**. The cell leads cross along the proximal end
wall, behind the proximal servo, where there is no tendon. Every lead then runs along the
channel, over the upper edge of the board and down its outer face to its connector; the
servo leads reach the distal ends of their plugs.

**The leads.** Each has a plug at the board end:

| # | From | To (connector on the board) | Wires | Route |
|---|---|---|---|---|
| 1 | Cell, proximal end | Cell, J3 (2-pin) | 2 | Along the proximal end wall, then the channel |
| 2 | Main switch, in the cover | Switch, J4 (2-pin) | 2 | From the cover into the channel |
| 3 | Button, in the cover | Button, J5 (2-pin) | 2 | From the cover into the channel |
| 4 | Each servo | Servo 1 (distal servo) J1, servo 2 J2 (3-pin), its own plug | own lead | Over the servo body into the channel |
| 5 | Sensor cable (wrist or muscle variant) | Sensor, J6 (3-pin: GND, SEN, VDD) | 3 | From its exit on the split plane into the channel |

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
the knot holes on top. Lead each tendon over the top of its drum step, through its own hole
in the flange, and knot it with the digit open and the line just taut. There is no screw
adjuster in this drive: tension is set by the knot and by `SERVO_OPEN_US`.

| | |
|---|---|
| ![Step 3, drums, thumb side](../assets/electronics/assembly-step4a.png) | ![Step 3, drums, other side](../assets/electronics/assembly-step4b.png) |

**Step 4 — electronics board and cell.** Slide the electronics board, with the USB-C breakout
and the charger module already fixed and wired on, down into the grooves in the two end walls,
copper face outwards and the USB-C breakout towards the elbow (its receptacle in the opening,
the status LED behind the light hole). Lay the cell in its two saddles, leads at the proximal
end. Plug the servos (distal servo into J1) and the cell into the board and lay the leads as in
System integration above: one bundle over the servo bodies, nothing across the tendons.

| | |
|---|---|
| ![Step 4, electronics, thumb side](../assets/electronics/assembly-step5a.png) | ![Step 4, electronics, other side](../assets/electronics/assembly-step5b.png) |

**Step 5 — cover.** Fix the button and the main switch in their seats under the roof of the
cover (switch pins bent flat) and plug their leads into the board. Press the wire bundle into line with the
notches of the two servo ribs.
Lay the tendons in the two slots at the distal end, close the cover and fix it with the two
M3 × 8 screws. With the hand unloaded, raise `SERVO_CLOSED_US` in small steps until each
digit just closes. Stop if a servo hums against a stop.

| | |
|---|---|
| ![Step 5, cover, thumb side](../assets/electronics/assembly-step6a.png) | ![Step 5, cover, other side](../assets/electronics/assembly-step6b.png) |

![Closed pod, other side](../assets/electronics/assembly-closed-b.png)

### Charging

The pod has one USB-C socket, the breakout's, in its proximal end. It charges the cell
(through the charger module) and carries uploads and the serial monitor (through the CH340N).

- A load on the cell while it charges takes part of the charge current and can keep the
  charger from ever finishing. The main switch is behind the charger module: charge with the
  main switch off, so that the controller, the converter and the servos draw nothing.
  Uploads need the main switch on (the ATtiny runs from the cell); switch it off again for a
  full charge.
- Only one USB-C socket may be reachable. The charger module's own USB-C stays unused behind
  the end wall; it can be desoldered before assembly. Never feed both at once.
- The charge current is set by the charger module (often by one resistor). Check it against
  the cell's datasheet.
- The charger module's own LEDs face the servos and are not visible; the status LED gives the
  battery charge on three taps (section 7).
- Charge with the device taken off, on a non-flammable surface, and never while it is worn:
  section 9 on lithium cells and on skin contact during charging applies.
- The opening and the light hole are not sealed. Water and dust can enter there and through
  the tendon slots.

Still not designed:

- any seal, and a snap or hinge for the cover: it is held by two screws;
- the differential between middle, ring and little, and any screw adjustment of tendon length;
- the tendon path past the wrist axis: the wrist still pulls the tendons as in the
  body-powered device, so wrist movement and the servos act on the same lines;
- pods for three or five servos (the board has connectors for two);
- a place for the 121.5 mm board in the shoulder variant's forearm housing;
- the mounts of the Hall sensor, the magnet and the electrodes, and clips for the button and the switch.

Known weak points of this geometry: each servo is held by two small screws in printed pilot
holes, the drum relies on the fit of an assumed horn shape, three tendons share one groove,
the pod adds about 117 cm³ of plastic and a cell of about 45–50 g to the gauntlet, is about 150 mm long and overhangs it at the sides, the wires share the cavity with moving
drums and tendons, and the cover screws cut their own thread in printed holes. Inside the
base and the cover, the servo seats and ribs are faces over open space in print orientation
and will need supports or a change of shape (not checked by the export).

## 9. Limitations and safety

- There is no force, current or position feedback from the hand. The firmware cannot detect
  that the hand is blocked or that something is trapped; the servo will keep pushing to its
  commanded position and may overheat or strip its gears.
- There is no mechanical release. If the electronics stop with the hand closed, the hand
  stays closed until the tendons are slackened by hand. A release has to be designed before
  any use on a person.
- A toggling input (button toggle, EMG latch) can close or open the hand on an accidental
  trigger, and a grip change moves fingers when the new grip's rest pose differs. The guard
  ring, the minimum press time and the lock reduce accidental button presses; they do not
  stop a deliberate-looking press by an object or a finger, and their values are untuned.
- EMG signals vary with skin, sweat, electrode position and fatigue. Thresholds found on the
  bench are not valid for a user.
- Lithium cells can burn if shorted, crushed or overcharged. The battery needs protection,
  strain relief and an enclosure that keeps it away from the skin.
- Electrical contact with skin (EMG electrodes) while the device is connected to a mains
  charger or a computer is an electrical-safety question that is not addressed here.
- Radio (Wi-Fi, Bluetooth) is not used by the firmware.

## 10. Bench test order

1. Flash the button variant; servos alone on the bench; set the pulse limits; step through
   the grips.
2. Measure the force of each tendon on a printed hand; choose the servos and horn radii.
3. Connect the servos to the tendons with a temporary rig; check strokes, grips and current.
4. Try the wrist sensor and the EMG module on the bench, reading the values over USB.
5. Only then print and fit the pod of section 8, and revise it from what was measured.
