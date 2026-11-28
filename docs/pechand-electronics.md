# PEC HAND — electronics for the wrist variant

This document describes a first motorised control for the wrist-powered variant: one, two,
three or five servos that pull the tendons, a Seeed XIAO ESP32 board, a set of programmed grips, and
three alternative inputs. It is a
bench design. The checks recorded for it are listed in sections 7 and 8; no build for the
board, hardware run, wiring test, slicing or print is recorded here yet, and the printed pod
(section 8) is a first geometry for assumed component sizes. Nothing here is a medical device or a claim about function, safety or
comfort.

## 1. Scope and assumptions

- **Variant:** `arm_style = "wrist"`. The user has a wrist; the hand, palm and tendons are
  unchanged.
- **Goal:** move digits separately, so that the hand can take different grips, with as few
  servos as that allows. Three servos is the default; one, two and five are build options.
- **Tendon stroke:** 16.2–16.5 mm for the fingers and 8.3 mm for the thumb in the default
  hand (echoed by the model as the tendon travel required).
- **Tendon force:** not measured. It decides the servo size and must be measured on a printed
  hand before a servo is chosen (section 6).
- **Controller:** Seeed XIAO ESP32-S3 or ESP32-C3. Both have 3.3 V logic, analog inputs on
  A0–A2 and a charger for a single-cell LiPo battery on the battery pads.

## 2. Architecture

```
 input (one of three) ──> XIAO ESP32 ──signals──> servos ──> tendons
        button ───────────┘   │                      │
        1S LiPo ──────────────┴────── power ─────────┘
```

Servo layouts (`NUM_SERVOS` and `DIGIT_SERVO` in `config.h`):

| Servos | Digits per servo | What it allows | Cost |
|---|---|---|---|
| 1 | all five | Open and close only; all grips are the same | Lightest |
| 2 | thumb+index / middle+ring+little | Power grip, pinch, pinch with the other fingers tucked. No point and no hook: both need the index and the thumb to move differently | About twice the servo mass of one; the thumb+index servo needs two horn radii, because the thumb needs half the stroke |
| 3 (default) | thumb / index / middle+ring+little | Power grip, pinch, pinch with the other fingers tucked, point, hook | About three times the servo mass and peak current of one |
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
  number. Selecting a grip whose rest pose tucks some fingers moves those fingers at once.
- The closures (0.8 for the pinches, 1.0 elsewhere) are starting values. Where the thumb and
  index actually meet has to be found on the bench; the model only shows that they meet
  between pose 0.5 and 1.
- These are common grip patterns of multi-grip prosthetic hands. Whether this hand holds
  anything with them is not tested.
- Selecting grips from the muscle signal (for example by a double contraction) is not
  implemented.

## 3. The three input variants

All three are selected at build time with `INPUT_MODE` in `firmware/pechand_wrist/config.h`.

| | Button | Wrist sensor | Muscle sensor (EMG) |
|---|---|---|---|
| `INPUT_MODE` | `INPUT_BUTTON` | `INPUT_WRIST` | `INPUT_EMG` |
| Sensor | Momentary push button to ground (the same button that selects the grip) | Linear Hall sensor on a gauntlet arm with a magnet in the palm lug, or a potentiometer on the wrist axis | Surface EMG module with an envelope output (MyoWare 2.0 type) |
| Behaviour | Each short press toggles the current grip between rest and closed, or closed while held (`BUTTON_TOGGLE`) | Proportional: the current grip follows the wrist angle between two calibrated ends, with a dead band at the open end | The current grip closes while the muscle is contracted above a threshold and opens when it relaxes, or each contraction toggles it (`EMG_LATCH`) |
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

| XIAO pin | Connects to | Notes |
|---|---|---|
| `D2`, `D3`, `D4` (`D5`, `D6`) | Servo signals, in servo order: thumb, index, middle+ring+little by default (two servos use `D2`, `D3`; five use all) | 3.3 V logic; most hobby servos accept it, check the one used |
| `A0` | Wrist sensor or EMG envelope output | 0–3.3 V only |
| `D1` | Button to GND | Internal pull-up; long press selects the grip; held at power-up it starts calibration in the sensor variants |
| `A2` | Battery through a 1:2 divider (two equal resistors, 100 kΩ or more) | Optional, `BATTERY_SENSE` |
| `3V3`, `GND` | Sensor supply | Sensors only |
| `BAT+`, `BAT−` pads | 1S LiPo | The board charges it from USB |

Wiring diagrams, one per input variant (generated by `tools/electronics/wiring.py`):

![Wiring, button input](../assets/electronics/wiring-button.svg)

![Wiring, wrist-angle sensor input](../assets/electronics/wiring-wrist.svg)

![Wiring, muscle sensor input](../assets/electronics/wiring-emg.svg)

The diagrams show two servos, as in the printed pod. The optional battery-sense divider is
not drawn. They show connections only: wire gauge, connectors and layout are not specified.

Power:

