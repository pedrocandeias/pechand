// pechand-version: 0.57.0 (2026-12-02)
// PEC HAND - wrist variant, motorised module.
// An ATtiny3224 (electronics board) or a Seeed XIAO ESP32 (S3 or C3) drives the servos that pull
// the tendons, plays a set of programmed grips, and reads one of three inputs: a button, a
// wrist-angle sensor or a muscle (EMG) sensor. See config.h and docs/pechand-electronics.md.
//
// Experimental bench firmware. No hardware run is recorded for it. It has no force or current
// sensing: it cannot tell that a digit is blocked. Not for use on a person.
//
// Requires megaTinyCore (ATtiny3224) or the Arduino ESP32 core 3.x (ledcAttach API).

#include <Arduino.h>
#include "config.h"
#if PECHAND_TINY
#include <EEPROM.h>
#else
#include <Preferences.h>
#endif

static_assert(DEBOUNCE_MS < PRESS_MIN_MS && PRESS_MIN_MS < LONG_PRESS_MS && DOUBLE_TAP_MS > DEBOUNCE_MS,
              "button times must satisfy DEBOUNCE_MS < PRESS_MIN_MS < LONG_PRESS_MS and DOUBLE_TAP_MS > DEBOUNCE_MS");

static_assert(BATTERY_SENSE == 0 || PECHAND_TINY || PIN_BATTERY >= 0, "BATTERY_SENSE needs PIN_BATTERY");

// ---- Controller-specific parts: servo pulses, stored calibration, battery voltage -------------
#if PECHAND_TINY
// TCA0 in 16-bit single-slope PWM, clock / 16, period 20 ms: WO0 = PB0, WO1 = PB1, WO2 = PB2.
// millis() runs on TCB1 (the core's default), so TCA0 is free; analogWrite() is not used.
static const uint32_t TCA_HZ = F_CPU / 16;
static void servoBegin(uint8_t n) {
  takeOverTCA0();
  TCA0.SINGLE.CTRLA = 0;
  TCA0.SINGLE.CTRLESET = TCA_SINGLE_CMD_RESET_gc;
  PORTMUX.TCAROUTEA = (PORTMUX.TCAROUTEA & ~PORTMUX_TCA00_bm & ~PORTMUX_TCA01_bm & ~PORTMUX_TCA02_bm);  // PB0..PB2
  TCA0.SINGLE.PER = TCA_HZ / SERVO_HZ - 1;
  uint8_t en = 0;
  for (uint8_t ch = 0; ch < n; ch++) {
    PORTB.DIRSET = 1 << ch;
    en |= TCA_SINGLE_CMP0EN_bm << ch;
  }
  TCA0.SINGLE.CTRLB = en | TCA_SINGLE_WGMODE_SINGLESLOPE_gc;
  TCA0.SINGLE.CTRLA = TCA_SINGLE_CLKSEL_DIV16_gc | TCA_SINGLE_ENABLE_bm;
}
static void servoPulse(uint8_t ch, uint16_t us) {
  uint16_t t = (uint32_t)us * (TCA_HZ / 1000) / 1000;
  if (ch == 0) TCA0.SINGLE.CMP0BUF = t;
  else if (ch == 1) TCA0.SINGLE.CMP1BUF = t;
  else TCA0.SINGLE.CMP2BUF = t;
}
// calibration in EEPROM: a marker byte, then the two ends
static const uint8_t EE_MARK = 0xA5;
static void calLoad(int &lo, int &hi) {
  if (EEPROM.read(0) != EE_MARK) return;
  EEPROM.get(1, lo);
  EEPROM.get(1 + sizeof(int), hi);
}
__attribute__((unused)) static void calStore(int lo, int hi) {
  EEPROM.put(1, lo);
  EEPROM.put(1 + sizeof(int), hi);
  EEPROM.update(0, EE_MARK);
}
static void adcBegin() { analogReadResolution(12); }
// cell voltage in mV: VDD/10 (internal channel) read against the internal 1.024 V reference; the
// sensor is read against VDD, so the reference is switched back afterwards (the first reading
// after a switch is discarded)
static uint16_t batteryReadMv() {
  analogReference(INTERNAL1V024);
  analogRead(ADC_VDDDIV10);
  uint32_t raw = analogRead(ADC_VDDDIV10);
  analogReference(VDD);
  analogRead(PIN_SENSOR);
  return raw * 10240UL / 4096;
}
// Upload without a reset line: avrdude starts with STK_GET_SYNC ('0', ' '); on seeing it the
// sketch resets into Optiboot (bootloader built with entrycond=swr), which answers avrdude's
// next attempt.
static void uploadWatch() {
  static uint8_t last = 0;
  while (Serial.available()) {
    uint8_t c = Serial.read();
    if (last == '0' && c == ' ') _PROTECTED_WRITE(RSTCTRL.SWRR, RSTCTRL_SWRE_bm);
    last = c;
  }
}
#else
static Preferences prefs;
static const int PWM_BITS = 14;
static void servoBegin(uint8_t n) {
  for (uint8_t ch = 0; ch < n; ch++) ledcAttach(SERVO_PIN[ch], SERVO_HZ, PWM_BITS);
}
static void servoPulse(uint8_t ch, uint16_t us) {
  ledcWrite(SERVO_PIN[ch], (uint32_t)((float)us * SERVO_HZ * (1UL << PWM_BITS) / 1000000.0f));
}
static void calLoad(int &lo, int &hi) {
  prefs.begin("pechand", false);
  lo = prefs.getInt("lo", lo);
  hi = prefs.getInt("hi", hi);
}
__attribute__((unused)) static void calStore(int lo, int hi) {
  prefs.putInt("lo", lo);
  prefs.putInt("hi", hi);
}
static void adcBegin() { analogReadResolution(12); }
static void uploadWatch() {}
#if BATTERY_SENSE
static uint16_t batteryReadMv() {
  return (uint32_t)analogReadMilliVolts(PIN_BATTERY) * BATTERY_DIV_NUM / BATTERY_DIV_DEN;
}
#endif
#endif
static float servoPos[NUM_SERVOS];   // commanded position of each servo, 0 = open, 1 = closed
static float level = 0;              // input level, 0 = grip at rest, 1 = grip closed
static float filt = 0;               // filtered sensor reading, raw ADC counts
static int calLo = 0, calHi = 4095;
static bool latched = false;
static float holdLevel = 0;          // proportional button mode: level reached by holding the button
static bool moving = false;          // a servo has not reached its target (previous loop pass)
static bool locked = false;          // button locked by two taps
static uint8_t grip = 0;
static uint8_t blinkLeft = 0;
static bool cutOff = false;          // cell below BATTERY_CUT_MV: hand at rest until power-off
static bool batWarn = false;         // cell below BATTERY_WARN_MV
static uint16_t batMv = 0;           // averaged cell voltage, mV (0 = not measured)

