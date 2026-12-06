<!-- SPDX-License-Identifier: Apache-2.0 -->

# 从 UART 配置追到 HC32 厂商 DDL

第三章在编译清单里找到了 `uart_hc32.c`，但打开它会发现发送函数又调用了 `USART_WriteData`。这个符号由谁提供？打开那次 HC32 构建的 `zephyr_modules.txt`，先找到适配模块和厂商 HAL 各自的真实目录。自己组装模块的读者会看到 `my_hc32_port`，使用配套快照的读者会看到 `hc32_port`。拿着这两个目录，可以沿一次发送找出哪部分代码由板的移植者维护，哪部分来自厂商。

```mermaid
flowchart TD
    A["板上的 USART1 已启用"] --> B["Kconfig 求值<br/>CONFIG_UART_HC32=y"]
    B --> C["模块 CMake 选入 uart_hc32.c"]
    D["SoC CMake 选入 hc32_ll_usart.c"] --> G["编译得到 USART_WriteData 实现"]
    E["厂商配置头启用 LL_USART_ENABLE"] --> G
    C --> F["链接后调用 uart_hc32_poll_out"]
    F --> G
```

在编译数据库中可以分别找到适配驱动与厂商实现。先看左支是谁选中 Zephyr 的驱动文件，再看右支是谁提供发送函数；两条线在一次真实调用中会合。

## 查找适配驱动的 Kconfig 和 CMake 入口

在本次构建目录打开 `Kconfig/Kconfig.modules`，搜索刚在模块记录中找到的适配目录，找到指向该目录根 `Kconfig` 的那一行。模块发现脚本根据 `build.kconfig` 把这条路径写成 `osource` 引用。Kconfig 求值时沿引用进入模块，在 `if SERIAL` 下读入 `drivers/serial/Kconfig.hc32`。当串口子系统启用、SoC 为 `HC32F4A0PITB` 且存在已启用的 `xhsc,hc32-uart` 节点时，`UART_HC32` 默认取 `y`。可在 `zephyr/.config` 核对 `CONFIG_UART_HC32=y`，再读模块根 CMakeLists.txt 中按此值选源的语句。[生成 Kconfig 入口的实现（第 235–261 行）](../../../zephyr/scripts/zephyr_module.py) · [适配模块的串口配置定义](../../board/labs/hc32_port/drivers/serial/Kconfig.hc32)

```cmake
# 只读：教材原件 hc32_port/CMakeLists.txt 中的 UART 选源语句。
zephyr_library_sources_ifdef(CONFIG_UART_HC32 drivers/serial/uart_hc32.c)
```

## 定位厂商 DDL 的源码与头文件

这与 MPS2 一样决定是否编译 Zephyr 适配文件，但尚未说明厂商 DDL 的 `.c` 如何进入。当前 `hc32_port/soc/xhsc/hc32f4a0/CMakeLists.txt` 使用明确列表：

```cmake
# 只读：HC32 SoC 接入片段，展示实际输入与其中一个 DDL 源。
# 这里省略同一原文件列出的其他 DDL 源；不是完整替换文件。
set(HC32_DDL_DIR ${ZEPHYR_HAL_XHSC_MODULE_DIR}/hc32_ddl/hc32f4a0)
zephyr_include_directories(
  .
  ${HC32_DDL_DIR}/soc
  ${HC32_DDL_DIR}/drivers/inc
)
zephyr_compile_definitions(HC32F4A0 USE_DDL_DRIVER XTAL_VALUE=12000000UL)
zephyr_compile_options(-include "${CMAKE_CURRENT_SOURCE_DIR}/hc32_ll_conf.h")
zephyr_sources(${HC32_DDL_DIR}/drivers/src/hc32_ll_usart.c)
```

`ZEPHYR_HAL_XHSC_MODULE_DIR` 来自前面的模块发现，`HC32_DDL_DIR` 是这份 SoC CMake 自己派生的内部路径。include 目录让编译器找到厂商声明，`zephyr_sources` 才加入厂商实现；有头文件但没有实现，仍可能在链接时找不到函数。

## 检查传给 C 预处理器的宏

`zephyr_compile_definitions` 在当前 GCC 命令中转成 `-DHC32F4A0`、`-DUSE_DDL_DRIVER` 和 `-DXTAL_VALUE=12000000UL`。它们不是从 Kconfig 自动生成的 `CONFIG_*`：厂商 `soc/hc32f4xx.h` 用 `HC32F4A0` 选择 `hc32f4a0.h` 与系统头，`drivers/inc/hc32_ll.h` 用 `USE_DDL_DRIVER` 决定包含 DDL 接口，晶振宏提供本教程适配需要的频率值。只在 CMake 命令行写一个同名 `-DHC32F4A0=...`，若没有规则继续传给编译器，并不等同于编译器已收到该宏。

