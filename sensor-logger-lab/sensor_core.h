#ifndef SENSOR_CORE_H
#define SENSOR_CORE_H
#include <stdint.h>
#include <stdbool.h>

enum { ADC_MAX = 4095, MEDIAN_SIZE = 3, WINDOW_SIZE = 5, CONFIRM_SAMPLES = 3 };
typedef enum { SENSOR_OK, SENSOR_INVALID_ADC, SENSOR_BAD_TIME, SENSOR_GAP } sensor_status;
typedef enum { EVENT_NONE, EVENT_RAISED, EVENT_CLEARED } sensor_event;
typedef struct {
    uint16_t high_mv, low_mv;
    uint32_t max_gap_ms;
    uint16_t median[MEDIAN_SIZE], window[WINDOW_SIZE];
    uint32_t sum, last_ms;
    uint8_t median_count, med_pos, count, pos, high_streak, low_streak;
    bool alarm, has_time;
} sensor_state;
typedef struct {
    sensor_status status;
    sensor_event event;
    bool valid, alarm;
    uint16_t raw_mv, median_mv, filtered_mv;
    uint8_t filtered_count;
} sensor_result;

bool sensor_init(sensor_state *s, uint16_t low_mv, uint16_t high_mv, uint32_t max_gap_ms);
sensor_result sensor_feed(sensor_state *s, uint32_t sample_ms, int32_t raw_adc);
uint16_t sensor_adc_to_mv(uint16_t adc);
#endif
