#ifndef CLOCK_CORE_H
#define CLOCK_CORE_H

#define CLOCK_KEY_MODE 1u
#define CLOCK_KEY_PLUS 2u
#define CLOCK_KEY_MINUS 4u
#define CLOCK_RUN 0u
#define CLOCK_SET_H 1u
#define CLOCK_SET_M 2u
#define CLOCK_SET_S 3u
#define CLOCK_DEBOUNCE_MS 20u

typedef struct {
    unsigned char hour, minute, second, mode;
    unsigned int elapsed_ms;
    unsigned char stable, candidate;
    unsigned char debounce_ms;
} Clock;

void clock_init(Clock *c, unsigned char h, unsigned char m, unsigned char s);
void clock_tick_ms(Clock *c, unsigned char pressed);
void clock_key(Clock *c, unsigned char key);
void clock_digits(const Clock *c, unsigned char out[6]);
unsigned char clock_segments(unsigned char digit);
#endif
