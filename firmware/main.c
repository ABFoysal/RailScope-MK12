#include "packet.h"
int main(void){
    io_init();tick_init();
    if(!adc_init()){uart_tx("ADC CAL ERROR\r\n");return 1;}
    mode(A,5,0);
    REG(D+16)|=7<<15;
    uint32_t last=ticks;
    Packet p={{'R','1'},0,0,0,0,0};
    for(;;){
        p.current=p.voltage=p.flags=0;
        for(unsigned j=0;j<10;j++){
            uint32_t now;
            do{now=ticks;}while(now==last);
            if(now-last!=1)p.flags|=1;
            last=now;
            REG(D+52)=4;int i=adc_sample();
            REG(D+52)=5;int v=adc_sample();
            accumulate(&p,i,v);
        }
        p.ms=last;transmit(&p);p.sequence++;
    }
}
