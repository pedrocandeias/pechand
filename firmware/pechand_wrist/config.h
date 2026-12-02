// pechand-version: 0.57.0 (2026-12-02)
// PEC HAND - wrist variant, motorised module: build configuration.
// Experimental. No hardware run is recorded yet (docs/pechand-electronics.md).
#pragma once

// ---- Controller -----------------------------------------------------------------------------
// The sketch builds for two controllers, chosen by the board selected in the Arduino IDE:
//   ATtiny3224 on the electronics board (electronics/kicad/pechand-board), megaTinyCore 2.6 or newer,
//     board "ATtiny3224/1624/824/424 w/Optiboot", FQBN
//     megaTinyCore:megaavr:atx24o:chip=3224,clocko=10internal,bodvoltage=2v6,bodmode=enabled,
//       bootloaderuart=default,resetpinopti=UPDI,entrycond=swr
//     10 MHz internal clock (the chip runs from the cell, 3.0-4.2 V); Optiboot on the default
//     USART pins, entered only by a software reset: the sketch resets into it when avrdude starts
//     an upload ("Upload" in the IDE). Burn the bootloader (and recover a sketch that no longer
//     answers) with a UPDI programmer on TP1 (UPDI) and J6 (VDD, GND).
//   Seeed XIAO ESP32-S3 or ESP32-C3 (Arduino ESP32 core 3.x), hand-wired or on the earlier
//     XIAO board (electronics/kicad/pechand-board-xiao)
#if defined(MEGATINYCORE)
#define PECHAND_TINY 1
#else
#define PECHAND_TINY 0
#endif

// version of this firmware: the newest changelog version that changed it (tools/version.py)
#define PECHAND_VERSION "0.57.0"

// ---- Input variant: choose exactly one -------------------------------------------------
#define INPUT_BUTTON 1   // push button
#define INPUT_WRIST  2   // analog wrist-angle sensor (Hall sensor and magnet, or potentiometer)
#define INPUT_EMG    3   // analog muscle sensor with envelope output (MyoWare 2.0 type)
#define INPUT_MODE   INPUT_BUTTON

// ---- Servos -----------------------------------------------------------------------------
// Digits are numbered thumb = 0, index = 1, middle = 2, ring = 3, little = 4.
// NUM_SERVOS and DIGIT_SERVO say which servo pulls which digit:
//   1 servo : all digits together (lightest; grips cannot differ)        {0, 0, 0, 0, 0}
//   2 servos: thumb+index, and middle+ring+little together (default)     {0, 0, 1, 1, 1}
//   3 servos: thumb, index, and middle+ring+little together              {0, 1, 2, 2, 2}
//   5 servos: one per digit                                              {0, 1, 2, 3, 4}
// The default matches the printed pod (servo_count = 2) and the wiring diagrams: servo 1 (plug J1)
// is the distal servo, whose drum is on the board's side of the pod.
#define NUM_SERVOS 2
// Hand: 0 = right, 1 = left. The pod is the same for both hands (it is not mirrored), so on a left
// hand thumb and index are on the proximal servo (servo 2) and the fingers on servo 1; the tendons
// do not cross. Set it to match side = "left" in the model.
#define HAND_LEFT 0
#if HAND_LEFT && NUM_SERVOS == 2
static const uint8_t DIGIT_SERVO[5] = {1, 1, 0, 0, 0};
#else
static const uint8_t DIGIT_SERVO[5] = {0, 0, 1, 1, 1};
#endif

#if PECHAND_TINY
// ATtiny3224: servo 1 on PB0, servo 2 on PB1 (outputs WO0, WO1 of timer TCA0, which makes the
// 50 Hz pulses in hardware). The board has two servo plugs; three or five servos need the XIAO.
static_assert(NUM_SERVOS <= 2, "the ATtiny board drives at most two servos (TCA0 WO0, WO1)");
#else
// Pins (Seeed XIAO ESP32-S3 or ESP32-C3), one per servo, 3.3 V logic. The XIAO board
// (electronics/kicad/pechand-board-xiao) wires servo 1 to D3 and servo 2 to D4; D1 and D2 cannot be
// routed out from under the XIAO on its single copper layer, and D5/D6 have no land on the board
// (they serve only hand-wired builds with three or five servos).
static const uint8_t SERVO_PIN[5] = {D3, D4, D5, D6, D2};
#endif
// Pulse width of each servo at the open and at the closed end of its tendon stroke. Start with
// a narrow range and widen it on the bench until the digit just opens and just closes: a servo
// must never be driven against a finger stop. The thumb needs about half the stroke of a finger:
// with one or two servos the small step of the pod's drum gives it that, so every servo uses
// the finger stroke; with three or five the thumb has its own servo and a shorter range.
static const uint16_t SERVO_OPEN_US[5]   = {1100, 1100, 1100, 1100, 1100};
#if NUM_SERVOS <= 2
static const uint16_t SERVO_CLOSED_US[5] = {1700, 1700, 1700, 1700, 1700};
#else
static const uint16_t SERVO_CLOSED_US[5] = {1400, 1700, 1700, 1700, 1700};
#endif
#define SERVO_HZ          50
#define SERVO_SPEED       1.2f   // full strokes per second (slew limit, per servo)

