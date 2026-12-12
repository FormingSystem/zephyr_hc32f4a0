---
id: computer-architecture-startup-mdk-comparison
title: 对照 H743 工程的 MDK 启动链
kind: reference
status: maintained
domains: [computer-architecture, embedded]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 对照 H743 工程的 MDK 启动链

[GNU 教学镜像](P003_链接脚本启动汇编与镜像验证.md#section-2)在复位入口里手写了初始化循环。换到 MDK 工程，可以沿着同样的问题读汇编：谁先准备芯片、谁建立 C 运行环境、用户代码从哪里接手？

## 从复位入口找到三次转移

前面的 GNU 最小例子用于编译、链接和初始化结构观察。实际板卡还需要满足电源、时钟及所用运行库的条件。在本节对照的 H743 工程中，启动文件把这些责任交给了不同函数。

![实际MDK工程从复位入口经过电源系统和运行库初始化到main](../assets/p015-mdk-startup.svg)

**读图**　实线把复位向量接到入口，虚线给出启动代码的执行顺序。沿 ExitRun0Mode、SystemInit 向右读到运行库 __main，最后才进入应用 main。

这是所查工程的源码调用链，不是本次重新构建或实板测量结果。

名称注释：

- `MDK（Microcontroller Development Kit－微控制器开发工具套件）：该工程所用工具环境。`
- `LDO（Low-Dropout Regulator－低压差线性稳压器）：该工程配置涉及的供电方式。`
- `__main（Arm C 运行库入口）：建立运行环境后再调用用户 main，不是 main 的另一种拼写。`

打开启动文件 `startup_stm32h743xx.s`，按下面三对指令读图。每对先用 `LDR R0, =符号` 把目标地址装入 R0。随后，`BLX R0` 调用目标并保留返回位置，`BX R0` 直接转交执行。

```asm
    LDR R0, =ExitRun0Mode
    BLX R0
    LDR R0, =SystemInit
    BLX R0
    LDR R0, =__main
    BX  R0
```

## 沿调用顺序核对每一步的责任

1. **准备供电。** 第一对指令用汇编器的 `LDR R0, =符号` 伪指令取得 `ExitRun0Mode` 的地址，再调用它。这份工程定义了 `USE_PWR_LDO_SUPPLY`，相应代码使能 LDO 并等待供电就绪。换板时须按实际供电配置选择分支。

2. **初始化芯片。** 第二对指令调用 `SystemInit`。要知道它是否会重设向量表基址寄存器（VTOR，Vector Table Offset Register），须读实际源码及其宏。本例的 `USER_VECT_TAB_ADDRESS` 未启用。

3. **交给 C 运行库。** 第三对指令跳到 `__main`，由 Arm 运行库按链接结果建立 C 运行环境。GNU 例子手写的 `.data` 复制与 `.bss` 清零承担其中一部分责任。要移植启动代码，需要同时核对链接器和运行库的约定。

最后看绿色框：该工程的用户 `main()` 中先后调用 `HAL_Init()` 和 `SystemClock_Config()`，之后才继续应用初始化。**硬件复位已经开始执行、C 对象已经初始化、应用已经配置好时钟，是三个不同阶段。** 最小 GNU 例子没有复现这份板级供电和库启动流程，不能当作该产品工程的可直接替换固件。

**自己沿图走一次。** 如果调试器直接把程序计数器（PC，Program Counter）设到 `main`，图中哪些责任可能被绕过？从绿色应用入口往回看，供电准备、系统配置和运行库初始化都可能被跳过。查独立上电问题时，应恢复正常复位路径，在每个阶段验证它负责建立的状态。

[回到启动章节](P003_链接脚本启动汇编与镜像验证.md#section-5) · [动手推演初始化边界](P004_初始化边界与独立上电排错.md#section-1)
