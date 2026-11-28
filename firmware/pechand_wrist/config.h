// PEC HAND - wrist variant, motorised module: build configuration.
// Experimental. No build for the board or hardware run is recorded yet (docs/pechand-electronics.md).
#pragma once

// ---- Input variant: choose exactly one -------------------------------------------------
#define INPUT_BUTTON 1   // push button
#define INPUT_WRIST  2   // analog wrist-angle sensor (Hall sensor and magnet, or potentiometer)
#define INPUT_EMG    3   // analog muscle sensor with envelope output (MyoWare 2.0 type)
#define INPUT_MODE   INPUT_BUTTON

// ---- Servos -----------------------------------------------------------------------------
// Digits are numbered thumb = 0, index = 1, middle = 2, ring = 3, little = 4.
// NUM_SERVOS and DIGIT_SERVO say which servo pulls which digit:
//   1 servo : all digits together (lightest; grips cannot differ)        {0, 0, 0, 0, 0}
//   2 servos: thumb+index, and middle+ring+little together               {0, 0, 1, 1, 1}
//   3 servos: thumb, index, and middle+ring+little together (default)    {0, 1, 2, 2, 2}
//   5 servos: one per digit                                              {0, 1, 2, 3, 4}
#define NUM_SERVOS 3
static const uint8_t DIGIT_SERVO[5] = {0, 1, 2, 2, 2};

// Pins (Seeed XIAO ESP32-S3 or ESP32-C3), one per servo, 3.3 V logic.
static const uint8_t SERVO_PIN[5] = {D2, D3, D4, D5, D6};
// Pulse width of each servo at the open and at the closed end of its tendon stroke. Start with
// a narrow range and widen it on the bench until the digit just opens and just closes: a servo
// must never be driven against a finger stop. The thumb needs about half the stroke of a finger.
static const uint16_t SERVO_OPEN_US[5]   = {1100, 1100, 1100, 1100, 1100};
static const uint16_t SERVO_CLOSED_US[5] = {1400, 1700, 1700, 1700, 1700};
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
#define PIN_SENSOR  A0   // wrist sensor or EMG envelope, 0..3.3 V
#define PIN_BUTTON  D1   // button to GND (internal pull-up)
#define PIN_BATTERY A2   // optional: battery through a 1:2 divider; set BATTERY_SENSE to 1
#define PIN_LED     -1   // optional LED that blinks the grip number; -1 = none

// ---- Button -------------------------------------------------------------------------------
// In every variant a long press selects the next grip (only while the hand is at rest).
// In the button variant a short press also operates the hand.
#define BUTTON_TOGGLE     1      // 1: each short press toggles rest/closed; 0: closed while held
#define DEBOUNCE_MS       30
#define LONG_PRESS_MS     700

// ---- Wrist and EMG variants ------------------------------------------------------------
#define FILTER_ALPHA      0.15f  // low-pass on the sensor reading, per 10 ms sample
#define WRIST_DEADBAND    0.06f  // fraction of the calibrated range ignored at the open end
// EMG: the grip closes when the envelope rises above ON and opens when it falls below OFF
// (fractions of the calibrated range). EMG_LATCH 1: each contraction toggles the grip instead.
#define EMG_ON            0.45f
#define EMG_OFF           0.25f
#define EMG_LATCH         0
#define EMG_MIN_HOLD_MS   150    // a contraction must last this long to count

// ---- Battery (optional) -----------------------------------------------------------------
#define BATTERY_SENSE     0
#define BATTERY_LOW_MV    3400   // below this the hand returns to rest and stays there
