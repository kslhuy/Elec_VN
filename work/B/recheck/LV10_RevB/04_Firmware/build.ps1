param([string]$Cube = "$env:USERPROFILE\STM32Cube\Repository\STM32Cube_FW_F4_V1.28.3")
$ErrorActionPreference = 'Stop'
$cmsis = Join-Path $Cube 'Drivers\CMSIS'
$chip = Join-Path $cmsis 'Device\ST\STM32F4xx\Include'
if (!(Test-Path -LiteralPath "$chip\stm32f401xe.h")) { throw "Supply the local CubeF4 folder with -Cube" }
Push-Location -LiteralPath $PSScriptRoot
try {
    python gen_sine.py
    if ($LASTEXITCODE) { throw "sine table" }
    arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -mfloat-abi=soft -std=gnu11 -Wall -Wextra -Werror -O2 -ffreestanding -fno-builtin -nostdlib -I "$cmsis\Include" -I "$chip" -T lv10.ld main.c -lgcc -o LV10_B.elf
    if ($LASTEXITCODE) { throw "build" }
    arm-none-eabi-size LV10_B.elf
    foreach ($format in @('binary','ihex')) {
        $file = if ($format -eq 'binary') { 'LV10_B.bin' } else { 'LV10_B.hex' }
        arm-none-eabi-objcopy -O $format LV10_B.elf $file
        if ($LASTEXITCODE) { throw "objcopy" }
    }
} finally { Pop-Location }
