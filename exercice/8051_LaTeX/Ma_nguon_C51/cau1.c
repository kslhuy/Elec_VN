#include "nen_8051.h"
u8 che_do = 0, dem = 0, vi_tri = 0; // Che do, bo dem, LED dang sang

void xu_ly(u8 k) {
    if (k == K3) {
        che_do = 0; P1 = 0xFF;    // Dung va tat ca tam LED
        return;
    }
    if (k == K1 || k == K2 || k == K4 || k == K5) {
        che_do = k; dem = 0;
        if (k == K1 || k == K2) { // 4 LED dau (F0h) hoac 4 LED sau (0Fh)
            P1 = (k == K1) ? 0xF0 : 0x0F;
        } else {                  // K4 bat dau D1 (0), K5 tu D8 (7)
            vi_tri = (k == K4) ? 0 : 7;
            P1 = (u8)~(1u << vi_tri);
        }
        return;                   // Tinh thoi gian tu nhip sau
    }
    if (che_do == 0) return;
    ++dem;
    if (che_do == K1 || che_do == K2) {
        if (dem == 100) {         // 100 x 5 ms = 500 ms
            dem = 0;
            if (che_do == K1) P1 ^= 0x0F; // Dao trang thai 4 LED dau
            else              P1 ^= 0xF0; // Dao trang thai 4 LED sau
        }
    } else if (dem == 40) {       // 40 x 5 ms = 200 ms
        dem = 0;
        if (che_do == K4)         // Chay tien: D1 -> D8
            vi_tri = (vi_tri + 1) & 7;
        else                      // Chay lui: D8 -> D1
            vi_tri = (vi_tri + 7) & 7;
        P1 = (u8)~(1u << vi_tri); // Chi mot bit bang 0
    }
}

void main(void) {
    P1 = 0xFF; P2 = 0xFF;         // Tat LED, cho phep doc P2
    bat_timer();
    while (1) {
        cho_nhip();
        xu_ly(loc_phim((u8)(~P2 & 0x1F))); // Doc 5 phim P2.0..P2.4 muc thap
    }
}
