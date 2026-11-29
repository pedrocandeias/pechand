// pechand-version: 0.48.0 (2026-11-29)
// PEC HAND - wrist variant, motorised module.
// A Seeed XIAO ESP32 (S3 or C3) drives one, three or five servos that pull the tendons, plays
// a set of programmed grips, and reads one of three inputs: a button, a wrist-angle sensor or a
// muscle (EMG) sensor. See config.h and docs/pechand-electronics.md.
//
// Experimental bench firmware. No build for the board or hardware run is recorded for it. It
// has no force or current sensing: it cannot tell that a digit is blocked. Not for use on a
// person.
//
// Requires the Arduino ESP32 core 3.x (ledcAttach API).

#include <Arduino.h>
#include <Preferences.h>
#include "config.h"

static_assert(DEBOUNCE_MS < PRESS_MIN_MS && PRESS_MIN_MS < LONG_PRESS_MS && DOUBLE_TAP_MS > DEBOUNCE_MS,
              "button times must satisfy DEBOUNCE_MS < PRESS_MIN_MS < LONG_PRESS_MS and DOUBLE_TAP_MS > DEBOUNCE_MS");

static Preferences prefs;
static const int PWM_BITS = 14;
static float servoPos[NUM_SERVOS];   // commanded position of each servo, 0 = open, 1 = closed
static float level = 0;              // input level, 0 = grip at rest, 1 = grip closed
static float filt = 0;               // filtered sensor reading, raw ADC counts
static int calLo = 0, calHi = 4095;
static bool latched = false;
static bool locked = false;          // button locked by two taps
static uint8_t grip = 0;
static uint8_t blinkLeft = 0;

static void servoWrite(uint8_t ch, float p) {
  float us = SERVO_OPEN_US[ch] + constrain(p, 0.0f, 1.0f) * ((float)SERVO_CLOSED_US[ch] - SERVO_OPEN_US[ch]);
  ledcWrite(SERVO_PIN[ch], (uint32_t)(us * SERVO_HZ * (1UL << PWM_BITS) / 1000000.0f));
}

// Target of a servo for the current grip and input level: taken from the first digit it pulls.
static float servoTarget(uint8_t ch) {
  for (uint8_t d = 0; d < 5; d++)
    if (DIGIT_SERVO[d] == ch) return GRIPS[grip].rest[d] + level * (GRIPS[grip].closed[d] - GRIPS[grip].rest[d]);
  return 0;
}

static void nextGrip() {
  do { grip = (grip + 1) % NUM_GRIPS; } while (GRIPS[grip].minServos > NUM_SERVOS);
  latched = false;
  blinkLeft = grip + 1;
  Serial.printf("grip %u: %s\n", grip, GRIPS[grip].name);
}

// Debounced button events (times in config.h, "Button"):
//   EV_PRESS   a press of PRESS_MIN_MS up to LONG_PRESS_MS, at release
//   EV_LONG    once, when a press reaches LONG_PRESS_MS
//   EV_DOUBLE  two taps shorter than PRESS_MIN_MS, the second starting within DOUBLE_TAP_MS
// A single tap gives no event.
enum { EV_NONE, EV_PRESS, EV_LONG, EV_DOUBLE };
static bool buttonHeld = false;
static uint32_t downAt = 0;          // start of the current press (edge time)
static uint8_t buttonEvent() {
  static bool last = false, longSent = false, tapPending = false;
  static uint32_t changed = 0, tapUpAt = 0;
  uint32_t now = millis();
  bool b = digitalRead(PIN_BUTTON) == LOW;
  if (b != last) { last = b; changed = now; }
  if (tapPending && !buttonHeld && !b && now - tapUpAt > DOUBLE_TAP_MS) tapPending = false;
  if (now - changed < DEBOUNCE_MS || b == buttonHeld) {
    if (buttonHeld && !longSent && now - downAt >= LONG_PRESS_MS) { longSent = true; tapPending = false; return EV_LONG; }
    return EV_NONE;
  }
  buttonHeld = b;
  if (b) {
    if (tapPending && changed - tapUpAt > DOUBLE_TAP_MS) tapPending = false;
    downAt = changed; longSent = false;
    return EV_NONE;
  }
  if (longSent) return EV_NONE;
  if (changed - downAt >= PRESS_MIN_MS) { tapPending = false; return EV_PRESS; }
  if (tapPending) { tapPending = false; return EV_DOUBLE; }
  tapPending = true; tapUpAt = changed;
  return EV_NONE;
}

// Sensor reading as a fraction of the calibrated range, 0..1.
static float sensorLevel() {
  if (calHi == calLo) return 0;
  return constrain((filt - calLo) / (float)(calHi - calLo), 0.0f, 1.0f);
}

#if INPUT_MODE != INPUT_BUTTON
// Hold the button at power-up to calibrate: for 6 s, move the wrist through its range (wrist
// variant) or relax and then contract firmly a few times (EMG variant). The extremes are stored.
static void calibrate() {
  Serial.println("calibration: 6 s");
  int lo = 4095, hi = 0;
  uint32_t t0 = millis();
  float f = analogRead(PIN_SENSOR);
  while (millis() - t0 < 6000) {
    f += FILTER_ALPHA * (analogRead(PIN_SENSOR) - f);
    lo = min(lo, (int)f);
    hi = max(hi, (int)f);
    delay(10);
  }
  if (hi - lo < 200) { Serial.println("calibration rejected: range too small"); return; }
  calLo = lo; calHi = hi;
  prefs.putInt("lo", calLo);
  prefs.putInt("hi", calHi);
  Serial.printf("calibration stored: %d..%d\n", calLo, calHi);
}
#endif

