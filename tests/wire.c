#include "transmit.h"
#include "../firmware/packet.h"
int main(void){
    Packet p={{'R','1'},0,255,0xfffffffau,0,0};
    for(int j=0;j<10;j++)accumulate(&p,1200,3000);
    transmit(&p);
    p.ms+=10;p.sequence++;
    accumulate(&p,-1,0);
    transmit(&p);
    return 0;
}