// ---- Grips ------------------------------------------------------------------------------
// Each grip gives the closure of every digit (0 = open, 1 = closed) at rest and when the
// grip is closed. The input moves the hand between the two. With fewer than 5 servos a servo
// follows the first digit assigned to it, so grips that need middle, ring and little to
// differ (tripod) only work with 5 servos. The servo counts assume the layouts listed above. All values are starting points to tune on the bench.
struct Grip { const char *name; float rest[5]; float closed[5]; uint8_t minServos; };
static const Grip GRIPS[] = {
  //  name       rest: T  I  M  R  L        closed: T     I     M     R     L     servos
  {"power",   {0, 0, 0, 0, 0},           {1.0f, 1.0f, 1.0f, 1.0f, 1.0f}, 1},  // all digits close
  {"pinch",   {0, 0, 0, 0, 0},           {0.8f, 0.8f, 0,    0,    0   }, 2},  // thumb and index
  {"pinch-t", {0, 0, 1.0f, 1.0f, 1.0f},  {0.8f, 0.8f, 1.0f, 1.0f, 1.0f}, 2},  // same, other fingers tucked
  {"point",   {0, 0, 0, 0, 0},           {1.0f, 0,    1.0f, 1.0f, 1.0f}, 3},  // index stays out
  {"hook",    {0, 0, 0, 0, 0},           {0,    1.0f, 1.0f, 1.0f, 1.0f}, 3},  // fingers close, thumb stays out
  {"tripod",  {0, 0, 0, 1.0f, 1.0f},     {0.8f, 0.8f, 0.8f, 1.0f, 1.0f}, 5},  // thumb, index, middle
};
#define NUM_GRIPS (sizeof(GRIPS) / sizeof(GRIPS[0]))

// ---- Other pins ---------------------------------------------------------------------------
#if PECHAND_TINY
#define PIN_SENSOR  PIN_PA4  // wrist sensor or EMG envelope, 0..VDD (the sensor runs from the cell, 3.0-4.2 V,
                             // and is read against VDD, so its output must be ratiometric)
#define PIN_BUTTON  PIN_PA5  // button to GND (internal pull-up)
#define PIN_LED     PIN_PA6  // status LED on the board: anode side (through R1)
#define PIN_LED_K   PIN_PA7  // status LED cathode, held low
#define PIN_BATTERY -1       // none: the cell is measured as VDD (internal VDDDIV10 channel)
// USART0 on its default pins: TXD PB2, RXD PB3 (to the CH340N). UPDI PA0 at TP1.
#else
#define PIN_SENSOR  A0   // wrist sensor or EMG envelope, 0..3.3 V
#define PIN_BUTTON  D7   // button to GND (internal pull-up)
#define PIN_BATTERY -1   // none: the XIAO board has no battery divider (it cannot be routed on its
                         // single copper layer); a hand-wired build may use A1 with a 1:2 divider and BATTERY_SENSE 1
// A0..A2 are the analog inputs that work on both boards with Wi-Fi on (ADC1). D7 is used as a
// plain input, which assumes that Serial runs over the USB port (USB CDC on boot), not over the
// UART on D6/D7. D8 and D9 are avoided because they are boot (strapping) pins on the ESP32-C3.
#define PIN_LED     D10  // optional LED to GND through a resistor; -1 = none (see "Button" below)
#endif

