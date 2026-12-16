/* LV10 Rev B. Y1 external 8 MHz CMOS on PH0. Build with build.ps1.
   SPI1, timer 2, USART2. Never use with a high-voltage stage. */
#include "stm32f401xe.h"
#include "core.h"
static volatile uint32_t ms;
static volatile unsigned idx,ncodes;
static const uint16_t * volatile samples;
void SysTick_Handler(void){ms++;}
static uint32_t now_ms(void){return ms;}
static void delay_ms(uint32_t t){uint32_t a=ms;while((uint32_t)(ms-a)<t){}}
static void relay(int on){GPIOA->BSRR=1u<<(on?8:24);}
static int closed(void){return !(GPIOB->IDR&(1u<<10));}
static void select_range(unsigned r){GPIOB->BSRR=(r<<4)|((3u^r)<<20);}
static void dac(uint16_t sample){
    uint32_t data=frame(sample);
    GPIOB->BSRR=1u<<22;
    for(int i=16;i>=0;i-=8){
        while(!(SPI1->SR&SPI_SR_TXE)){}
        *(__IO uint8_t*)&SPI1->DR=(uint8_t)(data>>i);
    }
    while(!(SPI1->SR&SPI_SR_TXE)){}
    while(SPI1->SR&SPI_SR_BSY){}
    __DSB(); GPIOB->BSRR=1u<<6;
}
void TIM2_IRQHandler(void){
    TIM2->SR=0;
    if(!ncodes)return;
    dac(samples[idx]);
    if(++idx==ncodes)idx=0;
    if(TIM2->SR&TIM_SR_UIF){relay(0);NVIC_SystemReset();}
}
static void play(Wave *w){
    __disable_irq();
    TIM2->CR1=0;TIM2->CNT=0;TIM2->SR=0;
    NVIC_ClearPendingIRQ(TIM2_IRQn);
    ncodes=0;idx=0;
    if(w&&w->hz){
        samples=w->code;ncodes=w->len;
        TIM2->CR1=TIM_CR1_CEN;
    }else dac(w?w->code[0]:32768u);
    __enable_irq();
}
static int power_valid;
static int rails_ok(void){return power_valid;}
#include "state.h"
#include "panel.h"
#include "oled.h"
static uint16_t read_adc(unsigned channel){
    ADC1->SQR3=channel;
    ADC1->CR2|=ADC_CR2_SWSTART;
    while(!(ADC1->SR&ADC_SR_EOC)){}
    return (uint16_t)ADC1->DR;
}
static void monitor(void){
    static unsigned stable;
    static uint32_t sample_at;
    uint32_t n=now_ms();
    if((uint32_t)(n-sample_at)<5)return;
    sample_at=n;
    unsigned pos=read_adc(0),neg=read_adc(1);
    if(!rail_good(pos,neg)){
        relay(0);GPIOA->BSRR=1u<<22;
        if(power_valid){power_valid=0;mute(1);}
        stable=0;return;
    }
    if(stable<20)stable++;
    if(stable==20&&!power_valid){
        power_valid=1;
        GPIOA->BSRR=1u<<6;
    }
}
static unsigned read_keys(void){
    return ((~GPIOC->IDR>>6)&15u)|((~GPIOB->IDR>>8)&16u);
}
static unsigned redraw=8;
static int local_active;
static void panel_task(void){
    static int available;
    static uint32_t retry;
    static int prior=-1;
    int status=(int)mode+(power_valid?8:0);
    if(status!=prior){redraw=0;prior=status;}
    if(!available && (uint32_t)(now_ms()-retry)>=500){
        retry=now_ms();available=display_init();redraw=0;
    }
    int key=debounced(read_keys(),now_ms());
    if(key>=0){
        keypress((enum Key)key,available&&redraw==8);
        local_active=(mode==ACTIVE);redraw=0;
    }
    if(available&&redraw<8){
        available=display_page(redraw++);
        retry=now_ms();
    }else if(available && (uint32_t)(now_ms()-retry)>=500){
        available=start_bus(0);stop_bus();retry=now_ms();
    }
    if(local_active&&!available&&mode==ACTIVE)mute(1);
    if(mode!=ACTIVE)local_active=0;
}
static void puts_vcp(const char*s){
    while(*s){while(!(USART2->SR&USART_SR_TXE)){}USART2->DR=(unsigned char)*s++;}
}
static void putint(int x){
    char b[14];int i=13;b[i]=0;
    if(x<0){puts_vcp("-");x=-x;}
    do{b[--i]='0'+x%10;x/=10;}while(x);
    puts_vcp(&b[i]);
}
static void answer(char *s){
    puts_vcp(command(s));adopt();redraw=0;
    if(mode==ACTIVE||mode==READY){
        puts_vcp(" uV=");putint(wave.uv);puts_vcp(" Hz=");putint(wave.hz);
        puts_vcp(" range=");putint(wave.range);
    }
    puts_vcp(" FB=");putint(closed());puts_vcp("\r\n");
}
static void gpio(GPIO_TypeDef *g,unsigned pin,unsigned fn){
    uint32_t shift=2*pin;
    if(fn)g->AFR[pin/8]=(g->AFR[pin/8]&~(15u<<((pin%8)*4)))|(fn<<((pin%8)*4));
    g->MODER=(g->MODER&~(3u<<shift))|((fn?2u:1u)<<shift);
    g->OSPEEDR|=2u<<shift;
}
static void init(void){
    RCC->AHB1ENR|=RCC_AHB1ENR_GPIOAEN|RCC_AHB1ENR_GPIOBEN|RCC_AHB1ENR_GPIOCEN;
    __DSB();
    relay(0);gpio(GPIOA,8,0);
    GPIOA->BSRR=1u<<22;gpio(GPIOA,6,0);
    GPIOA->MODER|=15u;
    GPIOB->PUPDR=(GPIOB->PUPDR&~(3u<<24))|(1u<<24);
    GPIOC->PUPDR=(GPIOC->PUPDR&~(255u<<12))|(0x55u<<12);
    GPIOB->BSRR=0x300u;GPIOB->OTYPER|=0x300u;
    gpio(GPIOB,8,0);gpio(GPIOB,9,0);
    GPIOB->BSRR=1u<<6;gpio(GPIOB,6,0);
    select_range(0); gpio(GPIOB,4,0);gpio(GPIOB,5,0);
    GPIOB->PUPDR=(GPIOB->PUPDR&~(3u<<20))|(1u<<20);
    RCC->APB1ENR|=RCC_APB1ENR_PWREN|RCC_APB1ENR_USART2EN|RCC_APB1ENR_TIM2EN;
    RCC->APB2ENR|=RCC_APB2ENR_SPI1EN|RCC_APB2ENR_ADC1EN;
    __DSB();
    PWR->CR|=PWR_CR_VOS;
    FLASH->ACR=FLASH_ACR_LATENCY_2WS|FLASH_ACR_ICEN|FLASH_ACR_DCEN;
    RCC->CR|=RCC_CR_HSEBYP;
    RCC->CR|=RCC_CR_HSEON;
    while(!(RCC->CR&RCC_CR_HSERDY)){} // no fallback to a possibly inaccurate HSI
    RCC->PLLCFGR=8u|(336u<<6)|(1u<<16)|RCC_PLLCFGR_PLLSRC_HSE|(7u<<24);
    RCC->CR|=RCC_CR_PLLON;
    while(!(RCC->CR&RCC_CR_PLLRDY)){}
    RCC->CFGR=RCC_CFGR_PPRE1_DIV2|RCC_CFGR_SW_PLL;
    while((RCC->CFGR&RCC_CFGR_SWS)!=RCC_CFGR_SWS_PLL){}
    RCC->CR|=RCC_CR_CSSON;
    SysTick_Config(84000);
    ADC->CCR=ADC_CCR_ADCPRE_0;
    ADC1->SMPR2=63u;
    ADC1->CR2=ADC_CR2_ADON;
    GPIOA->PUPDR=(GPIOA->PUPDR&~(3u<<6))|(1u<<6);
    gpio(GPIOA,2,7);gpio(GPIOA,3,7);
    USART2->BRR=365;USART2->CR1=USART_CR1_UE|USART_CR1_TE|USART_CR1_RE;
    gpio(GPIOA,5,5);gpio(GPIOA,7,5);
    SPI1->CR1=SPI_CR1_MSTR|SPI_CR1_CPHA|SPI_CR1_BR_1|SPI_CR1_SSM|SPI_CR1_SSI|SPI_CR1_BIDIMODE|SPI_CR1_BIDIOE|SPI_CR1_SPE;
    TIM2->PSC=0;TIM2->ARR=1049;TIM2->EGR=TIM_EGR_UG;TIM2->SR=0;TIM2->DIER=TIM_DIER_UIE;
    NVIC_SetPriority(TIM2_IRQn,1);NVIC_EnableIRQ(TIM2_IRQn);
    IWDG->KR=0x5555;IWDG->PR=3;IWDG->RLR=500;
    IWDG->KR=0xaaaa;IWDG->KR=0xcccc;
    delay_ms(120);mute(0);
}
int main(void){
    init();puts_vcp("LV10 B | 115200 8N1 | CHECK RAILS | ");
    answer("STATUS");
    char buf[48];unsigned n=0;int discard=0;
    while(1){
        IWDG->KR=0xaaaa;
        monitor();tick();panel_task();
        uint32_t sr=USART2->SR;
        if(sr&(USART_SR_ORE|USART_SR_NE|USART_SR_FE|USART_SR_PE)){
            (void)USART2->DR;mute(1);discard=1;n=0;
        }else if(sr&USART_SR_RXNE){
            char ch=(char)USART2->DR;
            if(ch=='\r'||ch=='\n'){
                if(discard)puts_vcp("FAULT: UART\r\n");
                else if(n){buf[n]=0;answer(buf);}
                n=0;discard=0;
            }else if(!discard){
                if(n>=sizeof(buf)-1||ch<32||ch>126){discard=1;mute(1);}
                else buf[n++]=ch;
            }
        }
    }
}
void fault_handler(void){relay(0);NVIC_SystemReset();}
extern uint32_t _estack,_sidata,_sdata,_edata,_sbss,_ebss;
void boot(void){
    uint32_t *s=&_sidata;
    for(uint32_t*d=&_sdata;d<&_edata;d++)*d=*s++;
    for(uint32_t*d=&_sbss;d<&_ebss;d++)*d=0;
    main();fault_handler();
}
__attribute__((section(".vectors"),used))
void (*const vec[112])(void) = {
    [0]=(void(*)(void))(&_estack), [1]=boot,[2 ... 14]=fault_handler,[15]=SysTick_Handler,
    [16 ... 43]=fault_handler,[44]=TIM2_IRQHandler,[45 ... 111]=fault_handler
};
