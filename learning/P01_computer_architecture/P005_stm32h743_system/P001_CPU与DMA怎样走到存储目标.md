---
id: computer-architecture-005-model
title: CPU与DMA怎样走到存储目标
kind: tutorial
status: maintained
domains: [computer-architecture, embedded]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 第 1 章　CPU 与 DMA 怎样走到存储目标

把一块接收缓冲放进 H743 的 RAM，CPU 能够读写它。换成 DMA 搬运，怎样确认 DMA 也能到达同一地址？要从发起访问的部件出发，沿互连、桥和时钟域找到存储器或外设；地址表给出的是目的地。

<a id="opening-model"></a>

## 1.1 在 H743 上从访问发起者找到存储目标

![H743中CPU与DMA沿不同接口访问存储及外设](../assets/p005-topic-system.svg)

**读图**　先选 CPU 或 DMA1/2，分别追到 DTCM、AXI SRAM 或外设。D3 的 RCC 和 GPIO 是两条支线，在引脚位置与 D2 的 USART1 汇合。核对一根串口线时，需要同时找到 USART 时钟、GPIO 时钟、引脚复用和实际连线。

- **TCM**（Tightly Coupled Memory，紧耦合存储器），通过核侧接口服务指令或数据。
- **DMA**（Direct Memory Access，直接存储器访问），在配置后搬运数据。
- **RCC**（Reset and Clock Control，复位与时钟控制），管理相关时钟与复位。
- AXI、AHB 分别是 Advanced eXtensible Interface、Advanced High-performance Bus，属于互连协议。

从 CPU 访问 AXI SRAM 与从 DMA1 访问某缓冲区，是两次由不同主设备发起的事务。选择缓冲区时，要从**发起者**沿手册中的互连走向目标，不能只看 CPU 是否能读到。典型 H743 中 DMA1/2 不能像 CPU 一样直接使用 DTCM；把数组放入 DTCM 后，CPU 测试成功也不能证明 DMA 接入正确。MDMA 等其他主设备另查其路径，不把 DMA 当成一种完全相同的器件。

时钟域把频率与开关控制分开。CPU 核频率、总线频率、定时器输入和串口内核时钟并不一定相等。访问路径已经存在，却没有打开目标模块的时钟，外设也不能按预期工作。实际配置顺序应依据 RM0433 的 System architecture、Memory map 与 RCC 部分，而非在所有计算里直接代入 CPU 频率。

<a id="section-1"></a>

## 1.2 同一根引脚为什么还需要时钟和复用选择

在板上看到一根引脚，不意味着 CPU 写一个串口寄存器就会从它发送数据。引脚单元可以连接不同内部功能，复用选择负责把指定外设的输入输出接到这个引脚。外设时钟则决定内部状态机能否推进，<span style="color:var(--typora-code-color-175cd3, #175cd3)">二者分别解决“连到哪里”与“是否工作”</span>。

在配套 H743 工程的 `Core/Src/usart.c` 搜索 `GPIO_AF7_USART1`。USART1 初始化前，工程先打开 USART1 和 GPIOA 的时钟，再配置 PA9、PA10。复用选择在下面两行真正交给 GPIO：

```c
GPIO_InitStruct.Alternate = GPIO_AF7_USART1;
HAL_GPIO_Init(GPIOA, &GPIO_InitStruct);
```

第一行只改内存中的配置结构，第二行才按它设置引脚。这个工程把 PA9 用作 TX、PA10 用作 RX；换封装或板子时，需要重新核对允许的复用和板上连线。即使程序已经能写 USART1 的发送寄存器，也要有这条引脚路径，外部接收器才可能看到波形。

如果寄存器显示数据已经提交而引脚没有变化，沿路径依次排查：控制器是否完成初始化、其时钟是否存在、复用是否选中、引脚是否由另一功能占用、输出是否接到正在测量的管脚。不能只因为“都叫TX”就认为芯片符号、板上丝印和接收器端口对应正确。

本专题的芯片结构图是查路径的入口。完整地址和功能选择仍要按 H743 的具体封装与修订核对；换到另一个 STM32，CPU 指令模型可能相近，复用表和时钟树却必须重新检查。

---

[← 小端解析与协议布局推演](../P004_addressing/P004_小端解析与协议布局推演.md) · [本专题目录](大纲.md) · [H743系统域存储地图与时钟树 →](P002_H743系统域存储地图与时钟树.md)
