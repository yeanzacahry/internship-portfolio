#include "sensor_core.h"
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
static unsigned checks = 0;
#define CHECK(x) do { assert(x); ++checks; } while (0)
static sensor_result batch(sensor_state *s, uint32_t *time, int32_t adc, unsigned n) {
    sensor_result r = {0};
    while (n--) { *time += 100; r = sensor_feed(s,*time,adc); }
    return r;
}
int main(void) {
    sensor_state s; sensor_result r; uint32_t t=0;
    CHECK(!sensor_init(NULL,1800,2100,500));
    CHECK(!sensor_init(&s,2100,1800,500));
    CHECK(!sensor_init(&s,1800,3400,500));
    CHECK(!sensor_init(&s,1800,2100,0));
    CHECK(sensor_adc_to_mv(0)==0);
    CHECK(sensor_adc_to_mv(4095)==3300);
    CHECK(sensor_adc_to_mv(2048)==1650);
    CHECK(sensor_init(&s,1800,2100,500));
    r=batch(&s,&t,1800,12);
    CHECK(r.valid && r.filtered_count==5 && !r.alarm);
    uint16_t base=r.filtered_mv;
    r=batch(&s,&t,4095,1);
    CHECK(r.raw_mv==3300 && r.median_mv==base && r.filtered_mv==base && !r.alarm);
    r=batch(&s,&t,1800,1);
    CHECK(r.median_mv==base && r.filtered_mv==base);
    unsigned raised=0, cleared=0;
    for(unsigned i=0;i<12;++i) { r=batch(&s,&t,3300,1); raised+=r.event==EVENT_RAISED; }
    CHECK(raised==1 && r.alarm);
    r=batch(&s,&t,2400,12);
    CHECK(r.filtered_mv>1800 && r.filtered_mv<2100 && r.alarm && r.event==EVENT_NONE);
    for(unsigned i=0;i<12;++i) { r=batch(&s,&t,1200,1); cleared+=r.event==EVENT_CLEARED; }
    CHECK(cleared==1 && !r.alarm);
    r=batch(&s,&t,-1,1);
    CHECK(r.status==SENSOR_INVALID_ADC && !r.valid);
    r=batch(&s,&t,5000,1);
    CHECK(r.status==SENSOR_INVALID_ADC && !r.valid);
    r=batch(&s,&t,3300,6);
    CHECK(!r.alarm && r.filtered_count==5);
    r=batch(&s,&t,3300,1);
    CHECK(r.alarm && r.event==EVENT_RAISED);
    r=sensor_feed(&s,t,1200);
    CHECK(r.status==SENSOR_BAD_TIME && !r.valid && r.alarm);
    r=sensor_feed(&s,t-1,1200);
    CHECK(r.status==SENSOR_BAD_TIME && !r.valid);
    t+=700; r=sensor_feed(&s,t,1200);
    CHECK(r.status==SENSOR_GAP && r.valid && r.filtered_count==1 && r.alarm);
    r=batch(&s,&t,1200,6);
    CHECK(r.event==EVENT_CLEARED && !r.alarm);
    CHECK(sensor_init(&s,1800,2100,500));
    r=sensor_feed(&s,UINT32_MAX-50,1800);
    CHECK(r.valid);
    r=sensor_feed(&s,49,1800);
    CHECK(r.valid && r.status==SENSOR_OK);
    r=sensor_feed(&s,600,1800);
    CHECK(r.status==SENSOR_GAP && r.filtered_count==1);
    printf("%u checks passed\n",checks);
    return 0;
}
