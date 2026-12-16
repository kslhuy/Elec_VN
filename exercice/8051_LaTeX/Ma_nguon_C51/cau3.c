#include "nen_8051.h"
#include <intrins.h>
sbit RS = P2^0;                   // Chon lenh (0) / du lieu (1)
sbit EN = P2^1;                   // Xung cho phep chot du lieu

void doi(u8 n) {
    u8 dau = t250;
    while ((u8)(t250 - dau) < n) { }  // Hieu theo modulo 256
}

void gui4(u8 x) {
    P1 = (u8)((x << 4) | 0x0F);       // Dat du lieu tren P1.4..P1.7
    EN = 1; _nop_(); EN = 0;          // Chot o canh xuong
}

void gui(u8 x, u8 ky_tu) {
    RS = ky_tu;                       // 0: lenh, 1: du lieu
    gui4(x >> 4); gui4(x & 0x0F);     // Bon bit cao truoc
    if (!ky_tu && (x == 1 || x == 2)) doi(12); // Lenh 01h/02h cho > 1,52 ms
    else doi(2);                  // Lenh/du lieu thuong > 37 us
}

void khoi_tao_lcd(void) {
    RS = 0; EN = 0;                   // Dat san che do lenh, E = 0
    doi(200);                         // Gan 50 ms
    gui4(3); doi(24);                 // Tren 4,1 ms
    gui4(3); doi(2);                  // Tren 100 us
    gui4(3); doi(2);
    gui4(2); doi(2);                  // Chuyen sang 4 bit
    gui(0x28, 0); gui(0x08, 0);       // Hai dong, tat hien thi
    gui(0x01, 0); gui(0x06, 0);       // Xoa, tu tang dia chi
    gui(0x0C, 0);                     // Bat hien thi, an con tro
}

// Dat vi tri va ghi chuoi tu code
void viet(u8 lenh, char code *s) {
    gui(lenh, 0);
    while (*s) gui(*s++, 1);
}

void main(void) {
    u8 k;
    P1 = 0xFF; P2 = 0xFC;             // RS = E = 0, P2.2..4 = 1
    bat_timer(); khoi_tao_lcd();
    while (1) {
        cho_nhip();
        k = loc_phim((u8)((~P2 & 0x1C) >> 2)); // Dua K1 ve bit 0
        if (k == K1) viet(0x80, "VCI VCI VCI");       // Dong 1: VCI VCI VCI
        if (k == K2) viet(0xC0, "Xin Chao Cac ban");  // Dong 2: Xin Chao
        if (k == K3) gui(0x01, 0);                    // Xoa man hinh LCD
    }
}
