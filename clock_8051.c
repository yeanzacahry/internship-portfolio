/*
 * AT89C52, classic 12T at 12 MHz, Keil C51.
 * Active-high segment and digit driver inputs, common-cathode display.
 * Driver circuit required; never connect an entire multiplexed display
 * directly to weak 8051 port outputs. See CLOCK_README.md.
 * Not compiled in Keil or tested on a physical board.
 */
#include <REG52.H>
#include "clock_core.h"
sbit KEY_MODE = P3^2;
sbit KEY_PLUS = P3^3;
sbit KEY_MINUS = P3^4;
static Clock state;
static unsigned char digits[6];
static unsigned char scan_pos;

void timer2_isr(void) interrupt 5 {
    unsigned char pressed = 0u;
    TF2 = 0; /* AT89C52 Timer 2 overflow flag is cleared by software. */
    if (!KEY_MODE) pressed |= CLOCK_KEY_MODE;
    if (!KEY_PLUS) pressed |= CLOCK_KEY_PLUS;
    if (!KEY_MINUS) pressed |= CLOCK_KEY_MINUS;
    clock_tick_ms(&state, pressed);
    clock_digits(&state, digits);
    /* Disable all digit drivers before changing segment data. */
    P2 = 0x00;
    P1 = clock_segments(digits[scan_pos]);
    P2 = (unsigned char)(1u << scan_pos);
    if (++scan_pos == 6u) scan_pos = 0u;
}
void main(void) {
    P2 = 0x00; P1 = 0x00;
    KEY_MODE = 1; KEY_PLUS = 1; KEY_MINUS = 1;
    clock_init(&state, 12u, 0u, 0u);
    scan_pos = 0u;
    /* Timer 2 auto-reload: (65536-0xFC18)*1us = 1000us. */
    T2CON = 0x00;
    RCAP2H = 0xFC; RCAP2L = 0x18;
    TH2 = 0xFC; TL2 = 0x18;
    TF2 = 0; ET2 = 1; EA = 1; TR2 = 1;
    while (1) { /* state owned by ISR */ }
}
