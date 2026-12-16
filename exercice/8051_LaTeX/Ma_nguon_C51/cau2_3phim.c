#include "cau2_led.h"

u8 doc_lenh(void) {
    static u8 dang_giu = 0, dem_giu = 0;
    u8 k = loc_phim((u8)(~P2 & 0x07));   // Chi doc P2.0 den P2.2

    if (k == K1) {
        dang_giu = 1; dem_giu = 0;
        return 0;                        // Chua bat LED khi an
    }
    if (dang_giu) {
        if (phim_on_dinh != K1) {
            dang_giu = 0;
            if (phim_on_dinh == 0)
                return K1;               // Nha som: bat nhap nhay
        } else if (++dem_giu == 200) {
            dang_giu = 0;
            return LENH_TAT;             // Giu du 1 s: tat ca hai
        }
    }
    return k;                            // K2, K3 hoac 0
}

void main(void) {
    LED_DON = 1; P1 = 0xFF; P2 = 0xFF;   // Tat cac LED, bat keo len P2
    bat_timer();
    while (1) {
        cho_nhip();
        xu_ly(doc_lenh());
    }
}