static void servoWrite(uint8_t ch, float p) {
  float us = SERVO_OPEN_US[ch] + constrain(p, 0.0f, 1.0f) * ((float)SERVO_CLOSED_US[ch] - SERVO_OPEN_US[ch]);
  servoPulse(ch, (uint16_t)us);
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
  Serial.printf("grip %u: %s\n", (unsigned)grip, GRIPS[grip].name);
}

// Debounced button events (times in config.h, "Button"):
//   EV_PRESS   a press of PRESS_MIN_MS up to LONG_PRESS_MS, at release
//   EV_LONG    once, when a press reaches LONG_PRESS_MS
//   EV_DOUBLE  two taps, EV_TRIPLE three taps (shorter than PRESS_MIN_MS, each next one starting
//              within DOUBLE_TAP_MS of the previous one ending), once that window has passed
// One tap, or four or more, give no event; a press or long press cancels the taps before it.
enum { EV_NONE, EV_PRESS, EV_LONG, EV_DOUBLE, EV_TRIPLE };
// In the proportional button mode a hold closes the hand, so a short press selects the grip instead
// of a long press (config.h, "Button").
#define GRIP_BY_SHORT_PRESS (INPUT_MODE == INPUT_BUTTON && BUTTON_MODE == BUTTON_MODE_PROPORTIONAL)
static bool buttonHeld = false;
static uint32_t downAt = 0;          // start of the current press (edge time)
static uint32_t pressMs = 0;         // length of the last press, set when it ends
static uint8_t buttonEvent() {
  static bool last = false, longSent = false;
  static uint8_t taps = 0;
  static uint32_t changed = 0, tapUpAt = 0;
  uint32_t now = millis();
  bool b = digitalRead(PIN_BUTTON) == LOW;
  if (b != last) { last = b; changed = now; }
  if (taps && !buttonHeld && !b && now - tapUpAt > DOUBLE_TAP_MS) {   // tap window over
    uint8_t n = taps;
    taps = 0;
    if (n == 2) return EV_DOUBLE;
    if (n == 3) return EV_TRIPLE;
    return EV_NONE;
  }
  if (now - changed < DEBOUNCE_MS || b == buttonHeld) {
    if (buttonHeld && !longSent && now - downAt >= LONG_PRESS_MS) { longSent = true; taps = 0; return EV_LONG; }
    return EV_NONE;
  }
  buttonHeld = b;
  if (b) {
    if (taps && changed - tapUpAt > DOUBLE_TAP_MS) taps = 0;
    downAt = changed; longSent = false;
    return EV_NONE;
  }
  pressMs = changed - downAt;
  if (longSent) return EV_NONE;
  if (changed - downAt >= PRESS_MIN_MS) { taps = 0; return EV_PRESS; }
  if (taps < 255) taps++;
  tapUpAt = changed;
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
  calStore(calLo, calHi);
  Serial.printf("calibration stored: %d..%d\n", calLo, calHi);
}
#endif

