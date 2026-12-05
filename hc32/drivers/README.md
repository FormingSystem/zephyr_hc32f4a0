<!--
SPDX-FileCopyrightText: Copyright The Zephyr Project Contributors
SPDX-License-Identifier: Apache-2.0
-->

# HC32 Zephyr 驱动组件

HC32 驱动由下游 [CMake 入口](../zephyr/CMakeLists.txt)和 [Kconfig 入口](../zephyr/Kconfig)注册。
当前实现服务于 `uyup_rpi_a/hc32f4a0pitb` 的基础启动：

| 文件 | 当前接口 |
| --- | --- |
| [`serial/uart_hc32.c`](serial/uart_hc32.c) | USART1 `poll_in`、`poll_out` 和错误状态检查；PA9/PA10、115200 8N1 |
| [`gpio/gpio_hc32.c`](gpio/gpio_hc32.c) | 输入、输出、内部上拉、开漏、端口读取和掩码写入、置位、清零、翻转 |

绑定使用 `xhsc,hc32-uart` 和 `xhsc,hc32-gpio`。UART 根据 devicetree 的端口、
引脚和波特率初始化，并限制到已实现的 USART1 PA9/PA10 组合；不支持的配置返回错误。
GPIO 同时检查 devicetree 保留范围和 LQFP100 封装掩码，NC 引脚不能配置或写入。
低有效语义由 Zephyr GPIO API 处理，原始端口读写保持物理电平含义。

驱动使用工作区 `modules/hal/xhsc/` 中的 DDL，由 SoC CMake 选择所需源文件。
SoC 初始化板载 12 MHz XTAL，按正式板配置设置 PLLH 的 48 MHz 输出；UART 根据实际外设时钟
设置波特率，不套用旧模板的 24 MHz 参数。

当前 UART 不支持中断/异步/DMA，GPIO 不支持中断；下拉、开源等未支持的
GPIO 模式不会被静默模拟。其他外设仍需独立实现驱动及 binding。

`python scripts/project.py build` 构建真实 HC32 目标；
`python scripts/project.py test` 运行 MPS2 QEMU 软件回归。上述检查不替代
HC32 实板的串口、GPIO、时钟和中断验收。

<a id="usb-dwc2"></a>

## USBFS 如何接入原版 DWC2 驱动

当 `CONFIG_UDC_DWC2` 和 `CONFIG_SOC_SERIES_HC32F4A0` 同时启用，[模块 CMake](../zephyr/CMakeLists.txt) 为上游的 `udc_dwc2.c` 添加源文件级的头文件搜索路径和 `-include` 选项。编译器据此先读取[下游预包含头](usb/udc/hc32_usbfs_hooks.h)，再编译原版驱动。下游的[平台钩子](usb/udc/udc_dwc2_hc32f4a0.h)负责 HC32 的时钟、引脚和中断初始化。

从下游 Git 根构建 USB 日志应用，再从编译数据库找到 DWC2 的那一行。应当能在同一条命令里看到上游 `udc_dwc2.c` 的位置和下游 `hc32_usbfs_hooks.h` 的位置。

```sh
west build -b uyup_rpi_a/hc32f4a0pitb apps/usb_console -d build/usb_console -- -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
python -c "import json; print(next(x['command'] for x in json.load(open('build/usb_console/compile_commands.json', encoding='utf-8')) if x['file'].endswith('udc_dwc2.c')))"
```

升级 Zephyr 时，核对新版的 `struct dwc2_vendor_quirks` 和实例分派方式，重新编译 USB 应用。从 west 工作区根执行 `git -C zephyr status --short`，可检查上游工作树是否干净。[锁定版本 DWC2 源码](https://github.com/zephyrproject-rtos/zephyr/blob/f19d03c78ba70a670e3dadc2121523d33984a5c7/drivers/usb/udc/udc_dwc2.h)