// Input level for the current grip. press is true in the loop pass where an operating press
// (EV_PRESS, button not locked) ended.
static float readLevel(bool press) {
#if INPUT_MODE == INPUT_BUTTON
  if (BUTTON_TOGGLE) {
    if (press) { latched = !latched; if (blinkLeft == 0) blinkLeft = 1; }
    return latched ? 1.0f : 0.0f;
  }
  // closed while held, once the press has lasted PRESS_MIN_MS
  return (buttonHeld && !locked && millis() - downAt >= PRESS_MIN_MS) ? 1.0f : 0.0f;

#elif INPUT_MODE == INPUT_WRIST
  // Proportional: the grip follows the wrist between the two calibrated ends.
  (void)press;
  float x = sensorLevel();
  return x <= WRIST_DEADBAND ? 0.0f : (x - WRIST_DEADBAND) / (1.0f - WRIST_DEADBAND);

#else  // INPUT_EMG
  (void)press;
  static bool active = false;
  static uint32_t since = 0;
  float x = sensorLevel();
  bool want = active ? (x > EMG_OFF) : (x > EMG_ON);
  if (want != active) {
    if (since == 0) since = millis();
    if (millis() - since >= EMG_MIN_HOLD_MS) {
      active = want;
      since = 0;
      if (EMG_LATCH && active) latched = !latched;
    }
  } else {
    since = 0;
  }
  return EMG_LATCH ? (latched ? 1.0f : 0.0f) : (active ? 1.0f : 0.0f);
#endif
}

#if BATTERY_SENSE
static bool batteryLow() {
  static float mv = 4000;
  mv += 0.02f * (2.0f * analogReadMilliVolts(PIN_BATTERY) - mv);
  return mv < BATTERY_LOW_MV;
}
#endif

// Optional LED: blinks blinkLeft times, otherwise steady on while the button is locked.
static void blinkTask(uint32_t now) {
  static uint32_t t = 0;
  static bool on = false;
  if (PIN_LED < 0) return;
  if (blinkLeft == 0 && !on) { digitalWrite(PIN_LED, locked ? HIGH : LOW); return; }
  if (now - t < 150) return;
  t = now;
  on = !on;
  digitalWrite(PIN_LED, on ? HIGH : LOW);
  if (!on) blinkLeft--;
}

void setup() {
  Serial.begin(115200);
  Serial.printf("PEC HAND firmware %s\n", PECHAND_VERSION);
  pinMode(PIN_BUTTON, INPUT_PULLUP);
  if (PIN_LED >= 0) pinMode(PIN_LED, OUTPUT);
  analogReadResolution(12);
  prefs.begin("pechand", false);
  calLo = prefs.getInt("lo", 0);
  calHi = prefs.getInt("hi", 4095);
  filt = analogRead(PIN_SENSOR);
  for (uint8_t ch = 0; ch < NUM_SERVOS; ch++) {   // start open, one servo at a time
    ledcAttach(SERVO_PIN[ch], SERVO_HZ, PWM_BITS);
    servoPos[ch] = 0;
    servoWrite(ch, 0);
    delay(150);
  }
#if INPUT_MODE != INPUT_BUTTON
  if (digitalRead(PIN_BUTTON) == LOW) calibrate();
#endif
  Serial.printf("grip %u: %s\n", grip, GRIPS[grip].name);
}

void loop() {
  static uint32_t last = 0, lastPrint = 0;
  uint32_t now = millis();
  if (now - last < 10) return;   // 100 Hz
  float dt = (now - last) / 1000.0f;
  last = now;

  filt += FILTER_ALPHA * (analogRead(PIN_SENSOR) - filt);
  uint8_t ev = buttonEvent();
  if (ev == EV_DOUBLE) {
    locked = !locked;
    blinkLeft = 0;
    Serial.println(locked ? "button locked" : "button unlocked");
  } else if (locked && (ev == EV_PRESS || ev == EV_LONG)) {
    blinkLeft = 3;                                   // tell the user the button is locked
  } else if (ev == EV_LONG && level < 0.05f) {
    nextGrip();                                      // change grip only with the hand at rest
  }
  level = readLevel(ev == EV_PRESS && !locked);
#if BATTERY_SENSE
  if (batteryLow()) { level = 0; latched = false; }
#endif

  // each servo moves towards its target at a limited speed
  float step = SERVO_SPEED * dt;
  for (uint8_t ch = 0; ch < NUM_SERVOS; ch++) {
    servoPos[ch] += constrain(servoTarget(ch) - servoPos[ch], -step, step);
    servoWrite(ch, servoPos[ch]);
  }
  blinkTask(now);

  if (now - lastPrint >= 200) {  // for bench tuning over USB
    lastPrint = now;
    Serial.printf("raw=%d sensor=%.2f grip=%s level=%.2f\n", (int)filt, sensorLevel(), GRIPS[grip].name, level);
  }
}