// Input level for the current grip. press is true in the loop pass where an operating press
// (EV_PRESS, button not locked; in proportional mode only a short press that did not select a
// grip) ended; dt is the time since the last pass, in seconds.
static float readLevel(bool press, float dt) {
#if INPUT_MODE == INPUT_BUTTON
#if BUTTON_MODE == BUTTON_MODE_TOGGLE
  (void)dt;
  if (press) { latched = !latched; if (blinkLeft == 0) blinkLeft = 1; }
  return latched ? 1.0f : 0.0f;
#elif BUTTON_MODE == BUTTON_MODE_HOLD
  // closed while held, once the press has lasted PRESS_MIN_MS
  (void)press; (void)dt;
  return (buttonHeld && !locked && millis() - downAt >= PRESS_MIN_MS) ? 1.0f : 0.0f;
#else
  // proportional: a short press opens; a hold of HOLD_START_MS or more closes by degrees while held
  if (press) { holdLevel = 0; if (blinkLeft == 0) blinkLeft = 1; }
  else if (buttonHeld && !locked && !cutOff && millis() - downAt >= HOLD_START_MS)
    holdLevel = min(1.0f, holdLevel + HOLD_CLOSE_RATE * dt);
  return holdLevel;
#endif

#elif INPUT_MODE == INPUT_WRIST
  // Proportional: the grip follows the wrist between the two calibrated ends.
  (void)press; (void)dt;
  float x = sensorLevel();
  return x <= WRIST_DEADBAND ? 0.0f : (x - WRIST_DEADBAND) / (1.0f - WRIST_DEADBAND);

#else  // INPUT_EMG
  (void)press; (void)dt;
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
// Charge in percent from the voltage (assumed curve in config.h).
static uint8_t batteryPercent(uint16_t mv) {
  const uint8_t n = sizeof(BATTERY_CURVE_MV) / sizeof(BATTERY_CURVE_MV[0]);
  if (mv <= BATTERY_CURVE_MV[0]) return 0;
  for (uint8_t i = 1; i < n; i++)
    if (mv < BATTERY_CURVE_MV[i])
      return BATTERY_CURVE_PCT[i - 1] + (uint32_t)(mv - BATTERY_CURVE_MV[i - 1]) *
             (BATTERY_CURVE_PCT[i] - BATTERY_CURVE_PCT[i - 1]) / (BATTERY_CURVE_MV[i] - BATTERY_CURVE_MV[i - 1]);
  return 100;
}

// Blinks for the charge readout: tens of percent, rounded, at least 1 above the cut-off.
static uint8_t readoutBlinks(uint16_t mv) {
  uint8_t b = (batteryPercent(mv) + 5) / 10;
  return (b == 0 && mv > BATTERY_CUT_MV) ? 1 : b;
}

// Average of the cell voltage, sampled every 500 ms but only when the servos have been still
// for 300 ms (moving servos make the voltage sag).
static void batteryTask(uint32_t now, bool moving) {
  static uint32_t stillSince = 0, lastSample = 0;
  if (moving) { stillSince = now; return; }
  if (now - stillSince < 300 || now - lastSample < 500) return;
  lastSample = now;
  uint16_t mv = batteryReadMv();
  batMv = batMv ? batMv + ((int32_t)mv - batMv) / 4 : mv;
  batWarn = batMv < BATTERY_WARN_MV;
  if (batMv < BATTERY_CUT_MV && !cutOff) { cutOff = true; Serial.println("battery cut-off: hand at rest"); }
}
#endif

// LED (PIN_LED). In order of priority: fast blinking at the battery cut-off; the charge readout
// (a pause, then slow blinks); blinkLeft quick blinks; two short blinks every 4 s below the
// battery warning level; otherwise steady on while the button is locked.
static uint8_t readoutLeft = 0;
static uint32_t readoutAt = 0;      // when the readout's first blink starts
static void blinkTask(uint32_t now) {
  static uint32_t t = 0, warnAt = 0;
  static bool on = false;
  static uint8_t warnLeft = 0;
  if (PIN_LED < 0) return;
  if (cutOff) { digitalWrite(PIN_LED, (now / 100) & 1 ? HIGH : LOW); return; }
  if (readoutLeft) {
    if ((int32_t)(now - readoutAt) < 0) { digitalWrite(PIN_LED, LOW); return; }
    uint32_t k = (now - readoutAt) / (READOUT_ON_MS + READOUT_OFF_MS);
    if (k >= readoutLeft) { readoutLeft = 0; on = false; t = now; return; }
    digitalWrite(PIN_LED, (now - readoutAt) % (READOUT_ON_MS + READOUT_OFF_MS) < READOUT_ON_MS ? HIGH : LOW);
    return;
  }
  if (blinkLeft == 0 && warnLeft == 0 && !on) {
    if (batWarn && now - warnAt >= 4000) { warnAt = now; warnLeft = 2; t = now - 1000; }
    else { digitalWrite(PIN_LED, locked ? HIGH : LOW); return; }
  }
  uint16_t half = blinkLeft ? 150 : 100;
  if (now - t < half) return;
  t = now;
  on = !on;
  digitalWrite(PIN_LED, on ? HIGH : LOW);
  if (!on) { if (blinkLeft) blinkLeft--; else if (warnLeft) warnLeft--; }
}

void setup() {
#if PECHAND_TINY
  pinMode(PIN_LED_K, OUTPUT);        // the status LED's cathode pin
  digitalWrite(PIN_LED_K, LOW);
#endif
  Serial.begin(115200);
  Serial.printf("PEC HAND firmware %s\n", PECHAND_VERSION);
  pinMode(PIN_BUTTON, INPUT_PULLUP);
  if (PIN_LED >= 0) pinMode(PIN_LED, OUTPUT);
  adcBegin();
  calLoad(calLo, calHi);
  filt = analogRead(PIN_SENSOR);
#if BATTERY_SENSE
  {                                  // first reading before any servo moves
    uint32_t sum = 0;
    for (uint8_t i = 0; i < 8; i++) sum += batteryReadMv();
    batMv = sum / 8;
    batWarn = batMv < BATTERY_WARN_MV;
    cutOff = batMv < BATTERY_CUT_MV;
  }
#endif
  servoBegin(NUM_SERVOS);
  for (uint8_t ch = 0; ch < NUM_SERVOS; ch++) {   // start open, one servo at a time
    servoPos[ch] = 0;
    servoWrite(ch, 0);
    delay(150);
  }
#if INPUT_MODE != INPUT_BUTTON
  if (digitalRead(PIN_BUTTON) == LOW) calibrate();
#endif
  Serial.printf("grip %u: %s\n", (unsigned)grip, GRIPS[grip].name);
}

void loop() {
  static uint32_t last = 0, lastPrint = 0;
  uint32_t now = millis();
  if (now - last < 10) return;   // 100 Hz
  float dt = (now - last) / 1000.0f;
  last = now;

  uploadWatch();
  filt += FILTER_ALPHA * (analogRead(PIN_SENSOR) - filt);
  uint8_t ev = buttonEvent();
  if (ev == EV_DOUBLE) {
    locked = !locked;
    blinkLeft = 0;
    Serial.println(locked ? "button locked" : "button unlocked");
  } else if (ev == EV_TRIPLE) {
#if BATTERY_SENSE
    readoutLeft = readoutBlinks(batMv);              // never moves the hand
    readoutAt = now + READOUT_PAUSE_MS;
    blinkLeft = 0;
    Serial.printf("battery %u mV, %u %%\n", batMv, batteryPercent(batMv));
#endif
  } else if (locked && (ev == EV_PRESS || ev == EV_LONG)) {
    blinkLeft = 3;                                   // tell the user the button is locked
  } else if (ev == EV_LONG && !GRIP_BY_SHORT_PRESS && level < 0.05f) {
    nextGrip();                                      // change grip only with the hand at rest
  }
  bool press = ev == EV_PRESS && !locked && !cutOff;
#if GRIP_BY_SHORT_PRESS
  if (press && pressMs >= HOLD_START_MS) press = false;   // the end of a hold: the hand stays where it is
  if (press && level == 0 && !moving) { nextGrip(); press = false; }   // short press with the hand open and still
#endif
  level = readLevel(press, dt);
  if (cutOff) { level = 0; latched = false; holdLevel = 0; }

  // each servo moves towards its target at a limited speed
  float step = SERVO_SPEED * dt;
  moving = false;
  for (uint8_t ch = 0; ch < NUM_SERVOS; ch++) {
    float d = servoTarget(ch) - servoPos[ch];
    if (d > 0.001f || d < -0.001f) moving = true;
    servoPos[ch] += constrain(d, -step, step);
    servoWrite(ch, servoPos[ch]);
  }
#if BATTERY_SENSE
  batteryTask(now, moving);
#else
  (void)moving;
#endif
  blinkTask(now);

  if (now - lastPrint >= 200) {  // for bench tuning over USB (whole numbers: no float printf)
    lastPrint = now;
    Serial.printf("raw=%d sensor=%d%% grip=%s level=%d%% bat=%umV\n", (int)filt, (int)(sensorLevel() * 100),
                  GRIPS[grip].name, (int)(level * 100), batMv);
  }
}
