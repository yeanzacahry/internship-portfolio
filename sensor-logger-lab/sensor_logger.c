#include "sensor_core.h"
#include <stdio.h>
#include <stdlib.h>
#include <errno.h>
#include <inttypes.h>
#include <string.h>

static bool parse_row(const char *line, uint32_t *ms, int32_t *adc) {
    char *end, *end2;
    if (*line < '0' || *line > '9') return false;
    errno = 0;
    unsigned long t = strtoul(line, &end, 10);
    if (errno || t > UINT32_MAX || *end != ',') return false;
    errno = 0;
    long n = strtol(end + 1, &end2, 10);
    if (errno || end2 == end + 1 || n < INT32_MIN || n > INT32_MAX) return false;
    if (*end2 == '\r') ++end2;
    if (*end2 == '\n') ++end2;
    if (*end2 != '\0') return false;
    *ms = (uint32_t)t; *adc = (int32_t)n;
    return true;
}
int main(int argc, char **argv) {
    static const char *status[] = {"ok", "invalid_adc", "bad_time", "gap"};
    static const char *event[] = {"none", "raised", "cleared"};
    sensor_state s;
    if (argc != 2) { fprintf(stderr, "usage: %s input.csv\n", argv[0]); return 2; }
    FILE *f = fopen(argv[1], "r");
    if (!f) { perror("input"); return 2; }
    char line[128]; unsigned lineno = 1; uint32_t ms; int32_t adc;
    if (!fgets(line, sizeof line, f) ||
        (strcmp(line,"sample_ms,adc\n") && strcmp(line,"sample_ms,adc\r\n"))) {
        fputs("expected sample_ms,adc header\n",stderr); fclose(f); return 2;
    }
    if (!sensor_init(&s, 1800, 2100, 500)) { fclose(f); return 2; }
    puts("sample_ms,adc,raw_mv,median_mv,filtered_mv,window,alarm,status,event");
    while (fgets(line, sizeof line, f)) {
        ++lineno;
        if ((!strchr(line,'\n') && !feof(f)) || !parse_row(line,&ms,&adc)) {
            fprintf(stderr,"malformed row %u\n",lineno); fclose(f); return 2;
        }
        const sensor_result r = sensor_feed(&s,ms,adc);
        printf("%" PRIu32 ",%" PRId32 ",",ms,adc);
        if (r.valid) printf("%u,%u,%u,%u,",r.raw_mv,r.median_mv,r.filtered_mv,r.filtered_count);
        else printf(",,,,");
        printf("%d,%s,%s\n",r.alarm ? 1 : 0,status[r.status],event[r.event]);
    }
    if (ferror(f)) { perror("read"); fclose(f); return 2; }
    fclose(f);
    return 0;
}
