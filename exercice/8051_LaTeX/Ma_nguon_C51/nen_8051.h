#ifndef NEN_8051_H
#define NEN_8051_H
#include <REG51.H>
typedef unsigned char u8;

// Moi phim ung voi mot bit sau khi tach cac chan vao
enum { K1 = 0x01, K2 = 0x02, K3 = 0x04, K4 = 0x08, K5 = 0x10 };

volatile u8 t250 = 0, nhip = 0;   // Dem moc 250 us va moc 5 ms
u8 phim_on_dinh = 0;        // 0 khi da nha phim

void ngat_t0(void) interrupt 1 {
    static u8 chia = 0;
    ++t250;                 // Moi lan tran cach nhau 250 us
    if (++chia == 20) {
        chia = 0;
        ++nhip;             // Them mot nhip 5 ms
    }
}

void bat_timer(void) {
    TR0 = 0;                       // Dung Timer 0 truoc khi cau hinh
    TMOD = (TMOD & 0xF0) | 0x02;   // Giu cau hinh Timer 1
    TH0 = 6; TL0 = 6;              // Tu nap lai tu TH0
    TF0 = 0; ET0 = 1; EA = 1; TR0 = 1; // Xoa co, bat ngat T0, chay
}

void cho_nhip(void) {
    u8 cu = nhip;
    while (nhip == cu) { }         // Doi moc 5 ms ke tiep
}

// Chong doi: 5 mau giong nhau (20 ms)
u8 loc_phim(u8 mau) {
    static u8 truoc = 0, dem = 0;
    if (mau != truoc) {
        truoc = mau; dem = 0;      // Mau dau cua trang thai moi
    } else if (dem < 4) {
        ++dem;
        if (dem == 4 && mau != phim_on_dinh) {
            phim_on_dinh = mau;
            return mau;            // Chi bao mot lan khi nhan
        }
    }
    return 0;
}
#endif