最后看 **DDL 自己的功能宏**。SoC 接入通过编译器 `-include` 强制包含自有 `hc32_ll_conf.h`，其中有 `#define LL_USART_ENABLE DDL_ON`。厂商 `hc32_ll_usart.c` 的函数主体被 `#if (LL_USART_ENABLE == DDL_ON)` 包围，因而只有配置一致才产生这些函数。这个头同时设置厂商配置头的 include guard，避免厂商系统头优先包含自己同目录的默认配置而使配置不一致。当前规则已经处理此问题，不要求读者复制另一份厂商默认头覆盖外部包。

现在可把三个容易混淆的名字放回各自读取者：

| 名字 | 来自哪里 | 当前路线怎样使用 |
| --- | --- | --- |
| `CONFIG_UART_HC32` | Zephyr Kconfig 最终结果 | 模块 CMake 选择 `uart_hc32.c` |
| `CONFIG_HC32_LL_USART` | HAL 原生集成路线中的 Kconfig 符号 | 原 HAL 的 CMake 用它条件加入 USART DDL；本教程显式 SoC 源列表不由它自动裁剪 |
| `LL_USART_ENABLE` | 自有 `hc32_ll_conf.h` | C 预处理决定已经选入的 DDL 文件是否保留 USART 实现 |

当前适配关闭 `CONFIG_UART_HC32`，只是停止选择 Zephyr UART 适配文件，不等于 SoC 的固定 DDL 源列表也自动删去 `hc32_ll_usart.c`。同样，DDL 源文件仍在列表里而 `LL_USART_ENABLE` 关闭时，文件可以参加编译却不再提供这些函数。增加新外设时，应同时核对适配配置、DDL 源列表、DDL 内部宏和调用方，不能只盯住一个“使能”名字。

这里的片段来自教材原件的 `hc32_port/CMakeLists.txt`、`Kconfig`、`drivers/serial/Kconfig.hc32`、`soc/xhsc/hc32f4a0/CMakeLists.txt` 与 `hc32_ll_conf.h`，并对照当前外部包的 `hc32_ddl/hc32f4a0/CMakeLists.txt`、`soc/hc32f4xx.h`、`drivers/inc/hc32_ll.h`、`drivers/src/hc32_ll_usart.c`。CMake 接入遵循 [Zephyr 模块构建规则](https://docs.zephyrproject.org/latest/develop/modules.html#build-system-integration)，这些具体宏及文件组合则是本教程所选 HC32 适配的事实，不推广为所有厂商库。

<a id="uart-to-ddl"></a>

## 从 UART 实例的操作表追到发送寄存器

在 `hc32_port/dts/arm/xhsc/hc32f4a0.dtsi` 中，USART1 节点使用 `compatible = "xhsc,hc32-uart"`，寄存器基地址为 `0x4001cc00`，默认 disabled。板 DTS 再将其启用、选择为 console，并给出 115200、TX 为 PA9、RX 为 PA10。对应驱动开头声明 `DT_DRV_COMPAT xhsc_hc32_uart`，`UART_HC32_DEFINE(inst)` 把这些属性填入 `uart_hc32_config`，`DEVICE_DT_INST_DEFINE` 将 config、`uart_hc32_init` 与 `uart_hc32_api` 关联。

上层的 `uart_poll_out` 不需要因此改名。它仍通过 UART 操作表分派，只是本实例的 `.poll_out` 现在指向 `uart_hc32_poll_out`。这个函数的主要路径是：

```text
console → uart_poll_out(dev, c)
        → uart_hc32_api.poll_out → uart_hc32_poll_out
        → USART_GetStatus / USART_WriteData（外部 DDL）
        → HC32 USART 状态/发送寄存器
```

具体来说，适配函数从 `dev->config` 取得 `regs`，在中断锁保护下检查发送空状态，再调用 `USART_WriteData(config->regs, value)`。厂商 `hc32_ll_usart.c` 的 `USART_WriteData` 最后通过 `WRITE_REG16(USARTx->TDR, u16Data)` 写发送寄存器。因此，这次寄存器算法主要从独立 DDL 复用，而标准 API、设备实例与系统同步语义仍由适配负责。

当前适配还有明确边界，不能为了画出整齐的分层图把事实藏掉：`uart_hc32_err_check` 直接读取 `config->regs->SR`，再将厂商状态位映射为 Zephyr 的错误值；初始化函数目前只接受 USART1 的 PA9/PA10 组合，其余映射返回 `-ENOTSUP`。驱动 Kconfig 说明也只承诺轮询 UART，未实现中断收发、异步和运行时配置 API。换句话说，它是本教程目标板上的有限支持，不能仅改 DTS 就宣称任意 HC32 USART 或引脚已经可用。

MPS2 与 HC32 在这里共享的是 **设备描述 → 实例配置 → 标准操作表 → 实际硬件实现** 的组织规则。不同的是具体 IP、实例输入和底层实现来源；树内/树外位置、是否复用 DDL、支持哪些 API 都须各自说明。这样才能解释我们为何引入 hal_xhsc，又为何下载完成后仍需要 hc32_port。

[使用已接入的驱动和 HAL 构建 HC32 固件](../../P02_zephyr_make_project/labs/p014/构建HC32问候程序.md)。
