/* SSD1306, 128x64, 0x3c. PB8=SCL, PB9=SDA with external pullups.
   Page writes are interruptible. Each pass updates at most one page. */
#define SCL 8u
#define SDA 9u
static void bus(unsigned pin,int high){
    GPIOB->BSRR=1u<<(high?pin:pin+16);
    for(volatile unsigned j=0;j<27;j++)__NOP();
}
static void stop_bus(void){bus(SCL,0);bus(SDA,0);bus(SCL,1);bus(SDA,1);}
static int send_byte(uint8_t b){
    for(unsigned i=0;i<8;i++){
        bus(SDA,b&128);bus(SCL,1);bus(SCL,0);b<<=1;
    }
    bus(SDA,1);bus(SCL,1);
    unsigned state=GPIOB->IDR;
    bus(SCL,0);
    return (state&0x300)==0x100;
}
static int start_bus(uint8_t ctl){
    bus(SDA,1);bus(SCL,1);
    if((GPIOB->IDR&0x300)!=0x300)return 0;
    bus(SDA,0);bus(SCL,0);
    return send_byte(0x78)&&send_byte(ctl);
}
static int config_oled(const uint8_t *a,unsigned size){
    int ok=start_bus(0);
    for(unsigned j=0;j<size&&ok;j++)ok=send_byte(a[j]);
    stop_bus();return ok;
}
static int display_init(void){
    static const uint8_t setup[]={0xae,0xd5,0x80,0xa8,63,0xd3,0,0x40,0x8d,0x14,
      0x20,2,0xa1,0xc8,0xda,0x12,0x81,0x55,0xd9,0xf1,0xdb,0x40,0xa4,0xa6,0x2e,0xaf};
    bus(SDA,1);
    for(int j=0;j<9;j++){bus(SCL,0);bus(SCL,1);}
    stop_bus();return config_oled(setup,sizeof setup);
}
static const uint8_t glyphs[91][5]={
 ['0']={62,81,73,69,62},['1']={0,66,127,64,0},['2']={66,97,81,73,70},
 ['3']={33,65,69,75,49},['4']={24,20,18,127,16},['5']={39,69,69,69,57},
 ['6']={60,74,73,73,48},['7']={1,113,9,5,3},['8']={54,73,73,73,54},['9']={6,73,73,41,30},
 ['.']={0,96,96,0,0},['+']={8,8,62,8,8},['-']={8,8,8,8,8},
 ['A']={126,9,9,9,126},['B']={127,73,73,73,54},['C']={62,65,65,65,34},
 ['D']={127,65,65,34,28},['E']={127,73,73,73,65},['F']={127,9,9,9,1},
 ['G']={62,65,73,73,122},['H']={127,8,8,8,127},['I']={0,65,127,65,0},
 ['K']={127,8,20,34,65},['L']={127,64,64,64,64},['M']={127,2,12,2,127},
 ['N']={127,2,4,8,127},['O']={62,65,65,65,62},['P']={127,9,9,9,6},
 ['R']={127,9,25,41,70},['S']={38,73,73,73,50},['T']={1,1,127,1,1},
 ['U']={63,64,64,64,63},['V']={31,32,64,32,31},['W']={127,32,24,32,127},
 ['Y']={3,4,120,4,3},['Z']={97,81,73,69,67}
};
static int display_page(unsigned page){
    static const char *const steps[]={"STEP 1 UV","STEP 10 UV","STEP 100 UV","STEP 1 MV","STEP 10 MV","STEP 100 MV","STEP 1 V"};
    char value[]="00.000000V";
    int v=magnitude;
    for(int j=8;j>=0;j--)if(j!=2){value[j]=(char)('0'+v%10);v/=10;}
    if(value[0]=='0')value[0]=' ';
    const char *line=page<2?names[function]:page<4?value:page<6?steps[digit]:!rails_ok()?"PWR FAULT":state_name();
    uint8_t setpage[]={0xb0|page,0,0x10};
    if(!config_oled(setpage,3))return 0;
    unsigned len=0;while(line[len])len++;
    int ok=start_bus(0x40);
    for(unsigned column=0;column<128 && ok;column++){
        uint8_t bits=0;
        if(column>=4 && column<124){
            unsigned n=(column-4)/2;
            if(n/6<len && n%6<5)bits=glyphs[(unsigned)line[n/6]][n%6];
        }
        if(page&1u)bits>>=4;
        uint8_t pixels=0;
        for(unsigned i=0;i<4;i++)if(bits&(1<<i))pixels|=3u<<(i*2);
        ok=send_byte(pixels);
    }
    stop_bus();return ok;
}