- **Do not power the servos from the XIAO's 3V3 or 5V pins.** Their stall current is far above
  what the board's regulator can supply, and with several servos the peaks add up. Take servo power from the battery, directly or
  through a boost converter, and join the grounds.
- A servo rated for 4.8–6 V needs a 5 V boost converter from the single cell. A servo rated
  to run from 3.7–4.2 V can be fed from the cell directly, which saves the converter.
- Put a capacitor of a few hundred µF across the servo supply, close to the servo, and expect
  the board to reset (brown-out) if the supply sags when the servo stalls.
- Use a battery with its own protection circuit, a main switch and a fuse or resettable fuse
  sized for the servos in the positive lead, and a second switch in the servo branch (see
  Charging in section 8).

## 5. Bill of materials

Masses are approximate catalogue figures, to be replaced by weighed values.

| Item | Qty | Approx. mass | Notes |
|---|---|---|---|
| Seeed XIAO ESP32-S3 or ESP32-C3 | 1 | 3 g | |
| Servo | 1, 2, 3 or 5 | 9–20 g each for one or two tendons; 13–60 g for a servo pulling three or five | Size depends on the measured tendon force (section 6) |
| 1S LiPo, 400–600 mAh, protected | 1 | 9–13 g | Capacity to be set from measured current |
| 5 V boost converter, 2 A or more | 0–1 | 2–4 g | Only if the servo needs 5 V |
| Push button | 1 | <1 g | Used by all variants (grip selection, control or calibration) |
| Linear Hall sensor and 5 mm magnet | 1 | 1 g | Wrist variant |
| EMG module with electrodes | 1 | 8–15 g | EMG variant |
| Capacitor 470 µF, two switches, fuse, wire | – | 6 g | |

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

`firmware/pechand_wrist/pechand_wrist.ino` with `config.h`, for the Arduino ESP32 core 3.x.

- 100 Hz loop; every servo moves towards its target at a limited speed (`SERVO_SPEED`).
- Each servo's travel is limited to its own `SERVO_OPEN_US`..`SERVO_CLOSED_US`. These must be
  set on the bench, starting narrow, so that no servo is driven against a finger stop.
- With fewer than five servos a servo follows the first digit assigned to it.
- The sensor is low-pass filtered; calibration extremes are stored in flash.
- Optional low-battery behaviour: the hand opens and stays open.
- The state is printed over USB five times a second for tuning.

Checked so far: the source passes a syntax check for the three input modes and for one,
two, three and five servos against stub headers on a PC, and a simulated run on the PC (fake
clock and button) gave the expected pulse widths for grip selection, toggling and the
`power`, `pinch` and `point` grips with three servos. No build with the ESP32 board package and no run on hardware is recorded here.

## 8. Printed pod and assembly

`drive = "servo"` in `openscad/pechand.scad` (wrist variant only) replaces the tensioner block
of the gauntlet by a covered pod. This is a first geometry: it passes the export, mesh and
interference checks; no other check is recorded. The servos, the board and the
battery in the images are plain blocks of the assumed sizes; they are drawn for
illustration and are never exported.

![Servo pod on the gauntlet, closed](../assets/electronics/assembly-step4.png)

| Part | Qty | What it is |
|---|---|---|
| `servo_tray` | 1 | Base of the pod. Its floor follows the crown of the gauntlet and its outside is a rounded superelliptical form that runs out into the shell at both ends. Inside: a seat and a cradle for each servo (lying on its side on the centre line, shaft sideways), low fences for the battery and the board, two nut traps under the servo seats |
| `servo_cover` | 1 | Upper half of the pod, split from the base on a flat plane through the servo shafts. Two screws in the ends; slots for the tendons at the distal end; opening for the USB plug at the proximal end |
| `servo_drum` | 1 per servo | Stepped drum on the servo horn: the large step takes finger tendons, the small step the thumb tendon. The radii are computed from the tendon strokes and `servo_sweep` (7.9 mm and 4.0 mm for 120° at the defaults) |
| `gauntlet` | 1 | Without the tensioner block, with two 3.4 mm holes for the pod screws |

The pod is 104 × 61 mm and rises 27 mm above the crown at the defaults (base 42 cm³, cover
24 cm³). The two servos sit in tandem with their drums on opposite sides, so the two groups
of tendons run forward on either side without crossing. The battery stands on edge beside
the distal servo and the board on edge beside the proximal servo.

Parameters (Customizer section 12): `servo_count` (1 or 2), `servo_body`, `servo_tab`,
`servo_shaft_x`, `servo_tab_holes`, `servo_sweep`, `board_size`, `battery_size`,
`servo_tray_offset`, `servo_fit`, and `servo_step` (which assembly step the assembled view
shows). The servo and battery sizes are assumptions for a 9 g micro servo and a 35 × 20 × 6 mm
cell of about 500 mAh: **measure the parts you have and set these before printing.** The
model stops with a message if the pod does not fit the gauntlet or a component does not fit
under the cover.

