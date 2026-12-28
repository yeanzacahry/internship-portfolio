#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "clock_core.h"
static void tick(Clock *c, unsigned int ms, unsigned char key) {
    unsigned int i; for (i=0; i<ms; ++i) clock_tick_ms(c,key);
}
static void tap(Clock *c, unsigned char key) { tick(c,20,key); tick(c,20,0); }
int main(void) {
    Clock c; unsigned char d[6]; unsigned char expect[6]={0,9,0,8,0,7};
    clock_init(&c,9,8,7); clock_digits(&c,d); assert(!memcmp(d,expect,6)); puts("PASS leading zeros");
    tick(&c,999,0); assert(c.second==7); tick(&c,1,0); assert(c.second==8); puts("PASS 1000 ms tick");
    clock_init(&c,12,34,59); tick(&c,1000,0); assert(c.minute==35 && c.second==0); puts("PASS minute rollover");
    clock_init(&c,12,59,59); tick(&c,1000,0); assert(c.hour==13 && c.minute==0 && c.second==0); puts("PASS hour rollover");
    clock_init(&c,23,59,59); tick(&c,1000,0); assert(c.hour==0 && c.minute==0 && c.second==0); puts("PASS midnight rollover");
    clock_init(&c,23,59,59); tap(&c,CLOCK_KEY_MODE); assert(c.mode==CLOCK_SET_H);
    tap(&c,CLOCK_KEY_PLUS); assert(c.hour==0); tap(&c,CLOCK_KEY_MINUS); assert(c.hour==23); puts("PASS hour setting wraps");
    tap(&c,CLOCK_KEY_MODE); tap(&c,CLOCK_KEY_PLUS); assert(c.minute==0); tap(&c,CLOCK_KEY_MINUS); assert(c.minute==59);
    tap(&c,CLOCK_KEY_MODE); tap(&c,CLOCK_KEY_PLUS); assert(c.second==0); tap(&c,CLOCK_KEY_MINUS); assert(c.second==59); puts("PASS minute/second setting wraps");
    tick(&c,1500,0); assert(c.second==59); tap(&c,CLOCK_KEY_MODE); assert(c.mode==CLOCK_RUN); tick(&c,1000,0); assert(c.hour==0 && c.second==0); puts("PASS edit freeze/resume");
    clock_init(&c,0,0,0); tick(&c,19,CLOCK_KEY_MODE); tick(&c,1,0); tick(&c,19,CLOCK_KEY_MODE); assert(c.mode==0); tick(&c,1,CLOCK_KEY_MODE); assert(c.mode==1); puts("PASS bounce rejection");
    tick(&c,150,CLOCK_KEY_MODE); assert(c.mode==1); tick(&c,20,0); tap(&c,CLOCK_KEY_MODE); assert(c.mode==2); puts("PASS held key single event");
    clock_init(&c,0,0,0); tap(&c,CLOCK_KEY_PLUS|CLOCK_KEY_MODE); assert(c.mode==0); puts("PASS combined key ignored");
    assert(clock_segments(0)==0x3f && clock_segments(8)==0x7f && clock_segments(10)==0); puts("PASS seven-segment table");
    puts("12 checks passed."); return 0;
}
