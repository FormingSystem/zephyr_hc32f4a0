<!-- SPDX-License-Identifier: Apache-2.0 -->

# 从 CMSIS 头文件反查模块入口

应用没有登记 CMSIS 的头文件目录，编译器从哪里得到它？这次不添加新模块，只对照一份已有构建的记录。[先完成 AN386 的一次单镜像构建](../P007_选择应用与硬件目标并构建.md#section-7-6-1)，只使用同一套工具和终端对应的目录。

<a id="module-contract"></a>


<a id="section-9-3"></a>

从构建结果反推来源时，先看这条关系。清单或显式路径先给出候选目录，模块描述再接入 Kconfig 与 CMake，配置决定哪些文件真正被编译。

<a id="section-9-3-1"></a>

## 1. 外部模块的构建入口

west 清单告诉 west 去哪里、按哪个修订取得项目。下载到磁盘只完成了“文件存在”。CMake 还需要知道候选项目有哪些、哪些具有 Zephyr 接口，以及每个项目的 CMake/Kconfig 入口在哪里。这才是模块发现阶段的工作。

默认情况下，`zephyr_module.cmake` 调用 `scripts/zephyr_module.py`，由脚本通过 west API 得到工作区候选项目。脚本识别项目的 `zephyr/module.yml`，或兼容的约定入口；不是递归扫描整块磁盘。目录不在候选列表里，单凭其内部有 module.yml，不会使它自动参与当前工程。

先打开本次构建目录的 `zephyr_modules.txt`，抄下 `cmsis_6` 所在行的根目录。如果记录不存在，先按[清单与归档两条依赖路线](../P005_源码依赖与离线准备.md)核对本地文件，再检查[基础候选是否被替换](../../P03_zephyr_project_architecture/P003_自定义源码模块与配置开关.md#module-assignment)。

本例中，`west.yml` 的 `cmsis_6` 项目提供外部 CMSIS Core；`boards/arm/mps2`、`soc/arm/mps2`、`drivers/serial/uart_cmsdk_apb.c` 已在 Zephyr 主仓库里，不对应三个必须另外下载的 west 项目。将它们一起叫“包”会掩盖各自位置：查板看硬件目录，查可下载项目看 manifest，查实际使用看配置和编译规则。

依据：[外部项目模块说明](https://docs.zephyrproject.org/latest/develop/modules.html)（原件 `doc/develop/modules.rst`，第 3 行附近）；[模块输入与发现脚本调用（第 34 行）](../../../zephyr/cmake/modules/zephyr_module.cmake)（原件 `cmake/modules/zephyr_module.cmake`，第 34 行附近）；[候选项目解析实现（第 627 行）](../../../zephyr/scripts/zephyr_module.py)（原件 `scripts/zephyr_module.py`，第 627 行附近）。

<a id="section-9-3-2"></a>

## 2. CMSIS 模块与 Zephyr 的接入规则

本系列 west 下载的 `../modules/hal/cmsis_6/zephyr/module.yml` 是**官方外部下载文件**，当前内容如下，仅供阅读：

```yaml
# 只读：工作区 modules/hal/cmsis_6/zephyr/module.yml。
name: cmsis_6
build:
  cmake-ext: true
  kconfig-ext: true
```

**对应工作区 `modules/hal/cmsis_6/zephyr/module.yml`：** 第 2 行 `name: cmsis_6` 给出模块身份；第 4—5 行 `cmake-ext: true` 和 `kconfig-ext: true` 表示 CMake、Kconfig 接入文件放在模块外部。对于本源码，接入脚本位于**官方原有** `zephyr-main/modules/cmsis_6/CMakeLists.txt` 和同目录 Kconfig。CMSIS 的头文件留在工作区下载目录，接入代码留在 Zephyr 源码里，两边由规则关联起来。这种布局让上游库文件和 Zephyr 的构建适配可以分别维护。

`modules/modules.cmake` 为这些外置接入目录设置相应 CMake/Kconfig 位置。模块发现记录和后续调用最终把 CMSIS 库根交给接入脚本；其中按 `CONFIG_CPU_CORTEX_M` 条件加入 `${ZEPHYR_CURRENT_MODULE_DIR}/CMSIS/Core/Include`。因此没有必要把下载的 CMSIS 整包复制进应用，或把两处同名 modules 目录混为一谈。当前 `soc/arm/mps2/soc.h:10` 先包含 Zephyr 适配头，`modules/cmsis_6/cmsis_core_m_defaults.h:132` 的 Cortex-M4 分支再包含外部 `core_cm4.h`；这条头文件链解释了 CMSIS_6 为什么仍是本目标的外部依赖。

另外一种模块会在 module.yml 写 `build.cmake: zephyr` 和 `build.kconfig: zephyr/Kconfig`，含义是入口位于模块自身；这些路径相对模块根。后面的 [P03 P003](../../P03_zephyr_project_architecture/P003_自定义源码模块与配置开关.md) 用普通组件演示模块内入口，[P03 P005](../../P03_zephyr_project_architecture/P005_HC32与外部源码模块接入.md) 再对照厂商 HAL 的完整目录，不能把一个项目的内部布局猜成所有模块的固定布局。依据：[外部项目模块说明](https://docs.zephyrproject.org/latest/develop/modules.html)（原件 `doc/develop/modules.rst`，第 3 行附近）；[外置模块接入文件选择（第 5 行）](../../../zephyr/modules/modules.cmake)（原件 `modules/modules.cmake`，第 5 行附近）；[CMSIS 头文件接入实现（第 4 行）](../../../zephyr/modules/cmsis_6/CMakeLists.txt)（原件 `modules/cmsis_6/CMakeLists.txt`，第 4 行附近）。

<a id="section-9-3-3"></a>

## 3. 模块目录变量的来源

模块目录可以位于 Zephyr 源码树以外。配置时，发现脚本把识别出的模块名、根目录和构建入口写入本次输出目录的 `zephyr_modules.txt`。CMake 读取记录，进入相应入口时用 `ZEPHYR_CURRENT_MODULE_DIR` 表示当前模块所在的位置。因此同一份接入代码既能使用 west 取得的模块，也能使用显式指定的本地归档。[模块记录的读取实现](../../../zephyr/cmake/modules/zephyr_module.cmake)

<a id="section-9-3-4"></a>

## 4. 头文件目录与驱动源文件

AN386 使用 Cortex-M4。Zephyr 的 `modules/cmsis_6/CMakeLists.txt` 在 Cortex-M 配置下，将当前模块根的 `CMSIS/Core/Include` 添加到头文件搜索目录，编译 Cortex-M 代码时便能找到 `core_cm4.h`。CMSDK 串口驱动则由 `drivers/serial/CMakeLists.txt` 依据 `CONFIG_UART_CMSDK_APB` 选入。这两种输入在编译器命令中的位置不同：前者给出到哪里查找头文件，后者指定本次编译的 C 文件。[CMSIS 接入规则](../../../zephyr/modules/cmsis_6/CMakeLists.txt) · [UART 驱动选源规则](../../../zephyr/drivers/serial/CMakeLists.txt)

<a id="section-9-3-5"></a>

## 5. 核对 AN386 的编译清单

打开本次输出目录的 `zephyr_modules.txt`，应能找到 `cmsis_6` 和它在本机的根目录。再打开同目录的 `compile_commands.json`，搜索 `uart_cmsdk_apb.c`：该条目的 `file` 是驱动源文件，编译命令中的 `-mcpu=cortex-m4` 来自板目标确定的内核，头文件搜索参数中则能找到 `CMSIS/Core/Include`。编译清单在生成构建规则时写出，链接成功后才会出现本次固件。[逐项核对模块记录、配置和编译命令](AN386模块与编译清单实验.md)

**检查结果**　从编译命令中的包含目录反推提供它的脚本，并在模块记录中找到对应根。需要亲手接入自己的库时，再做[普通模块实验](../../P03_zephyr_project_architecture/P003_自定义源码模块与配置开关.md)。

[回到第 9 章](../reference/从CMSIS头文件反查模块入口.md#section-9-3)