Tendon assignment: with two servos, thumb and index go to the distal servo (small and large
step) and middle, ring and little share the large step of the proximal servo. With one servo,
the four fingers share the large step and the thumb takes the small one. Three and five
servos are supported by the firmware but have no printed pod.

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

### Assembly

Wire and test the circuit on the bench first (section 4): flash the button variant with
`NUM_SERVOS` and `DIGIT_SERVO` set for the servos fitted (two servos: `{0, 0, 1, 1, 1}`), and
let each servo go to its open position before fitting a drum.

**Step 1 — base.** Press the two M3 nuts into the traps in the servo seats. Fix the base to
the gauntlet with the two M3 × 10 screws from inside the gauntlet, heads under the liner.

![Step 1: base on the gauntlet](../assets/electronics/assembly-step0.png)

**Step 2 — servos.** Lay each servo on its seat with the tabs against the cradle: the distal
servo with its shaft to the thumb side, the proximal one to the other side, both shafts
towards the hand. Fix each with its own two screws through the tabs into the pilot holes.
The servos cover the nuts.

![Step 2: servos](../assets/electronics/assembly-step1.png)

**Step 3 — drums and tendons.** Fit a single-arm horn in the recess of each drum and fix it
with the horn screw. With the servo at its open position, push the drum on the shaft with
the knot holes on top. Lead each tendon over the top of its drum step, through the hole in
the flange, and knot it with the digit open and the line just taut. There is no screw
adjuster in this drive: tension is set by the knot and by `SERVO_OPEN_US`.

![Step 3: drums and tendons](../assets/electronics/assembly-step2.png)

**Step 4 — board and battery.** Stand the board between its fences beside the proximal servo,
USB socket towards the elbow, and the battery between its fences beside the distal servo;
hold both with foam tape. Route the wires over the cradles, clear of the drums and the
tendons. The switch, fuse and capacitor have no seats: tie them into the wiring inside the
pod or leave the switch outside.

![Step 4: board and battery](../assets/electronics/assembly-step3.png)

**Step 5 — cover.** Lay the tendons in the two slots at the distal end, close the cover and
fix it with the two M3 × 8 screws. With the hand unloaded, raise `SERVO_CLOSED_US` in small
steps until each digit just closes. Stop if a servo hums against a stop.

![Step 5: cover](../assets/electronics/assembly-step4.png)

![Exploded view](../assets/electronics/assembly-exploded.png)

### Charging

The XIAO board has a charger for a single-cell LiPo on its battery pads, fed from its USB-C
socket, and the pod has an opening for the plug at its proximal end, so the battery is
charged in place through the USB cable.

- The servo supply (the boost converter, where one is used) hangs on the same battery line
  as the board's battery pads. That is a normal arrangement, but a load on the cell while it
  charges takes part of the charge current and can keep the charger from ever finishing.
  The wiring of section 4 therefore has two switches: the main switch, which must be on to
  charge, and a servo switch in front of the boost converter, which must be off while
  charging so that the converter and the servos draw nothing.
- Never connect the output of the boost converter to the board's 5V pin: with the USB cable
  plugged in, two 5 V sources would feed each other.
- The board's charge current is small and fixed by the board (check the datasheet of the
  XIAO variant used); a 500 mAh cell takes hours. Do not fit a cell that cannot accept that
  current, and do not charge an unprotected cell.
- Charge with the device taken off, on a non-flammable surface, and never while it is worn:
  section 9 on LiPo cells and on skin contact during charging applies.
- The opening is not sealed. Water and dust can enter there and through the tendon slots.

Still not designed:

- any seal, and a snap or hinge for the cover: it is held by two screws;
- the differential between middle, ring and little, and any screw adjustment of tendon length;
- the tendon path past the wrist axis: the wrist still pulls the tendons as in the
  body-powered device, so wrist movement and the servos act on the same lines;
- pods for three or five servos, and seats for the switch, fuse, capacitor and boost converter;
- the sensor mounts: button, Hall sensor and magnet, electrode cable exit.

Known weak points of this geometry: each servo is held by two small screws in printed pilot
holes, the drum relies on the fit of an assumed horn shape, three tendons share one groove,
the pod adds about 66 cm³ of plastic to the gauntlet, the wires share the cavity with moving
drums and tendons, and the cover screws cut their own thread in printed holes.

## 9. Limitations and safety

- There is no force, current or position feedback from the hand. The firmware cannot detect
  that the hand is blocked or that something is trapped; the servo will keep pushing to its
  commanded position and may overheat or strip its gears.
- There is no mechanical release. If the electronics stop with the hand closed, the hand
  stays closed until the tendons are slackened by hand. A release has to be designed before
  any use on a person.
- A toggling input (button toggle, EMG latch) can close the hand on an accidental trigger, and
  a grip change moves fingers when the new grip's rest pose differs.
- EMG signals vary with skin, sweat, electrode position and fatigue. Thresholds found on the
  bench are not valid for a user.
- LiPo cells can burn if shorted, crushed or overcharged. The battery needs protection,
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
