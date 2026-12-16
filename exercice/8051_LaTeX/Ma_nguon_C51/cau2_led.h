#ifndef CAU2_LED_H
#define CAU2_LED_H
#include "nen_8051.h"
#define LENH_TAT 0x80             // Ma lenh noi bo
sbit LED_DON = P3^0;             // LED don noi rieng P3.0 (muc 0 sang)
u8 code ma[] = {                  // dp g f e d c b a
    0xC0, 0xF9, 0xA4, 0xB0, 0x99,
    0x92, 0x82, 0xF8, 0x80, 0x90
};
// Trang thai va bo dem rieng cho 2 LED
u8 nhay = 0, dem_led = 0, huong = 0, dem_so = 0, so = 0;

void xu_ly(u8 k) {
    if (k == LENH_TAT) {          // Tat ca LED don va LED 7 thanh
        nhay = 0; huong = 0;
        LED_DON = 1; P1 = 0xFF;
        return;
    }
    if (k == K1) {                // Bat nhay LED don chu ky 2 s
        nhay = 1; dem_led = 0; LED_DON = 0;
    } else if (nhay && ++dem_led == 200) {
        dem_led = 0;
        LED_DON = !LED_DON;       // Dao sau moi giay
    }
    if (k == K2 || k == K3) {     // K2 dem len 0..9, K3 dem xuong 9..0
        huong = k; dem_so = 0;
        so = (k == K2) ? 0 : 9;  // So dau tien la 0 hoac 9
        P1 = ma[so];
    } else if (huong && ++dem_so == 100) {
        dem_so = 0;               // Giu moi so 500 ms
        if (huong == K2)
            so = (so == 9) ? 0 : so + 1;
        else
            so = (so == 0) ? 9 : so - 1;
        P1 = ma[so];
    }
}
#endif
