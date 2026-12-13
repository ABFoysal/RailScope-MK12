#pragma once
#include "frame.h"
// Ten 1 ms pairs per frame. Send raw sums to retain fractional counts.
typedef struct {
    uint8_t tag[2],flags,sequence;
    uint32_t ms;
    uint16_t current,voltage;
} Packet;
_Static_assert(sizeof(Packet)==12,"wire format");
static inline void accumulate(Packet *p,int i,int v){
    if(i<0||v<0){p->flags|=2;return;}
    if(i>=4090||v>=4090)p->flags|=4;
    p->current+=i;p->voltage+=v;
}
static inline void transmit(const Packet *p){send_frame((const uint8_t*)p,sizeof *p);}
