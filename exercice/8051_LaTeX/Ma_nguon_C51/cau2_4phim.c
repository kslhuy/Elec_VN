#include "cau2_led.h"
void main(void) {
    u8 k;
    LED_DON = 1; P1 = 0xFF; P2 = 0xFF;   // Tat cac LED, bat keo len P2
    bat_timer();
    while (1) {
        cho_nhip();
        k = loc_phim((u8)(~P2 & 0x0F));  // P2.0 den P2.3
        xu_ly(k == K4 ? LENH_TAT : k);   // K4 doi thanh LENH_TAT
    }
}
