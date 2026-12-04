# CH32V20x

<!-- This file is generated from ch32-riscv-ug/ch32-device-data (index/ + evidence/ + pipeline/build/build_readme.py). Edit there, not here. -->

[Choose a part](#product-comparison) &middot; [Documents](#documents) &middot; [Pin maps](#pin-maps--alternate-functions) &middot; [Pin viewer](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203) &middot; [Errata](#errata) &middot; [Examples](#evt-examples) &middot; [Address map](#address-map)

## Quick start

Programming and debug: **2-wire SDI** (WCH-Link, `Serial Debug Interface`).

### Debug / serial defaults

Where these land **without writing a remap register**. SWD is live at reset; the UART pads are not -- the pin must still be put into alternate-function mode. See `route` in evidence/README.ja.md.

| Series | SWDIO | SWCLK | UART TX | UART RX |
|---|---|---|---|---|
| CH32V203 | PA13 | PA14 | PA9 (USART1); PA2 (USART2) | PA10 (USART1); PA3 (USART2) |
| CH32V208 | PA13 | PA14 | PA9 (USART1); PA2 (USART2) | PA10 (USART1); PA3 (USART2) |

### Datasheets and reference manual

- CH32V203DS0.PDF (datasheet): [English](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_en/CH32V203DS0.PDF) · [中文](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_zh/CH32V203DS0.PDF)
- CH32V208DS0.PDF (datasheet): [English](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_en/CH32V208DS0.PDF) · [中文](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_zh/CH32V208DS0.PDF)
- CH32FV2x_V3xRM.PDF (reference manual): [English](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_en/CH32FV2x_V3xRM.PDF) · [中文](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_zh/CH32FV2x_V3xRM.PDF)

## Series

Flash and SRAM list every value the series has; more than one means it varies by part number, and the per-part values are in the comparison table below.

| Series | Core | ISA | Flash | SRAM | Main clock | VDD | Packages | Products | Official |
|---|---|---|---|---|---|---|---|---|---|
| **CH32V203** | QingKe V4B | RV32IMAC | 32K/64K/128K/256K | 10K/20K/32K/64K | 144/192 MHz | 1.8-3.6V | LQFP32,LQFP48,LQFP64M,QFN20,QFN28,QFN32,QFN48X7,QSOP28,TSSOP20 | 13 | [en](https://www.wch-ic.com/products/CH32V203.html) / [zh](https://www.wch.cn/products/CH32V203.html) |
| **CH32V208** | QingKe V4C | RV32IMAC | 128K | 64K | 144 MHz | 2.4-3.6V | LQFP64M,QFN28,QFN48,QFN68 | 4 | [en](https://www.wch-ic.com/products/CH32V208.html) / [zh](https://www.wch.cn/products/CH32V208.html) |

## Product comparison

### CH32V203 product comparison

Only the 36 rows that differ between these 13 products; the other 1 are the same for all of them.

| | [CH32V203&#8203;C6T6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203C6T6)&#8203;(LQFP48) | [CH32V203&#8203;C6U6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203C6U6)&#8203;(QFN48X7) | [CH32V203&#8203;C8T6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203C8T6)&#8203;(LQFP48) | [CH32V203&#8203;C8U6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203C8U6)&#8203;(QFN48X7) | [CH32V203&#8203;CCT6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203CCT6)&#8203;(LQFP48) | [CH32V203&#8203;F6P6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203F6P6)&#8203;(TSSOP20) | [CH32V203&#8203;F8P6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203F8P6)&#8203;(TSSOP20) | [CH32V203&#8203;F8U6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203F8U6)&#8203;(QFN20) | [CH32V203&#8203;G6U6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203G6U6)&#8203;(QFN28) | [CH32V203&#8203;G8R6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203G8R6)&#8203;(QSOP28) | [CH32V203&#8203;K8T6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203K8T6)&#8203;(LQFP32) | [CH32V203&#8203;K8U7](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203K8U7)&#8203;(QFN32) | [CH32V203&#8203;RBT6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203RBT6)&#8203;(LQFP64M) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Flash (zero-wait)** | 32K | 32K | 64K | 64K | 256K | 32K | 64K | 64K | 32K | 64K | 64K | 64K | 128K |
| **SRAM** | 10K | 10K | 20K | 20K | 32K | 10K | 20K | 20K | 10K | 20K | 20K | 20K | 64K |
| **GPIO** | 37 | 37 | 37 | 37 | 37 | 16 | 17 | 17 | 24 | 24 | 26 | 31 | 51 |
| **Temperature** | -40..85C | -40..85C | -40..85C | -40..85C | -40..85C | -40..85C | -40..85C | -40..85C | -40..85C | -40..85C | -40..85C | -40..105C | -40..85C |
| Advanced-control (16-bit) | 1 | 1 | 1 | 1 | - | 1(3) | 1(3) | 1(3) | 1(3) | 1(3) | 1 | 1 | 1 |
| Advanced-control TIM1 (16-bit) | - | - | - | - | 1 | - | - | - | - | - | - | - | - |
| General-purpose (16-bit) | 3 | 3 | 3 | 3 | - | 3(3) | 3(3) | 3(3) | 3 | 3 | 3 | 3 | 3 |
| General-purpose TIM2/3 (16-bit) | - | - | - | - | 2 | - | - | - | - | - | - | - | - |
| Timer Watchdog | 2 ( WWDG + IWDG ) | 2 ( WWDG + IWDG ) | 2 ( WWDG + IWDG ) | 2 ( WWDG + IWDG ) | 2(WWDG+IWDG) | 2 ( WWDG + IWDG ) | 2 ( WWDG + IWDG ) | 2 ( WWDG + IWDG ) | 2 ( WWDG + IWDG ) | 2 ( WWDG + IWDG ) | 2 ( WWDG + IWDG ) | 2 ( WWDG + IWDG ) | 2 ( WWDG + IWDG ) |
| General-purpose TIM4 (32-bit) | - | - | - | - | 1 | - | - | - | - | - | - | - | - |
| General-purpose (32-bit) | - | - | - | - | - | - | - | - | - | - | - | - | 1 |
| SysTick (64-bit) | Supported | Supported | Supported | Supported | - | Supported | Supported | Supported | Supported | Supported | Supported | Supported | Supported |
| RTC | Supported | Supported | Supported | Supported | √ | Supported | Supported | Supported | Supported | Supported | Supported | Supported | Supported |
| SysTick (32-bit) | - | - | - | - | √ | - | - | - | - | - | - | - | - |
| ADC/TKey (channel@unitcount) | 10@2 | 10@2 | 10@2 | 10@2 | - | 9@2 | 9@2 | 9@2 | 10@2 | 10@2 | 10@2 | 10@2 | 16@1 |
| OPA/CMP | 2 | 2 | 2 | 2 | - | 1 | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| ADC | - | - | - | - | 10+3 | - | - | - | - | - | - | - | - |
| USART/UART | 2 | 2 | 4 | 4 | - | 1 | 2 | 2 | 2 | 2 | 2 | 2 | 4 |
| TKEY | - | - | - | - | 10 | - | - | - | - | - | - | - | - |
| Communication interface SPI | 1 | 1 | 2 | 2 | - | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 2 |
| OPA | - | - | - | - | 2 | - | - | - | - | - | - | - | - |
| Communication interface I2C | 1 | 1 | 2 | 2 | - | - | 1 | 1 | 1 | 1 | 1 | 1 | 2 |
| Communication interface CAN | 1 | 1 | 1 | 1 | - | 1 | - | - | 1 | 1 | 1 | 1 | 1 |
| CMP | - | - | - | - | 2 | - | - | - | - | - | - | - | - |
| USBD | 1 | 1 | 1 | 1 | - | 1 | - | - | 1 | 1 | 1 | 1 | 1 |
| USBHD | 1 | 1 | 1 | 1 | - | - | 1 | 1 | - | 1 | - | 1 | 1 |
| USART | - | - | - | - | 8 | - | - | - | - | - | - | - | - |
| CPU clock speed | Max: 144MHz | Max: 144MHz | Max: 144MHz | Max: 144MHz | - | Max: 144MHz | Max: 144MHz | Max: 144MHz | Max: 144MHz | Max: 144MHz | Max: 144MHz | Max: 144MHz | Max: 144MHz |
| SPI | - | - | - | - | 2 | - | - | - | - | - | - | - | - |
| I2C | - | - | - | - | 2 | - | - | - | - | - | - | - | - |
| Code FLASH, total (bytes) | 224K | 224K | 224K | 224K | - | 224K | 224K | 224K | 224K | 224K | 224K | 224K | 480K |
| CAN | - | - | - | - | 1 | - | - | - | - | - | - | - | - |
| QSPI | - | - | - | - | 1 | - | - | - | - | - | - | - | - |
| Ethernet | - | - | - | - | - | - | - | - | - | - | - | - | 10M |
| USBFS | - | - | - | - | 1 | - | - | - | - | - | - | - | - |
| CPU main frequency | - | - | - | - | 40MHz@Zero-wait; Max: 192MHz@Non-zero wait | - | - | - | - | - | - | - | - |

<details><summary>All 37 rows</summary>

| | [CH32V203&#8203;C6T6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203C6T6)&#8203;(LQFP48) | [CH32V203&#8203;C6U6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203C6U6)&#8203;(QFN48X7) | [CH32V203&#8203;C8T6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203C8T6)&#8203;(LQFP48) | [CH32V203&#8203;C8U6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203C8U6)&#8203;(QFN48X7) | [CH32V203&#8203;CCT6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203CCT6)&#8203;(LQFP48) | [CH32V203&#8203;F6P6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203F6P6)&#8203;(TSSOP20) | [CH32V203&#8203;F8P6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203F8P6)&#8203;(TSSOP20) | [CH32V203&#8203;F8U6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203F8U6)&#8203;(QFN20) | [CH32V203&#8203;G6U6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203G6U6)&#8203;(QFN28) | [CH32V203&#8203;G8R6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203G8R6)&#8203;(QSOP28) | [CH32V203&#8203;K8T6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203K8T6)&#8203;(LQFP32) | [CH32V203&#8203;K8U7](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203K8U7)&#8203;(QFN32) | [CH32V203&#8203;RBT6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203RBT6)&#8203;(LQFP64M) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Flash (zero-wait)** | 32K | 32K | 64K | 64K | 256K | 32K | 64K | 64K | 32K | 64K | 64K | 64K | 128K |
| **SRAM** | 10K | 10K | 20K | 20K | 32K | 10K | 20K | 20K | 10K | 20K | 20K | 20K | 64K |
| **GPIO** | 37 | 37 | 37 | 37 | 37 | 16 | 17 | 17 | 24 | 24 | 26 | 31 | 51 |
| **Temperature** | -40..85C | -40..85C | -40..85C | -40..85C | -40..85C | -40..85C | -40..85C | -40..85C | -40..85C | -40..85C | -40..85C | -40..105C | -40..85C |
| Advanced-control (16-bit) | 1 | 1 | 1 | 1 | - | 1(3) | 1(3) | 1(3) | 1(3) | 1(3) | 1 | 1 | 1 |
| Advanced-control TIM1 (16-bit) | - | - | - | - | 1 | - | - | - | - | - | - | - | - |
| General-purpose (16-bit) | 3 | 3 | 3 | 3 | - | 3(3) | 3(3) | 3(3) | 3 | 3 | 3 | 3 | 3 |
| General-purpose TIM2/3 (16-bit) | - | - | - | - | 2 | - | - | - | - | - | - | - | - |
| Timer Watchdog | 2 ( WWDG + IWDG ) | 2 ( WWDG + IWDG ) | 2 ( WWDG + IWDG ) | 2 ( WWDG + IWDG ) | 2(WWDG+IWDG) | 2 ( WWDG + IWDG ) | 2 ( WWDG + IWDG ) | 2 ( WWDG + IWDG ) | 2 ( WWDG + IWDG ) | 2 ( WWDG + IWDG ) | 2 ( WWDG + IWDG ) | 2 ( WWDG + IWDG ) | 2 ( WWDG + IWDG ) |
| General-purpose TIM4 (32-bit) | - | - | - | - | 1 | - | - | - | - | - | - | - | - |
| General-purpose (32-bit) | - | - | - | - | - | - | - | - | - | - | - | - | 1 |
| SysTick (64-bit) | Supported | Supported | Supported | Supported | - | Supported | Supported | Supported | Supported | Supported | Supported | Supported | Supported |
| RTC | Supported | Supported | Supported | Supported | √ | Supported | Supported | Supported | Supported | Supported | Supported | Supported | Supported |
| SysTick (32-bit) | - | - | - | - | √ | - | - | - | - | - | - | - | - |
| ADC/TKey (channel@unitcount) | 10@2 | 10@2 | 10@2 | 10@2 | - | 9@2 | 9@2 | 9@2 | 10@2 | 10@2 | 10@2 | 10@2 | 16@1 |
| OPA/CMP | 2 | 2 | 2 | 2 | - | 1 | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| ADC | - | - | - | - | 10+3 | - | - | - | - | - | - | - | - |
| USART/UART | 2 | 2 | 4 | 4 | - | 1 | 2 | 2 | 2 | 2 | 2 | 2 | 4 |
| TKEY | - | - | - | - | 10 | - | - | - | - | - | - | - | - |
| Communication interface SPI | 1 | 1 | 2 | 2 | - | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 2 |
| OPA | - | - | - | - | 2 | - | - | - | - | - | - | - | - |
| Communication interface I2C | 1 | 1 | 2 | 2 | - | - | 1 | 1 | 1 | 1 | 1 | 1 | 2 |
| Communication interface CAN | 1 | 1 | 1 | 1 | - | 1 | - | - | 1 | 1 | 1 | 1 | 1 |
| CMP | - | - | - | - | 2 | - | - | - | - | - | - | - | - |
| USBD | 1 | 1 | 1 | 1 | - | 1 | - | - | 1 | 1 | 1 | 1 | 1 |
| USBHD | 1 | 1 | 1 | 1 | - | - | 1 | 1 | - | 1 | - | 1 | 1 |
| USART | - | - | - | - | 8 | - | - | - | - | - | - | - | - |
| CPU clock speed | Max: 144MHz | Max: 144MHz | Max: 144MHz | Max: 144MHz | - | Max: 144MHz | Max: 144MHz | Max: 144MHz | Max: 144MHz | Max: 144MHz | Max: 144MHz | Max: 144MHz | Max: 144MHz |
| SPI | - | - | - | - | 2 | - | - | - | - | - | - | - | - |
| Rated voltage | 3.3V | 3.3V | 3.3V | 3.3V | 3.3V | 3.3V | 3.3V | 3.3V | 3.3V | 3.3V | 3.3V | 3.3V | 3.3V |
| I2C | - | - | - | - | 2 | - | - | - | - | - | - | - | - |
| Code FLASH, total (bytes) | 224K | 224K | 224K | 224K | - | 224K | 224K | 224K | 224K | 224K | 224K | 224K | 480K |
| CAN | - | - | - | - | 1 | - | - | - | - | - | - | - | - |
| QSPI | - | - | - | - | 1 | - | - | - | - | - | - | - | - |
| Ethernet | - | - | - | - | - | - | - | - | - | - | - | - | 10M |
| USBFS | - | - | - | - | 1 | - | - | - | - | - | - | - | - |
| CPU main frequency | - | - | - | - | 40MHz@Zero-wait; Max: 192MHz@Non-zero wait | - | - | - | - | - | - | - | - |

</details>

### CH32V208 product comparison

Only the 7 rows that differ between these 4 products; the other 16 are the same for all of them.

| | [CH32V208&#8203;CBU6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V208CBU6)&#8203;(QFN48) | [CH32V208&#8203;GBU6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V208GBU6)&#8203;(QFN28) | [CH32V208&#8203;RBT6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V208RBT6)&#8203;(LQFP64M) | [CH32V208&#8203;WBU6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V208WBU6)&#8203;(QFN68) |
|---|---|---|---|---|
| **GPIO** | 35 | 21 | 49 | 53 |
| ADC/TKey (channel@ unit count) | 10@1 | 8@1 | 16@1 | 16@1 |
| OPA | 2 | OPA2 | 2 | 2 |
| USART/UART | 4 | 2 | 4 | 4 |
| SPI | 2 | 1 | 2 | 2 |
| I2C | 2 | 1 | 2 | 2 |
| Ethernet | - | 10M | 10M | 10M |

<details><summary>All 23 rows</summary>

| | [CH32V208&#8203;CBU6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V208CBU6)&#8203;(QFN48) | [CH32V208&#8203;GBU6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V208GBU6)&#8203;(QFN28) | [CH32V208&#8203;RBT6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V208RBT6)&#8203;(LQFP64M) | [CH32V208&#8203;WBU6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V208WBU6)&#8203;(QFN68) |
|---|---|---|---|---|
| **Flash (zero-wait)** | 128K | 128K | 128K | 128K |
| **SRAM** | 64K | 64K | 64K | 64K |
| **GPIO** | 35 | 21 | 49 | 53 |
| **Temperature** | -40..85C | -40..85C | -40..85C | -40..85C |
| Advanced-control (16 bits) | 1 | 1 | 1 | 1 |
| General-purpose (16 bits) | 3 | 3 | 3 | 3 |
| General-purpose (32 bits) | 1 | 1 | 1 | 1 |
| Timer Watchdog | 2 | 2 | 2 | 2 |
| SysTick (64 bits) | Supported | Supported | Supported | Supported |
| RTC | Supported | Supported | Supported | Supported |
| ADC/TKey (channel@ unit count) | 10@1 | 8@1 | 16@1 | 16@1 |
| OPA | 2 | OPA2 | 2 | 2 |
| USART/UART | 4 | 2 | 4 | 4 |
| SPI | 2 | 1 | 2 | 2 |
| I2C | 2 | 1 | 2 | 2 |
| CAN | 1 | 1 | 1 | 1 |
| USBD | 1 | 1 | 1 | 1 |
| USBHD | 1 | 1 | 1 | 1 |
| BLE 5.3 | supported | supported | supported | supported |
| Ethernet | - | 10M | 10M | 10M |
| CPU clock speed | Max: 144MHz | Max: 144MHz | Max: 144MHz | Max: 144MHz |
| Rated voltage | 3.3V | 3.3V | 3.3V | 3.3V |
| Code FLASH, total (bytes) | 480K | 480K | 480K | 480K |

</details>

## Block diagrams

### CH32V203

<img src="image/system_CH32V203.png" alt="CH32V203 system block diagram" />

System block diagram from the [WCH product page](https://www.wch-ic.com/products/CH32V203.html).

<details><summary>Internal block diagram (datasheet)</summary>

<img src="image/architecture_CH32V203.png" alt="CH32V203 internal block diagram" />

</details>

### CH32V208

<img src="image/system_CH32V208.png" alt="CH32V208 system block diagram" />

System block diagram from the [WCH product page](https://www.wch-ic.com/products/CH32V208.html).

<details><summary>Internal block diagram (datasheet)</summary>

<img src="image/architecture_CH32V208.png" alt="CH32V208 internal block diagram" />

</details>

## Documents

| Document | Kind | English | 中文 |
|---|---|---|---|
| CH32V203DS0.PDF | datasheet | [page](https://www.wch-ic.com/downloads/CH32V203DS0_PDF.html) [mirror](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_en/CH32V203DS0.PDF) v3.0 | [page](https://www.wch.cn/downloads/CH32V203DS0_PDF.html) [mirror](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_zh/CH32V203DS0.PDF) v3.0 |
| CH32V208DS0.PDF | datasheet | [page](https://www.wch-ic.com/downloads/CH32V208DS0_PDF.html) [mirror](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_en/CH32V208DS0.PDF) v2.7 | [page](https://www.wch.cn/downloads/CH32V208DS0_PDF.html) [mirror](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_zh/CH32V208DS0.PDF) v2.7 |
| CH32FV2x_V3xRM.PDF | reference-manual | [page](https://www.wch-ic.com/downloads/CH32FV2x_V3xRM_PDF.html) [mirror](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_en/CH32FV2x_V3xRM.PDF) v2.5 | [page](https://www.wch.cn/downloads/CH32FV2x_V3xRM_PDF.html) [mirror](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_zh/CH32FV2x_V3xRM.PDF) v2.5 |
| CH32V20xEVT.ZIP | evt | - | [page](https://www.wch.cn/downloads/CH32V20xEVT_ZIP.html) [mirror](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT) v2.52 |

### Evaluation boards

- board-manual:en: [CH32V20x Evaluation Board Reference-EN.pdf](https://ch32-riscv-ug.github.io/CH32V20x/EVT/PUB/CH32V20x%20Evaluation%20Board%20Reference-EN.pdf)
- board-manual:zh: [CH32V20x评估板说明书.pdf](https://ch32-riscv-ug.github.io/CH32V20x/EVT/PUB/CH32V20x%E8%AF%84%E4%BC%B0%E6%9D%BF%E8%AF%B4%E6%98%8E%E4%B9%A6.pdf)
- schematic-pdf: [CH32V20xSCH.pdf](https://ch32-riscv-ug.github.io/CH32V20x/EVT/PUB/CH32V20xSCH.pdf)

16 board schematics under `EVT/PUB/SCHPCB/`: `CH32F&V208C-R0`, `CH32F&V208G-R0`, `CH32F&V208R-R0`, `CH32F&V208W-R0`, `CH32V203C6T6-R0`, `CH32V203C8T6-R0`, `CH32V203C8T6-R1`, `CH32V203C8U6-R0`, `CH32V203F6P6-R0`, `CH32V203F8P6-R0`, `CH32V203F8U6-R0`, `CH32V203G6U6-R0`, `CH32V203K6T6-R0`, `CH32V203K8T6-R0`, `CH32V203RBT6-R1`, `CH32V20xG8-R0`

## Packages & pinout drawings

Pinout drawings are in the datasheet (chapter *Pinouts*); each link opens at the page that carries the drawing:

| Package | Products | Datasheet | Outline |
|---|---|---|---|
| LQFP48 | CH32V203C6T6, CH32V203C8T6 | [en](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_en/CH32V203DS0.PDF#page=21) / [zh](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_zh/CH32V203DS0.PDF#page=15) | [drawing](https://raw.githubusercontent.com/ch32-riscv-ug/WCH-common/main/image/package_LQFP48.png) |
| QFN48X7 | CH32V203C6U6, CH32V203C8U6 | [en](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_en/CH32V203DS0.PDF#page=21) / [zh](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_zh/CH32V203DS0.PDF#page=15) | [drawing](https://raw.githubusercontent.com/ch32-riscv-ug/WCH-common/main/image/package_QFN48X7.png) |
| TSSOP20 | CH32V203F6P6 | [en](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_en/CH32V203DS0.PDF#page=22) / [zh](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_zh/CH32V203DS0.PDF#page=16) | [drawing](https://raw.githubusercontent.com/ch32-riscv-ug/WCH-common/main/image/package_TSSOP20.png) |
| TSSOP20 | CH32V203F8P6 | [en](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_en/CH32V203DS0.PDF#page=22) / [zh](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_zh/CH32V203DS0.PDF#page=16) | [drawing](https://raw.githubusercontent.com/ch32-riscv-ug/WCH-common/main/image/package_TSSOP20.png) |
| QFN20 | CH32V203F8U6 | [en](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_en/CH32V203DS0.PDF#page=22) / [zh](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_zh/CH32V203DS0.PDF#page=16) | [drawing](https://raw.githubusercontent.com/ch32-riscv-ug/WCH-common/main/image/package_QFN20.png) |
| QFN28 | CH32V203G6U6 | [en](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_en/CH32V203DS0.PDF#page=22) / [zh](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_zh/CH32V203DS0.PDF#page=16) | [drawing](https://raw.githubusercontent.com/ch32-riscv-ug/WCH-common/main/image/package_QFN28.png) |
| QSOP28 | CH32V203G8R6 | [en](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_en/CH32V203DS0.PDF#page=22) / [zh](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_zh/CH32V203DS0.PDF#page=15) | [drawing](https://raw.githubusercontent.com/ch32-riscv-ug/WCH-common/main/image/package_QSOP28.png) |
| LQFP32 | CH32V203K8T6 | [en](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_en/CH32V203DS0.PDF#page=21) / [zh](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_zh/CH32V203DS0.PDF#page=15) | [drawing](https://raw.githubusercontent.com/ch32-riscv-ug/WCH-common/main/image/package_LQFP32.png) |
| QFN32 | CH32V203K8U7 | [en](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_en/CH32V203DS0.PDF#page=22) / [zh](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_zh/CH32V203DS0.PDF#page=15) | [drawing](https://raw.githubusercontent.com/ch32-riscv-ug/WCH-common/main/image/package_QFN32.png) |
| LQFP64M | CH32V203RBT6 | [en](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_en/CH32V203DS0.PDF#page=21) / [zh](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_zh/CH32V203DS0.PDF#page=15) | [drawing](https://raw.githubusercontent.com/ch32-riscv-ug/WCH-common/main/image/package_LQFP64M.png) |
| QFN48 | CH32V208CBU6 | [en](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_en/CH32V208DS0.PDF#page=18) / [zh](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_zh/CH32V208DS0.PDF#page=15) | [drawing](https://raw.githubusercontent.com/ch32-riscv-ug/WCH-common/main/image/package_QFN48.png) |
| QFN28 | CH32V208GBU6 | [en](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_en/CH32V208DS0.PDF#page=18) / [zh](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_zh/CH32V208DS0.PDF#page=15) | [drawing](https://raw.githubusercontent.com/ch32-riscv-ug/WCH-common/main/image/package_QFN28.png) |
| LQFP64M | CH32V208RBT6 | [en](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_en/CH32V208DS0.PDF#page=18) / [zh](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_zh/CH32V208DS0.PDF#page=15) | [drawing](https://raw.githubusercontent.com/ch32-riscv-ug/WCH-common/main/image/package_LQFP64M.png) |
| QFN68 | CH32V208WBU6 | [en](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_en/CH32V208DS0.PDF#page=18) / [zh](https://ch32-riscv-ug.github.io/CH32V20x/datasheet_zh/CH32V208DS0.PDF#page=15) | [drawing](https://raw.githubusercontent.com/ch32-riscv-ug/WCH-common/main/image/package_QFN68.png) |

## Pin maps & alternate functions

> [!NOTE]
> These are the **pin-table superset**: the datasheet prints one pad table for every product that shares a pinout, so a pad row does not mean this part has the peripheral. Use the product comparison table above for what a given part number contains.

### CH32V203 pin map

Pin functions (filterable): [ALL](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203) [ADC](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203&features=ADC) [I2C](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203&features=I2C) [SPI](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203&features=SPI) [SYS](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203&features=SYS) [TIM](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203&features=TIM) [UART](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203&features=UART) [USB](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203&features=USB)

<details><summary><b>CH32V203 pin map</b> (73 pads x 13 products)</summary>

| Pin name | Type | [CH32V203&#8203;C6T6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203C6T6)&#8203;(LQFP48) | [CH32V203&#8203;C6U6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203C6U6)&#8203;(QFN48X7) | [CH32V203&#8203;C8T6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203C8T6)&#8203;(LQFP48) | [CH32V203&#8203;C8U6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203C8U6)&#8203;(QFN48X7) | [CH32V203&#8203;CCT6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203CCT6)&#8203;(LQFP48) | [CH32V203&#8203;F6P6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203F6P6)&#8203;(TSSOP20) | [CH32V203&#8203;F8P6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203F8P6)&#8203;(TSSOP20) | [CH32V203&#8203;F8U6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203F8U6)&#8203;(QFN20) | [CH32V203&#8203;G6U6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203G6U6)&#8203;(QFN28) | [CH32V203&#8203;G8R6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203G8R6)&#8203;(QSOP28) | [CH32V203&#8203;K8T6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203K8T6)&#8203;(LQFP32) | [CH32V203&#8203;K8U7](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203K8U7)&#8203;(QFN32) | [CH32V203&#8203;RBT6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V203RBT6)&#8203;(LQFP64M) | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PA1 | I/O/A | 11 | 11 | 11 | 11 | 11 | 7 | 7 | 2 | 7 | 10 | 7 | 7 | 15 |  |
| PA2 | I/O/A | 12 | 12 | 12 | 12 | 12 | 8 | 8 | 3 | 8 | 11 | 8 | 8 | 16 | UART TX (USART2) |
| PA3 | I/O/A | 13 | 13 | 13 | 13 | 13 | 9 | 9 | 4 | 9 | 12 | 9 | 9 | 17 | UART RX (USART2) |
| PA4 | I/O/A | 14 | 14 | 14 | 14 | 14 | 10 | 11 | 5 | 10 | 15 | 10 | 10 | 20 |  |
| PA5 | I/O/A | 15 | 15 | 15 | 15 | 15 | 11 | 12 | 6 | 11 | 16 | 11 | 11 | 21 |  |
| PA6 | I/O/A | 16 | 16 | 16 | 16 | 16 | 12 | 10 | 20 | 12 | 13 | 12 | 12 | 22 |  |
| PA7 | I/O/A | 17 | 17 | 17 | 17 | 17 | 13 | 13 | 7 | 13 | 17 | 13 | 13 | 23 |  |
| PA8 | I/O | 29 | 29 | 29 | 29 | 29 | - | 18 | 14 | - | 24 | 18 | 18 | 41 |  |
| PA9 | I/O | 30 | 30 | 30 | 30 | 30 | - | 19 | 15 | 18 | 25 | 19 | 19 | 42 | UART TX (USART1) |
| PA10 | I/O | 31 | 31 | 31 | 31 | 31 | - | 20 | 18 | 19 | 26 | 20 | 20 | 43 | UART RX (USART1) |
| PA11 | I/O/A | 32 | 32 | 32 | 32 | 32 | 17 | - | 17 | 19 | 27 | 21 | 21 | 44 |  |
| PA12 | I/O/A | 33 | 33 | 33 | 33 | 33 | 18 | - | 16 | 20 | 28 | 22 | 22 | 45 |  |
| PA13 | I/O | 34 | 34 | 34 | 34 | 34 | 19 | 1 | 16 | 21 | 28 | 23 | 23 | 46 | SWDIO |
| PA14 | I/O | 37 | 37 | 37 | 37 | 37 | 20 | 2 | 17 | 22 | 1 | 24 | 24 | 49 | SWCLK |
| PA15 | I/O | 38 | 38 | 38 | 38 | 38 | - | - | - | 23 | - | 25 | 25 | 50 |  |
| PB0 | I/O/A | 18 | 18 | 18 | 18 | 18 | - | 14 | 8 | 14 | 14 | 14 | 14 | 26 | UART TX (USART4) |
| PB1 | I/O/A | 19 | 19 | 19 | 19 | 19 | 14 | - | 9 | 15 | 20 | 15 | 15 | 27 | UART RX (USART4) |
| PB2 | I/O | 20 | 20 | 20 | 20 | 20 | - | - | - | - | - | - | 16 | 28 |  |
| PB3 | I/O | 39 | 39 | 39 | 39 | 39 | - | - | - | 24 | - | 26 | 26 | 55 |  |
| PB4 | I/O | 40 | 40 | 40 | 40 | 40 | - | - | - | 25 | - | 27 | 27 | 56 |  |
| PB5 | I/O | 41 | 41 | 41 | 41 | 41 | - | - | - | 26 | 1 | 28 | 28 | 57 |  |
| PB6 | I/O | 42 | 42 | 42 | 42 | 42 | - | 1 | - | 27 | 2 | 29 | 29 | 58 |  |
| PB7 | I/O | 43 | 43 | 43 | 43 | 43 | - | 2 | - | 28 | 3 | 30 | 30 | 59 |  |
| PB8 | I/O/A | 45 | 45 | 45 | 45 | 45 | 1 | - | - | 1 | 5 | 31 | 32 | 61 |  |
| PB9 | I/O/A | 46 | 46 | 46 | 46 | 46 | - | - | - | - | - | - | 31 | 62 |  |
| PB10 | I/O/A | 21 | 21 | 21 | 21 | 21 | - | - | 10 | - | 18 | - | - | 29 | UART TX (USART3) |
| PB11 | I/O/A | 22 | 22 | 22 | 22 | 22 | - | - | 11 | - | 19 | - | - | 30 | UART RX (USART3) |
| PB12 | I/O/A | 25 | 25 | 25 | 25 | 25 | - | - | - | - | 20 | - | - | 33 |  |
| PB13 | I/O/A | 26 | 26 | 26 | 26 | 26 | - | 15 | - | - | 21 | - | - | 34 |  |
| PB14 | I/O/A | 27 | 27 | 27 | 27 | 27 | - | 16 | 12 | - | 22 | - | - | 35 |  |
| PB15 | I/O/A | 28 | 28 | 28 | 28 | 28 | - | 17 | 13 | - | 23 | - | 17 | 36 |  |
| PC0 | I/O/A | - | - | - | - | - | - | - | - | - | - | - | - | 8 |  |
| PC1 | I/O/A | - | - | - | - | - | - | - | - | - | - | - | - | 9 |  |
| PC2 | I/O/A | - | - | - | - | - | - | - | - | - | - | - | - | 10 |  |
| PC3 | I/O/A | - | - | - | - | - | - | - | - | - | - | - | - | 11 |  |
| PC4 | I/O/A | - | - | - | - | - | - | - | - | - | - | - | - | 24 |  |
| PC5 | I/O/A | - | - | - | - | - | - | - | - | - | - | - | - | 25 |  |
| PC6 | I/O/A | - | - | - | - | - | - | - | - | - | - | - | - | 37 |  |
| PC7 | I/O/A | - | - | - | - | - | - | - | - | - | - | - | - | 38 |  |
| PC8 | I/O/A | - | - | - | - | - | - | - | - | - | - | - | - | 39 |  |
| PC9 | I/O/A | - | - | - | - | - | - | - | - | - | - | - | - | 40 |  |
| PC10 | I/O | - | - | - | - | - | - | - | - | - | - | - | - | 51 |  |
| PC11 | I/O | - | - | - | - | - | - | - | - | - | - | - | - | 52 |  |
| PC12 | I/O | - | - | - | - | - | - | - | - | - | - | - | - | 53 |  |
| PD0 | I/O | - | - | - | - | 5 | - | - | - | - | - | - | - | - |  |
| PD1 | I/O | - | - | - | - | 6 | - | - | - | - | - | - | - | - |  |
| PD2 | I/O | - | - | - | - | - | - | - | - | - | - | - | - | 54 |  |
| BOOT0 | I | 44 | 44 | 44 | 44 | 44 | 1 | - | - | 1 | 4 | 31 | 31 | 60 |  |
| BOOT1 | I | - | - | - | - | 20 | - | - | - | - | - | - | - | - |  |
| NC |  | - | - | - | - | - | - | - | - | - | - | - | - | 47/48 |  |
| NRST | I | 7 | 7 | 7 | 7 | 7 | 4 | 5 | - | 4 | 8 | 4 | - | 7 |  |
| OSC_IN | I/A | 5 | 5 | 5 | 5 | 5 | 2 | - | - | 2 | - | 2 | 4 | 5 | OSC |
| OSC_OUT | O/A | 6 | 6 | 6 | 6 | 6 | 3 | - | - | 3 | - | 3 | 5 | 6 | OSC |
| PA0-WKUP | I/O/A | 10 | 10 | 10 | 10 | 10 | 6 | 6 | 1 | 6 | 9 | 6 | 6 | 14 |  |
| PC13-TAMPER-RTC | I/O | 2 | 2 | 2 | 2 | 2 | - | - | - | - | - | - | - | 2 |  |
| PC14-OSC32_IN | I/O/A | 3 | 3 | 3 | 3 | 3 | - | - | - | - | - | - | 2 | 3 | OSC |
| PC15-OSC32_OUT | I/O/A | 4 | 4 | 4 | 4 | 4 | - | - | - | - | - | - | 3 | 4 | OSC |
| VBAT | P | 1 | 1 | 1 | 1 | 1 | - | - | - | - | - | - | - | 1 |  |
| VDD | P | - | - | - | - | - | 16 | 4 | 19 | 17 | 6 | 1/17 | 1 | - |  |
| VDDA | P | 9 | 9 | 9 | 9 | 9 | 5 | - | - | 5 | - | 5 | - | 13 |  |
| VDD_2 | P | 36 | 36 | 36 | 36 | - | - | - | - | - | - | - | - | - |  |
| VDD_IO_1 | P | 24 | 24 | 24 | 24 | - | - | - | - | - | - | - | - | 32 |  |
| VDD_IO_3 | P | 48 | 48 | 48 | 48 | - | - | - | - | - | - | - | - | 64 |  |
| VDD_IO_4 | P | - | - | - | - | - | - | - | - | - | - | - | - | 19 |  |
| VDD_VIO_1 | P | - | - | - | - | 24 | - | - | - | - | - | - | - | - |  |
| VDD_VIO_2 | P | - | - | - | - | 36 | - | - | - | - | - | - | - | - |  |
| VDD_VIO_3 | P | - | - | - | - | 48 | - | - | - | - | - | - | - | - |  |
| VSS | P | EP | EP | EP | EP | - | 15 | 3 | - | 16/EP | 7 | 16/32 | EP | - |  |
| VSSA | P | 8 | 8 | 8 | 8 | 8 | - | - | - | - | - | - | - | 12 |  |
| VSS_1 | P | 23 | 23 | 23 | 23 | 23 | - | - | - | - | - | - | - | 31 |  |
| VSS_2 | P | 35 | 35 | 35 | 35 | 35 | - | - | - | - | - | - | - | - |  |
| VSS_3 | P | 47 | 47 | 47 | 47 | 47 | - | - | - | - | - | - | - | 63 |  |
| VSS_4 | P | - | - | - | - | - | - | - | - | - | - | - | - | 18 |  |

</details>

<details><summary><b>CH32V203 alternate functions</b></summary>

| Pad | default | (no route stated) | af-0 | af-1 | af-2 | af-3 | af-4 | af-5 | af-6 | af-7 | remap-1 | remap-2 | remap-3 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PA1 | ADC_IN1, TIM2_CH2, TIM5_CH2, USART2_RTS | - | - | TIM2_CH2 | USART2_RTS | - | - | QSPI_SIO3 | - | - | - | TIM2_CH2 | - |
| PA2 | ADC_IN2, CMP1_CHP0, OPA2_OUT0, OPA2_OUT2, TIM2_CH3, TIM5_CH3, USART2_TX | - | - | TIM2_CH3 | USART2_TX | - | - | QSPI_SIO0 | - | - | TIM2_CH3 | - | - |
| PA3 | ADC_IN3, OPA1_OUT0, OPA1_OUT2, TIM2_CH4, TIM5_CH4, USART2_RX | - | - | TIM2_CH4 | USART2_RX | - | - | QSPI_SIO1 | - | - | TIM2_CH4 | - | - |
| PA4 | ADC_IN4, OPA2_OUT1, SPI1_NSS, USART2_CK | - | - | - | USART2_CK | - | - | SPI1_NSS | - | - | - | - | - |
| PA5 | ADC_IN5, OPA2_CH1N, OPA2_CHN1, SPI1_SCK | - | - | - | USART1_CTS | USART1_CK | USART7_CK | SPI1_SCK | - | - | USART4_TX | - | - |
| PA6 | ADC_IN6, OPA1_CH1N, OPA1_CHN1, SPI1_MISO, TIM3_CH1 | - | TIM1_BK | TIM3_CH1 | USART1_TX | USART7_TX | USART7_CTS | SPI1_MISO | - | - | TIM1_BKIN, USART4_CK | - | - |
| PA7 | ADC_IN7, OPA2_CH1P, OPA2_CHP1, SPI1_MOSI, TIM3_CH2 | - | TIM1_CH1N | TIM3_CH2 | USART1_RX | USART7_RX | USART7_RTS | SPI1_MOSI | - | - | TIM1_CH1N, USART4_CTS | - | - |
| PA8 | CMP2_CHP1, MCO, TIM1_CH1, USART1_CK | - | TIM1_CH1 | - | USART1_CK | USART1_RX | - | - | MCO | - | TIM1_CH1, USART1_CK | - | - |
| PA9 | CMP2_CHN0, TIM1_CH2, USART1_TX | - | TIM1_CH2 | - | USART1_TX | USART1_RTS | - | - | - | - | TIM1_CH2 | - | - |
| PA10 | TIM1_CH3, USART1_RX | - | TIM1_CH3 | - | USART1_RX | USART1_CK | - | - | - | - | TIM1_CH3 | - | - |
| PA11 | CAN1_RX, TIM1_CH4, USART1_CTS, USBDM, USBFS_DM | - | TIM1_CH4 | - | USART1_CTS | USART1_TX | - | - | CAN_RX | - | TIM1_CH4, USART1_CTS | - | - |
| PA12 | CAN1_TX, TIM1_ETR, USART1_RTS, USBDP, USBFS_DP | - | TIM1_ETR | CMP2_OUT | USART1_RTS | USART6_TX | - | QSPI_SCK | CAN_TX | - | TIM1_ETR, USART1_RTS | - | - |
| PA13 | SWDIO | PA13 | TIM1_CH1N | TIM2_CH3 | USART3_TX | - | - | - | - | I2C1_SDA | - | - | - |
| PA14 | SWCLK | PA14 | TIM1_CH2N | TIM2_CH4 | USART8_TX | USART3_RX | USART4_TX | - | - | I2C1_SCL | - | - | - |
| PA15 | - | - | TIM1_CH3N | TIM2_CH1_ETR | USART8_RX | USART8_CK | USART4_RX | SPI1_NSS | - | - | SPI1_NSS, TIM2_CH1, TIM2_ETR, USART4_RTS | - | TIM2_CH1, TIM2_ETR |
| PB0 | ADC_IN8, OPA1_CH1P, OPA1_CHP1, TIM3_CH3, USART4_TX | - | TIM1_CH2N | TIM3_CH3 | USART4_TX | USART8_CTS | - | QSPI_SCSN | - | - | TIM1_CH2N, UART4_TX | TIM3_CH3 | - |
| PB1 | ADC_IN9, CMP1_CHN0, OPA1_OUT1, TIM3_CH4, USART4_RX | - | TIM1_CH3N | TIM3_CH4 | USART4_RX | USART8_RTS | - | QSPI_SCSXN | - | - | TIM1_CH3N, UART4_RX | TIM3_CH4 | - |
| PB2 | CMP1_CHP1, USART4_CK | - | - | - | - | USART5_TX | - | QSPI_SCK | - | - | - | - | - |
| PB3 | CMP1_CHN1, USART4_CTS | - | - | TIM2_CH2 | - | USART5_RX | - | SPI1_SCK | - | - | SPI1_SCK, TIM2_CH2 | - | TIM2_CH2 |
| PB4 | USART4_RTS | - | - | TIM3_CH1 | USART5_TX | USART5_CTS | USART1_RTS | SPI1_MISO | - | - | SPI1_MISO | TIM3_CH1 | - |
| PB5 | I2C1_SMBA, OPA1_CHP0 | - | - | TIM3_CH2 | USART5_RX | USART5_RTS | USART1_CTS | SPI1_MOSI | - | I2C1_SMBA | SPI1_MOSI, USART4_RX | TIM3_CH2 | - |
| PB6 | I2C1_SCL, TIM4_CH1, USBFS_DM | - | TIM1_CH1 | TIM4_CH1 | USART1_TX | - | - | QSPI_SCSN | - | I2C1_SCL | USART1_TX | - | - |
| PB7 | I2C1_SDA, TIM4_CH2, USBFS_DP | - | TIM1_CH2 | TIM4_CH2 | USART1_RX | - | - | - | - | I2C1_SDA | USART1_RX | - | - |
| PB8 | CMP2_CHP0, TIM4_CH3 | - | TIM1_CH3 | TIM4_CH3 | USART6_TX | USART4_RTS | USART6_RTS | QSPI_SIOX0 | CAN_RX | I2C1_SCL | I2C1_SCL | CAN1_RX | - |
| PB9 | TIM4_CH4 | - | TIM1_BK | TIM4_CH4 | USART6_RX | USART4_CTS | USART6_CTS | QSPI_SIOX1 | CAN_TX | I2C1_SDA | I2C1_SDA | CAN1_TX | - |
| PB10 | I2C2_SCL, OPA2_CH0N, OPA2_CHN0, USART3_TX | - | - | TIM2_CH3 | USART3_TX | - | - | QSPI_SIOX2 | - | I2C2_SCL | - | TIM2_CH3 | TIM2_CH3 |
| PB11 | CMP2_CHN1, I2C2_SDA, OPA1_CH0N, OPA1_CHN0, USART3_RX | - | - | TIM2_CH4 | USART3_RX | - | - | QSPI_SIOX3 | - | I2C2_SDA | - | TIM2_CH4 | TIM2_CH4 |
| PB12 | I2C2_SMBA, OPA1_CHP2, SPI2_NSS, TIM1_BKIN, USART3_CK | - | TIM1_BK | CMP1_OUT | USART3_CK | USART4_CTS | - | SPI2_NSS | - | I2C2_SMBA | - | - | - |
| PB13 | OPA1_CHNVB, SPI2_SCK, TIM1_CH1N, USART3_CTS | - | TIM1_CH1N | - | USART3_CTS | - | - | SPI2_SCK | - | - | USART3_CTS | - | - |
| PB14 | OPA2_CH0P, OPA2_CHP0, SPI2_MISO, TIM1_CH2N, USART3_RTS | - | TIM1_CH2N | - | USART3_RTS | - | - | SPI2_MISO | - | - | USART3_RTS | - | - |
| PB15 | OPA1_CH0P, OPA2_CHNVB, SPI2_MOSI, TIM1_CH3N | - | TIM1_CH3N | - | USART1_TX | USART4_RTS | USART6_CK | SPI2_MOSI | - | - | - | - | - |
| PC0 | ADC_IN10 | - | - | - | - | - | - | - | - | - | - | - | - |
| PC1 | ADC_IN11 | - | - | - | - | - | - | - | - | - | - | - | - |
| PC2 | ADC_IN12 | - | - | - | - | - | - | - | - | - | - | - | - |
| PC3 | ADC_IN13 | - | - | - | - | - | - | - | - | - | - | - | - |
| PC4 | ADC_IN14 | - | - | - | - | - | - | - | - | - | - | - | - |
| PC5 | ADC_IN15 | - | - | - | - | - | - | - | - | - | - | - | - |
| PC6 | ETH_RXP | - | - | - | - | - | - | - | - | - | - | - | TIM3_CH1 |
| PC7 | ETH_RXN | - | - | - | - | - | - | - | - | - | - | - | TIM3_CH2 |
| PC8 | ETH_TXP | - | - | - | - | - | - | - | - | - | - | - | TIM3_CH3 |
| PC9 | ETH_TXN | - | - | - | - | - | - | - | - | - | - | - | TIM3_CH4 |
| PC10 | UART4_TX | - | - | - | - | - | - | - | - | - | USART3_TX | - | - |
| PC11 | UART4_RX | - | - | - | - | - | - | - | - | - | USART3_RX | - | - |
| PC12 | - | - | - | - | - | - | - | - | - | - | USART3_CK | - | - |
| PD0 | - | - | - | - | - | USART4_CK | - | - | CAN_RX | - | - | - | - |
| PD1 | - | - | - | - | - | USART8_CK | - | - | CAN_TX | - | - | - | - |
| PD2 | TIM3_ETR | - | - | - | - | - | - | - | - | - | - | TIM3_ETR | TIM3_ETR |
| OSC_IN | - | PD0 | - | - | - | - | - | - | - | - | - | - | - |
| OSC_OUT | - | PD1 | - | - | - | - | - | - | - | - | - | - | - |
| PA0-WKUP | ADC_IN0, TIM2_CH1, TIM2_ETR, TIM5_CH1, USART2_CTS, WKUP | - | TIM1_ETR | TIM2_CH1_ETR | USART2_CTS | - | - | QSPI_SIO2 | - | - | - | TIM2_CH1, TIM2_ETR | - |
| PC13-TAMPER-RTC | RTC, TAMPER, TAMPER-RTC | - | TIM1_CH4 | - | - | - | - | - | - | I2C2_SCL | - | - | - |
| PC14-OSC32_IN | OSC32_IN | - | - | - | - | - | - | - | - | I2C2_SDA | - | - | - |
| PC15-OSC32_OUT | OSC32_OUT | - | - | - | - | - | - | - | - | I2C2_SMBA | - | - | - |

</details>

### CH32V208 pin map

Pin functions (filterable): [ALL](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V208) [ADC](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V208&features=ADC) [I2C](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V208&features=I2C) [SPI](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V208&features=SPI) [SYS](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V208&features=SYS) [TIM](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V208&features=TIM) [UART](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V208&features=UART) [USB](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V208&features=USB)

<details><summary><b>CH32V208 pin map</b> (75 pads x 4 products)</summary>

| Pin name | Type | [CH32V208&#8203;CBU6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V208CBU6)&#8203;(QFN48) | [CH32V208&#8203;GBU6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V208GBU6)&#8203;(QFN28) | [CH32V208&#8203;RBT6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V208RBT6)&#8203;(LQFP64M) | [CH32V208&#8203;WBU6](https://ch32-riscv-ug.github.io/ch32-device-data/pins.html?chip=CH32V208WBU6)&#8203;(QFN68) | Notes |
|---|---|---|---|---|---|---|
| PA1 | I/O/A | 10 | 6 | 15 | 15 |  |
| PA2 | I/O/A | 11 | 7 | 16 | 16 | UART TX (USART2) |
| PA3 | I/O/A | 12 | 8 | 17 | 19 | UART RX (USART2) |
| PA4 | I/O/A | 13 | 9 | 20 | 20 |  |
| PA5 | I/O/A | 14 | 10 | 21 | 21 |  |
| PA6 | I/O/A | 15 | 11 | 22 | 22 |  |
| PA7 | I/O/A | 16 | 12 | 23 | 23 |  |
| PA8 | I/O | 27 | - | 41 | 43 |  |
| PA9 | I/O | 28 | - | 42 | 44 | UART TX (USART1) |
| PA10 | I/O | 29 | - | 43 | 45 | UART RX (USART1) |
| PA11 | I/O/A | 30 | 18 | 44 | 46 |  |
| PA12 | I/O/A | 31 | 19 | 45 | 47 |  |
| PA13 | I/O | 32 | 20 | 46 | 48 | SWDIO |
| PA14 | I/O | 36 | 23 | 49 | 52 | SWCLK |
| PA15 | I/O | 37 | - | 50 | 53 |  |
| PB0 | I/O/A | 17 | - | 26 | 26 |  |
| PB1 | I/O/A | 18 | - | 27 | 27 |  |
| PB2 | I/O | 19 | - | 28 | 28 |  |
| PB3 | I/O | 38 | - | 55 | 58 |  |
| PB4 | I/O | 39 | - | 56 | 59 |  |
| PB5 | I/O | 40 | - | 57 | 60 |  |
| PB6 | I/O | 41 | 24 | 58 | 61 |  |
| PB7 | I/O | 42 | 25 | 59 | 62 |  |
| PB8 | I/O/A | 44 | 26 | 61 | 64 |  |
| PB9 | I/O/A | 45 | - | 62 | 65 |  |
| PB10 | I/O/A | 20 | - | 29 | 29 | UART TX (USART3) |
| PB11 | I/O/A | 21 | - | 30 | 30 | UART RX (USART3) |
| PB12 | I/O/A | 23 | - | 33 | 35 |  |
| PB13 | I/O/A | 24 | - | 34 | 36 |  |
| PB14 | I/O/A | 25 | - | 35 | 37 |  |
| PB15 | I/O/A | 26 | - | 36 | 38 |  |
| PC0 | I/O/A | - | - | 9 | 9 |  |
| PC1 | I/O/A | - | - | 10 | 10 |  |
| PC2 | I/O/A | - | - | 11 | 11 |  |
| PC3 | I/O/A | - | - | 12 | 12 |  |
| PC4 | I/O/A | - | - | 24 | 24 |  |
| PC5 | I/O/A | - | - | 25 | 25 |  |
| PC6 | I/O | - | 14 | 37 | 39 |  |
| PC7 | I/O | - | 15 | 38 | 40 |  |
| PC8 | I/O | - | 16 | 39 | 41 |  |
| PC9 | I/O | - | 17 | 40 | 42 |  |
| PC10 | I/O | - | - | 51 | 54 |  |
| PC11 | I/O | - | - | 52 | 55 |  |
| PC12 | I/O | - | - | 53 | 56 |  |
| PD2 | I/O | - | - | 54 | 57 |  |
| PD3 | I/O | - | - | - | 66 |  |
| PD4 | I/O | - | - | - | 18 |  |
| PD5 | I/O | - | - | - | 33 |  |
| PD6 | I/O | - | - | - | 34 |  |
| ANT | A | 34 | 22 | 48 | 51 |  |
| BOOT0 | I | 43 | 26 | 60 | 63 |  |
| NRST | I | 7 | - | 8 | 8 |  |
| OSC_IN | I/A | 5 | 2 | 6 | 6 | OSC |
| OSC_OUT | O/A | 6 | 3 | 7 | 7 | OSC |
| PA0-WKUP | I/O/A | 9 | 5 | 14 | 14 |  |
| PC13-TAMPER-RTC | I/O | 1 | - | 2 | 2 |  |
| PC14-OSC32_IN | I/O/A | 2 | 28 | 3 | 3 | OSC |
| PC15-OSC32_OUT | I/O/A | 3 | 1 | 4 | 4 | OSC |
| VBAT | P | 48 | - | 1 | 1 |  |
| VDDA | P | 8 | 4 | 13 | 13 |  |
| VDD_1 | P | - | - | - | 32 |  |
| VDD_3 | P | - | - | - | 68 |  |
| VDD_IO_1 | P | 22 | 13 | 32 | - |  |
| VDD_IO_3 | P | 47 | 27 | 64 | - |  |
| VDD_IO_4 | P | - | - | 19 | - |  |
| VINTA | P | 33 | 21 | 47 | 50 |  |
| VIO_1 | P | - | - | - | 31 |  |
| VIO_3 | P | - | - | - | 67 |  |
| VIO_4 | P | - | - | - | 17 |  |
| VSS | P | EP | EP | - | EP |  |
| VSSA | P | 4 | - | 5 | 5 |  |
| VSS_1 | P | - | - | 31 | - |  |
| VSS_2 | P | 35 | - | - | 49 |  |
| VSS_3 | P | 46 | - | 63 | - |  |
| VSS_4 | P | - | - | 18 | - |  |

</details>

<details><summary><b>CH32V208 alternate functions</b></summary>

| Pad | default | (no route stated) | remap-1 | remap-2 | remap-3 |
|---|---|---|---|---|---|
| PA1 | ADC_IN1, TIM2_CH2, TIM5_CH2, USART2_RTS | - | - | TIM2_CH2 | - |
| PA2 | ADC_IN2, OPA2_OUT0, TIM2_CH3, TIM5_CH3, USART2_TX | - | TIM2_CH3 | - | - |
| PA3 | ADC_IN3, OPA1_OUT0, TIM2_CH4, TIM5_CH4, USART2_RX | - | TIM2_CH4 | - | - |
| PA4 | ADC_IN4, OPA2_OUT1, SPI1_NSS, USART2_CK | - | - | - | - |
| PA5 | ADC_IN5, OPA2_CH1N, SPI1_SCK | - | - | - | - |
| PA6 | ADC_IN6, OPA1_CH1N, SPI1_MISO, TIM3_CH1 | - | TIM1_BKIN | - | - |
| PA7 | ADC_IN7, OPA2_CH1P, SPI1_MOSI, TIM3_CH2 | - | TIM1_CH1N | - | - |
| PA8 | MCO, TIM1_CH1, USART1_CK | - | TIM1_CH1, USART1_CK | - | - |
| PA9 | TIM1_CH2, USART1_TX | - | TIM1_CH2 | - | - |
| PA10 | TIM1_CH3, USART1_RX | - | TIM1_CH3 | - | - |
| PA11 | CAN1_RX, TIM1_CH4, USART1_CTS, USBDM | - | TIM1_CH4, USART1_CTS | - | - |
| PA12 | CAN1_TX, TIM1_ETR, USART1_RTS, USBDP | - | TIM1_ETR, USART1_RTS | - | - |
| PA13 | - | PA13 | - | - | - |
| PA14 | - | PA14 | - | - | - |
| PA15 | - | - | SPI1_NSS, TIM2_CH1, TIM2_ETR | - | TIM2_CH1, TIM2_ETR |
| PB0 | ADC_IN8, OPA1_CH1P, TIM3_CH3 | - | TIM1_CH2N, UART4_TX | TIM3_CH3 | - |
| PB1 | ADC_IN9, OPA1_OUT1, TIM3_CH4 | - | TIM1_CH3N, UART4_RX | TIM3_CH4 | - |
| PB3 | - | - | SPI1_SCK, TIM2_CH2 | - | TIM2_CH2 |
| PB4 | - | - | SPI1_MISO | TIM3_CH1 | - |
| PB5 | I2C1_SMBA | - | SPI1_MOSI | TIM3_CH2 | - |
| PB6 | I2C1_SCL, TIM4_CH1, USBFS_DM | - | USART1_TX | - | - |
| PB7 | I2C1_SDA, TIM4_CH2, USBFS_DP | - | USART1_RX | - | - |
| PB8 | TIM4_CH3 | - | I2C1_SCL | CAN1_RX | - |
| PB9 | TIM4_CH4 | - | I2C1_SDA | CAN1_TX | - |
| PB10 | I2C2_SCL, OPA2_CH0N, USART3_TX | - | - | TIM2_CH3 | TIM2_CH3 |
| PB11 | I2C2_SDA, OPA1_CH0N, USART3_RX | - | - | TIM2_CH4 | TIM2_CH4 |
| PB12 | I2C2_SMBA, SPI2_NSS, TIM1_BKIN, USART3_CK | - | - | - | - |
| PB13 | SPI2_SCK, TIM1_CH1N, USART3_CTS | - | USART3_CTS | - | - |
| PB14 | OPA2_CH0P, SPI2_MISO, TIM1_CH2N, USART3_RTS | - | USART3_RTS | - | - |
| PB15 | OPA1_CH0P, SPI2_MOSI, TIM1_CH3N | - | - | - | - |
| PC0 | ADC_IN10 | - | - | - | - |
| PC1 | ADC_IN11 | - | - | - | - |
| PC2 | ADC_IN12 | - | - | - | - |
| PC3 | ADC_IN13 | - | - | - | - |
| PC4 | ADC_IN14 | - | - | - | - |
| PC5 | ADC_IN15 | - | - | - | - |
| PC6 | ETH_RXP | - | - | - | TIM3_CH1 |
| PC7 | ETH_RXN | - | - | - | TIM3_CH2 |
| PC8 | ETH_TXP | - | - | - | TIM3_CH3 |
| PC9 | ETH_TXN | - | - | - | TIM3_CH4 |
| PC10 | UART4_TX | - | USART3_TX | - | - |
| PC11 | UART4_RX | - | USART3_RX | - | - |
| PC12 | - | - | USART3_CK | - | - |
| PD2 | TIM3_ETR | - | - | TIM3_ETR | TIM3_ETR |
| PA0-WKUP | ADC_IN0, TIM2_CH1, TIM2_ETR, TIM5_CH1, USART2_CTS, WKUP | - | - | TIM2_CH1, TIM2_ETR | - |
| PC13-TAMPER-RTC | TAMPER-RTC | - | - | - | - |
| PC14-OSC32_IN | OSC32_IN | - | - | - | - |
| PC15-OSC32_OUT | OSC32_OUT | - | - | - | - |

</details>

<details><summary><b>Remap selectors (AFIO)</b></summary>

| Series | Field | Register | Bits | Values | Reset |
|---|---|---|---|---|---|
| CH32V203 | CAN_REMAP | PCFR1 | PCFR1:13;PCFR1:14 | 0;2;3 | 0 |
| CH32V203 | I2C1_REMAP | PCFR1 | PCFR1:1 | 0;1 | 0 |
| CH32V203 | SPI1_REMAP | PCFR1 | PCFR1:0 | 0;1 | 0 |
| CH32V203 | TIM1_REMAP | PCFR1 | PCFR1:6;PCFR1:7 | 0;1;3 | 0 |
| CH32V203 | TIM2_REMAP | PCFR1 | PCFR1:8;PCFR1:9 | 0;1;2;3 | 0 |
| CH32V203 | TIM3_REMAP | PCFR1 | PCFR1:10;PCFR1:11 | 0;2;3 | 0 |
| CH32V203 | TIM4_REMAP | PCFR1 | PCFR1:12 | 0;1 | 0 |
| CH32V203 | TIM5CH4_RM | PCFR1 | PCFR1:16 | 0;1 | 0 |
| CH32V203 | USART1_REMAP | PCFR1\|PCFR2 | PCFR1:2;PCFR2:26 | 0;1;2;3 | 0 |
| CH32V203 | USART2_REMAP | PCFR1 | PCFR1:3 | 0;1 | 0 |
| CH32V203 | USART3_REMAP | PCFR1 | PCFR1:4;PCFR1:5 | 0;1;2;3 | 0 |
| CH32V203 | USART4_RM | PCFR2 | PCFR2:16;PCFR2:17 | 0;1;2;3 | 0 |
| CH32V203 | ETH_10M_EN | CTR | CTR:2 | 0 |  |
| CH32V208 | CAN_REMAP | PCFR1 | PCFR1:13;PCFR1:14 | 0;2;3 | 0 |
| CH32V208 | I2C1_REMAP | PCFR1 | PCFR1:1 | 0;1 | 0 |
| CH32V208 | SPI1_REMAP | PCFR1 | PCFR1:0 | 0;1 | 0 |
| CH32V208 | TIM1_REMAP | PCFR1 | PCFR1:6;PCFR1:7 | 0;1;3 | 0 |
| CH32V208 | TIM2_REMAP | PCFR1 | PCFR1:8;PCFR1:9 | 0;1;2;3 | 0 |
| CH32V208 | TIM3_REMAP | PCFR1 | PCFR1:10;PCFR1:11 | 0;2;3 | 0 |
| CH32V208 | TIM4_REMAP | PCFR1 | PCFR1:12 | 0;1 | 0 |
| CH32V208 | TIM5CH4_RM | PCFR1 | PCFR1:16 | 0;1 | 0 |
| CH32V208 | USART1_REMAP | PCFR1\|PCFR2 | PCFR1:2;PCFR2:26 | 0;1;2;3 | 0 |
| CH32V208 | USART2_REMAP | PCFR1 | PCFR1:3 | 0;1 | 0 |
| CH32V208 | USART3_REMAP | PCFR1 | PCFR1:4;PCFR1:5 | 0;1;2;3 | 0 |
| CH32V208 | USART4_RM | PCFR2 | PCFR2:16;PCFR2:17 | 0;1;2;3 | 0 |
| CH32V208 | ETH_10M_EN | CTR | CTR:2 | 0 |  |

</details>

## Errata

- Only UNIID1 and UNIID2 (the low 64 bits) of the unique ID differ between chips; UNIID3 is not unique although the reference manual describes a 96-bit unique identifier. UNIID3 reads 0xFFFFFFFF on the measured V003, V006, X035 and L103 chips, and the same 0xE339E339 on a V203 and a V307. Use UNIID1|UNIID2 as the chip's unique value. *(applies: CH32L103, CH32V003, CH32V006, CH32V203, CH32V307, CH32X035; )*
- The blue-dashed sections of the clock tree (Figure 2-4) are not applicable to these CH32V203RB lots (they only apply when the 5th-to-last lot digit is greater than 0). *(applies: CH32V203; 5th-to-last digit of lot number = 0 (CH32V203RB))*
- CH32V203RB uses a 32MHz external crystal or clock (HSE); no load capacitors are needed with an external crystal as they are built in. *(applies: CH32V203; CH32V203RB (all lots))*

## EVT examples

183 routines in [EVT/EXAM](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM):

[ADC](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/ADC) 14 · [APPLICATION](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/APPLICATION) 5 · [BKP](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/BKP) 1 · [BLE](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/BLE) 48 · [CAN](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/CAN) 3 · [CRC](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/CRC) 1 · [DMA](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/DMA) 1 · [ETH](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/ETH) 14 · [EXTI](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/EXTI) 1 · [FLASH](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/FLASH) 1 · [FreeRTOS](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/FreeRTOS) 1 · [GPIO](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/GPIO) 1 · [GUI](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/GUI) 6 · [HarmonyOS](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/HarmonyOS) 1 · [I2C](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/I2C) 6 · [IAP](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/IAP) 1 · [INT](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/INT) 1 · [IWDG](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/IWDG) 1 · [OPA](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/OPA) 1 · [PMP](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/PMP) 1 · [PWR](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/PWR) 9 · [RCC](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/RCC) 5 · [RT-Thread](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/RT-Thread) 1 · [RTC](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/RTC) 2 · [SDI_Printf](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/SDI_Printf) 1 · [SPI](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/SPI) 7 · [SYSTICK](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/SYSTICK) 1 · [TIM](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/TIM) 15 · [TOUCHKEY](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/TOUCHKEY) 1 · [TencentOS](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/TencentOS) 1 · [USART](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/USART) 10 · [USB](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/USB) 20 · [WWDG](https://github.com/ch32-riscv-ug/CH32V20x/tree/main/EVT/EXAM/WWDG) 1

## Reference

### Address map

| Region | Base | Kind |
|---|---|---|
| APB1PERIPH | `0x40000000` | bus |
| PERIPH | `0x40000000` | bus |
| APB2PERIPH | `0x40010000` | bus |
| AHBPERIPH | `0x40020000` | bus |
| FLASH | `0x00000000` | link-origin |
| RAM | `0x20000000` | link-origin |
| FLASH | `0x08000000` | memory |
| OB | `0x1ffff800` | memory |
| SRAM | `0x20000000` | memory |

`link-origin` is what the EVT linker scripts use; the `memory` row for FLASH is the address the device header states. Both windows are real -- CH32V307 answers at `0x08000000` and at `0x00000000`.

Peripheral base addresses are in [memory_map.csv](https://github.com/ch32-riscv-ug/ch32-device-data/blob/main/index/memory_map.csv); interrupt numbers in [interrupts.csv](https://github.com/ch32-riscv-ug/ch32-device-data/blob/main/index/interrupts.csv).

## Notes
- CH32V205 has moved to its own repository: https://github.com/ch32-riscv-ug/CH32V205 (own datasheet, reference manual and EVT).

---
Data: [ch32-device-data](https://github.com/ch32-riscv-ug/ch32-device-data) (evidence/ and index/ -- each value carries its evidence and confidence there).
