#include "clock_core.h"

void clock_init(Clock *c, unsigned char h, unsigned char m, unsigned char s) {
    c->hour = h % 24u;
    c->minute = m % 60u;
    c->second = s % 60u;
    c->mode = CLOCK_RUN;
    c->elapsed_ms = 0u;
    c->stable = 0u;
    c->candidate = 0u;
    c->debounce_ms = 0u;
}
static void second(Clock *c) {
    if (++c->second == 60u) {
        c->second = 0u;
        if (++c->minute == 60u) {
            c->minute = 0u;
            if (++c->hour == 24u) c->hour = 0u;
        }
    }
}
void clock_key(Clock *c, unsigned char key) {
    unsigned char *field;
    unsigned char limit;
    if (key == CLOCK_KEY_MODE) {
        c->mode = (c->mode + 1u) % 4u;
        c->elapsed_ms = 0u;
        return;
    }
    if (c->mode == CLOCK_RUN) return;
    if (c->mode == CLOCK_SET_H) { field = &c->hour; limit = 24u; }
    else if (c->mode == CLOCK_SET_M) { field = &c->minute; limit = 60u; }
    else { field = &c->second; limit = 60u; }
    if (key == CLOCK_KEY_PLUS) *field = (*field + 1u) % limit;
    else if (key == CLOCK_KEY_MINUS) *field = (*field == 0u) ? limit - 1u : *field - 1u;
}
void clock_tick_ms(Clock *c, unsigned char pressed) {
    unsigned char edges;
    pressed &= 7u;
    if (pressed != c->candidate) {
        c->candidate = pressed;
        c->debounce_ms = 1u;
    } else if (c->debounce_ms < CLOCK_DEBOUNCE_MS) {
        ++c->debounce_ms;
    }
    if (c->debounce_ms == CLOCK_DEBOUNCE_MS && c->stable != c->candidate) {
        edges = c->candidate & (unsigned char)~c->stable;
        c->stable = c->candidate;
        /* Multi-key combination ignored; one event per stable press. */
        if (c->stable == CLOCK_KEY_MODE || c->stable == CLOCK_KEY_PLUS ||
            c->stable == CLOCK_KEY_MINUS) clock_key(c, edges);
    }
    if (c->mode == CLOCK_RUN && ++c->elapsed_ms >= 1000u) {
        c->elapsed_ms = 0u;
        second(c);
    }
}
void clock_digits(const Clock *c, unsigned char out[6]) {
    out[0] = c->hour / 10u; out[1] = c->hour % 10u;
    out[2] = c->minute / 10u; out[3] = c->minute % 10u;
    out[4] = c->second / 10u; out[5] = c->second % 10u;
}
unsigned char clock_segments(unsigned char digit) {
    static const unsigned char lookup[10] = {
        0x3f, 0x06, 0x5b, 0x4f, 0x66, 0x6d, 0x7d, 0x07, 0x7f, 0x6f
    };
    return digit < 10u ? lookup[digit] : 0u;
}