// ---- Button -------------------------------------------------------------------------------
// Against accidental presses, a press only counts once it has lasted PRESS_MIN_MS: a brief knock
// does nothing on its own. The times and the rate are starting values to be tuned on the bench.
// BUTTON_MODE sets what a press does in the button variant (INPUT_MODE = INPUT_BUTTON):
#define BUTTON_MODE_TOGGLE       1   // each press toggles the grip between rest and closed
#define BUTTON_MODE_HOLD         2   // the grip is closed while the button is held, at rest when released
#define BUTTON_MODE_PROPORTIONAL 3   // hold to close by degrees, release to stop there, short press to open
#define BUTTON_MODE       BUTTON_MODE_PROPORTIONAL
// Gestures (all modes):
//   tap    shorter than PRESS_MIN_MS        counted; each next tap must start within DOUBLE_TAP_MS
//                                           of the previous one ending. When that window has passed:
//                                             1 tap   nothing
//                                             2 taps  lock or unlock the button
//                                             3 taps  blink the battery charge (BATTERY_SENSE 1 only)
//                                           A press or long press after taps cancels them.
// Toggle and hold modes, and the sensor variants:
//   press  PRESS_MIN_MS .. LONG_PRESS_MS    button variant: operate the hand
//   long   LONG_PRESS_MS or more            select the next grip (only with the hand at rest)
// Proportional mode: holding is the closing gesture, so it cannot also select the grip. A short
// press opens the hand; a short press with the hand already open and still selects the next grip:
//   short  PRESS_MIN_MS .. HOLD_START_MS    hand not at rest: open fully (at SERVO_SPEED)
//                                           hand at rest and still: select the next grip
//   hold   HOLD_START_MS or more            close at HOLD_CLOSE_RATE while held; on release the
//                                           hand stays where it is; a later hold closes further
// Nothing moves before a press has lasted HOLD_START_MS or been released, so a short press never
// starts to close the hand first. Two short presses in a row (open, then next grip) change the grip
// only if the first one has fully opened the hand and the servos have stopped.
// While the button is locked, only taps are acted on. In the sensor variants the sensor
// still operates the hand; the lock stops grip changes.
// LED (PIN_LED): blinks the grip number; one blink when a press operates the hand (toggle mode) or
// opens it (proportional mode); steady on while the button is locked; three blinks for a press or
// long press made while locked; the battery signals are under "Battery".
#define DEBOUNCE_MS       30
#define PRESS_MIN_MS      250
#define DOUBLE_TAP_MS     400
#define LONG_PRESS_MS     700
#define HOLD_START_MS     450    // proportional mode: a press held this long starts to close the hand
#define HOLD_CLOSE_RATE   0.67f  // proportional mode: closing rate while held, grip travel per second (full close in about 1.5 s)
static_assert(BUTTON_MODE == BUTTON_MODE_TOGGLE || BUTTON_MODE == BUTTON_MODE_HOLD || BUTTON_MODE == BUTTON_MODE_PROPORTIONAL,
              "BUTTON_MODE must be BUTTON_MODE_TOGGLE, BUTTON_MODE_HOLD or BUTTON_MODE_PROPORTIONAL");
static_assert(PRESS_MIN_MS < HOLD_START_MS && HOLD_START_MS < LONG_PRESS_MS,
              "HOLD_START_MS must lie between PRESS_MIN_MS and LONG_PRESS_MS");
static_assert(HOLD_CLOSE_RATE > 0 && HOLD_CLOSE_RATE <= SERVO_SPEED,
              "HOLD_CLOSE_RATE must be positive and not above SERVO_SPEED, so that the hand stops where the button is released");

// ---- Wrist and EMG variants ------------------------------------------------------------
#define FILTER_ALPHA      0.15f  // low-pass on the sensor reading, per 10 ms sample
#define WRIST_DEADBAND    0.06f  // fraction of the calibrated range ignored at the open end
// EMG: the grip closes when the envelope rises above ON and opens when it falls below OFF
// (fractions of the calibrated range). EMG_LATCH 1: each contraction toggles the grip instead.
#define EMG_ON            0.45f
#define EMG_OFF           0.25f
#define EMG_LATCH         0
#define EMG_MIN_HOLD_MS   150    // a contraction must last this long to count

// ---- Battery ------------------------------------------------------------------------------
// The cell voltage is averaged and sampled only while the servos are still (their current makes
// the voltage sag). On the ATtiny board the chip runs from the cell through the fuse, the switch
// and a 1 ohm filter resistor, so it reads the cell as its own supply (VDD) with the ADC's
// internal VDD/10 channel; the XIAO board has no battery input.
#if PECHAND_TINY
#define BATTERY_SENSE     1
#define BATTERY_DIV_NUM   1      // not used: internal measurement
#define BATTERY_DIV_DEN   1
#else
#define BATTERY_SENSE     0      // 0 on the XIAO board: no divider (PIN_BATTERY above)
#define BATTERY_DIV_NUM   2      // hand-wired 1:2 divider
#define BATTERY_DIV_DEN   1
#endif
#define BATTERY_WARN_MV   3500   // below: two short LED blinks every few seconds, the hand keeps working
#define BATTERY_CUT_MV    3300   // below: the hand goes to rest and stays there, LED blinks fast
// Charge in percent from the resting cell voltage, piecewise linear between the points below.
// ASSUMED curve for a generic 1-cell Li-ion/LiPo: check it against the cell actually used.
static const uint16_t BATTERY_CURVE_MV[]  = {3300, 3500, 3600, 3700, 3800, 3900, 4000, 4100, 4200};
static const uint8_t  BATTERY_CURVE_PCT[] = {   0,    5,   15,   30,   50,   65,   80,   90,  100};
// Three taps blink the charge in tens of percent (10 blinks = 100 %, at least 1 above the cut-off),
// after a pause, slowly enough to count.
#define READOUT_PAUSE_MS  800
#define READOUT_ON_MS     300
#define READOUT_OFF_MS    300
static_assert(BATTERY_CUT_MV < BATTERY_WARN_MV, "BATTERY_CUT_MV must be below BATTERY_WARN_MV");
