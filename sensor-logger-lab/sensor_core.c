#include "sensor_core.h"
#include <string.h>

uint16_t sensor_adc_to_mv(uint16_t adc) {
    return (uint16_t)(((uint32_t)adc * 3300u + ADC_MAX / 2u) / ADC_MAX);
}
bool sensor_init(sensor_state *s, uint16_t low_mv, uint16_t high_mv, uint32_t max_gap_ms) {
    if (!s || low_mv >= high_mv || high_mv > 3300u || !max_gap_ms || max_gap_ms >= UINT32_C(0x80000000))
        return false;
    memset(s, 0, sizeof(*s));
    s->low_mv = low_mv; s->high_mv = high_mv; s->max_gap_ms = max_gap_ms;
    return true;
}
static void reset_filter(sensor_state *s) {
    s->median_count = s->med_pos = s->count = s->pos = s->high_streak = s->low_streak = 0;
    s->sum = 0;
}
static uint16_t median3(uint16_t a, uint16_t b, uint16_t c) {
    uint16_t t;
    if (a > b) { t = a; a = b; b = t; }
    if (b > c) { t = b; b = c; c = t; }
    if (a > b) { t = a; a = b; b = t; }
    return b;
}
sensor_result sensor_feed(sensor_state *s, uint32_t ms, int32_t raw_adc) {
    sensor_result r = { .status = SENSOR_OK, .event = EVENT_NONE };
    uint32_t delta = ms - s->last_ms;
    r.alarm = s->alarm;
    if (s->has_time && (!delta || delta >= UINT32_C(0x80000000))) {
        r.status = SENSOR_BAD_TIME;
        s->high_streak = s->low_streak = 0;
        return r;
    }
    if (s->has_time && delta > s->max_gap_ms) {
        reset_filter(s);
        r.status = SENSOR_GAP;
    }
    s->has_time = true; s->last_ms = ms;
    if (raw_adc < 0 || raw_adc > ADC_MAX) {
        r.status = SENSOR_INVALID_ADC;
        /* Never allow invalid samples to bridge a confirmation streak or old filter window. */
        reset_filter(s);
        return r;
    }
    r.valid = true;
    r.raw_mv = sensor_adc_to_mv((uint16_t)raw_adc);
    s->median[s->med_pos] = r.raw_mv;
    s->med_pos = (uint8_t)((s->med_pos + 1u) % MEDIAN_SIZE);
    if (s->median_count < MEDIAN_SIZE) ++s->median_count;
    /* During warm-up show raw; no alarm decisions until all windows are full. */
    r.median_mv = s->median_count == MEDIAN_SIZE ?
        median3(s->median[0], s->median[1], s->median[2]) : r.raw_mv;
    if (s->count == WINDOW_SIZE) s->sum -= s->window[s->pos];
    else ++s->count;
    s->window[s->pos] = r.median_mv; s->sum += r.median_mv;
    s->pos = (uint8_t)((s->pos + 1u) % WINDOW_SIZE);
    r.filtered_count = s->count;
    r.filtered_mv = (uint16_t)((s->sum + s->count / 2u) / s->count);
    if (s->count == WINDOW_SIZE) {
        if (!s->alarm) {
            s->high_streak = r.filtered_mv >= s->high_mv ? (uint8_t)(s->high_streak + 1u) : 0;
            s->low_streak = 0;
            if (s->high_streak >= CONFIRM_SAMPLES) {
                s->alarm = true; s->high_streak = 0; r.event = EVENT_RAISED;
            }
        } else {
            s->low_streak = r.filtered_mv <= s->low_mv ? (uint8_t)(s->low_streak + 1u) : 0;
            s->high_streak = 0;
            if (s->low_streak >= CONFIRM_SAMPLES) {
                s->alarm = false; s->low_streak = 0; r.event = EVENT_CLEARED;
            }
        }
    }
    r.alarm = s->alarm;
    return r;
}
