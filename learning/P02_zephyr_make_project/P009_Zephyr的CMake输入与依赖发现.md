---
id: learning.zephyr.chapter-009
title: Zephyr 的 CMake 输入与依赖发现
kind: engineering
status: maintained
domains: [zephyr, cmake, tools]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 第 9 章　Zephyr 的 CMake 输入与依赖发现

同一份 `hello_world` 应用没有直接列出串口驱动，为什么选择 AN386 后，编译清单里会出现 `uart_cmsdk_apb.c`？上一章已经追到 west 启动 CMake 的位置。这一章从应用入口开始，沿选板、配置和设备树三条路径找到决定选源的条件。

先选定**一个 AN386 单镜像的构建目录**，全文对着同一份结果查。

- 做过 [MPS2 串口实验](../P03_zephyr_project_architecture/reference/MPS2串口构建与驱动源码实验.md)，沿用该终端中的 `AN386_BUILD_DIR`，west 与直接调用 CMake 的路线都适用。
- 做过 [P007 首次构建](P007_选择应用与硬件目标并构建.md#section-7-6-1)，可用默认目录 `build/learning-tools/first-ucrt-zip`。

示例源码修订为 `25c8f4a23988dd3b2cfb463613622738298c2d6c`。配置决定开启哪些功能，<span style="color:var(--typora-code-color-18794e, #18794e)">编译命令记录实际选入的源文件</span>。[按步骤复制本章命令](commands/current/P009_Zephyr的CMake输入与依赖发现/README.md)

<a id="section-9-1"></a>

## 9.1 输入接口怎样把应用、板和配置交给构建系统

打开 [samples/hello_world/CMakeLists.txt](../../zephyr/samples/hello_world/CMakeLists.txt)。CMake 从应用目录开始配置，下面几行决定这个小工程能向谁借用平台代码，以及应用自己提供哪个源文件。

```cmake
find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})
project(hello_world)

target_sources(app PRIVATE src/main.c)
```

`find_package` 和 `target_sources` 都是 CMake 命令。第一行要求找到名为 Zephyr 的包，并把环境中的源码根作为查找提示。执行包的配置脚本后，Zephyr 已经准备了名为 `app` 的构建目标，最后一行才有地方登记 `src/main.c`。换一个板时，这三行可以原样保留。变化发生在 Zephyr 选入的那部分代码里。

![从 BOARD、CONF_FILE、overlay 和工具链输入到真正的解析程序及固件](assets/p009-configuration-inputs.svg)

`west build` 可以转交这些配置参数，直接运行 `cmake` 也可以提供它们。沿 `prj.conf` 看 Python 的 Kconfig 求值，再回到 CMake 如何使用 `.config`；沿设备树看预处理、binding 匹配和 C 宏生成。[Zephyr 构建系统](https://docs.zephyrproject.org/latest/build/cmake/index.html)

看图中的串口分支。[drivers/serial/CMakeLists.txt](../../zephyr/drivers/serial/CMakeLists.txt) 有这样一行：

```cmake
zephyr_library_sources_ifdef(CONFIG_UART_CMSDK_APB uart_cmsdk_apb.c)
```

这个函数由 Zephyr 提供。AN386 的最终配置里有 `CONFIG_UART_CMSDK_APB=y`，所以驱动库收进 `uart_cmsdk_apb.c`。图中的另一份结果 `zephyr.dts` 可以单独打开：搜索 `zephyr,console` 找到控制台指向的 UART。一个结果回答“编进哪份驱动”，另一个回答“板上哪个设备作控制台”。9.1.3 起沿板目标追踪这两条分支。

<a id="section-9-1-1"></a>

### 9.1.1 构建命令与配置输入

先拿 P007 的结果问三个问题：`main.c` 是谁加进来的？`mps2/soc.c` 是谁选择的？CMSIS_6 的头文件目录是谁加到编译命令的？下面每个接口都对应其中一步：应用的 `target_sources` 加入应用代码，`BOARD` 经硬件与配置模型选择平台代码，模块发现和模块 CMake 加入外部材料。

所谓接口，是调用者与读取者之间的约定：传什么、在哪里传、何时读取、产生什么结果。Zephyr 的 CMake 接口不只有变量，也包括包入口、函数、目标、属性以及模块元数据。先识别名字属于输入还是生成结果，才能知道该修改哪一个文件。

| 看到的写法 | 属于谁 | 在这里的用途 |
| --- | --- | --- |
| `find_package`、`target_sources`、`add_subdirectory` | CMake 原生命令 | 查包、修改目标、执行子目录构建脚本 |
| `zephyr_library()`、`zephyr_library_sources_ifdef()` | Zephyr 在 extensions.cmake 定义的宏/函数 | 按 Zephyr 的库约定创建目标并按配置加入源码 |
| `BOARD`、`CONF_FILE`、`EXTRA_ZEPHYR_MODULES` | Zephyr 构建脚本接受的输入 | 选硬件、选配置片段、追加模块 |
| `Zephyr_DIR` | CMake 的 `<Package>_DIR` 约定 | 定位名为 Zephyr 的包配置目录 |
| `CONFIG_GPIO` | Kconfig 配置结果 | 供 CMake 和 C 代码决定是否启用相应功能 |
| `ZEPHYR_HAL_XHSC_MODULE_DIR` | Zephyr 模块发现产生的结果 | 让后续 CMake 脚本引用已识别模块根 |

`-D名字=值` 是 CMake 的传入语法；它本身不会赋予某个名字功能。如果 Zephyr 没有读取 `MY_HAL_PATH`，单独添加这个自造变量不会接入 HAL。同样，结果变量通常不该由使用者提前伪造。依据：[CMake 原生命令索引](https://cmake.org/cmake/help/latest/manual/cmake-commands.7.html)（原件 `CMake 原生命令手册`）；[扩展函数参考页](https://docs.zephyrproject.org/latest/build/cmake-ref/module/extensions.html)（原件 `doc/build/cmake-ref/module/extensions.rst`，第 1 行附近）；[派生模块目录变量创建处（第 141 行）](../../zephyr/cmake/modules/zephyr_module.cmake)（原件 `cmake/modules/zephyr_module.cmake`，第 141 行附近）。

<a id="section-9-1-2"></a>

### 9.1.2 源码包位置和应用位置是不同输入

配置 `hello_world` 时，`-S samples/hello_world` 告诉 CMake 从哪个应用开始。应用脚本调用 `find_package(Zephyr …)` 时，还要找到 Zephyr 的构建规则。这里会看到两个目录名：

- **`ZEPHYR_BASE` 指向 Zephyr 源码根。** 打开这个目录，能看到 `boards/`、`cmake/` 和 `kernel/`。
- **`Zephyr_DIR` 指向 CMake 包目录。** 从同一源码根往下走到 `share/zephyr-package/cmake/`，其中的 `ZephyrConfig.cmake` 就是包入口。

**应用放到源码树外，哪一步会找不到文件？** `-S` 已经能打开应用时，再检查应用怎样找到包。以下写法从含 `VERSION` 的源码根开始，`src` 表示它的绝对路径，在 UCRT64 可用 `src="$(cygpath -am .)"` 得到。

| 已知条件 | 在哪里交给工具 | 读取者与范围 |
| --- | --- | --- |
| 希望同一终端的应用共用源码 | Bash 中 `export ZEPHYR_BASE="$src"`，应用用 `find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})` | `$ENV{…}` 读取进程环境。`unset ZEPHYR_BASE` 只取消此后的环境提示 |
| 希望一个构建目录明确选包 | 配置参数 `"-DZephyr_DIR=$src/share/zephyr-package/cmake"` | CMake 的包查找器直接定位入口。缓存仍有效时，单改环境提示可能看不出变化 |
| 脚本已经算出包目录 | 在 `find_package` 前 `set(Zephyr_DIR "${pkg_dir}")`，`pkg_dir` 指向含包文件的目录 | 当前脚本读普通变量。适合源码和应用相对位置固定的产品 |

两个路径各指向一处。`-DZEPHYR_BASE=…` 给的是 CMake 缓存，不能给 `$ENV{ZEPHYR_BASE}` 赋值。需要直接定位包时使用 `Zephyr_DIR`，并在新目录核对最终解析的源码。

打开 [ZephyrConfig.cmake](../../zephyr/share/zephyr-package/cmake/ZephyrConfig.cmake)，在 `include_boilerplate` 中可以直接看到二者如何关联：

```cmake
set(Zephyr_DIR ${ZEPHYR_BASE}/share/zephyr-package/cmake CACHE PATH
    "The directory containing a CMake configuration file for Zephyr." FORCE
)
```

读第一行，把自己的源码根代入 `${ZEPHYR_BASE}`，后面接上的子目录就是本次配置要记入缓存的包目录。若机器上并存多份源码，可以显式指定本次要用的包入口；若同时指定两个名字，就让它们落在同一份源码树里。编译器所在的 SDK 另在 9.2 选择。

[P007 的源码包导出](P007_选择应用与硬件目标并构建.md#zephyr-package-export)发生得更早。用 west 或直接运行导出脚本，都可以把一个候选包目录登记给当前用户，供其他工程搜索。等到某个应用配置完成，再去它自己的 `-B` 目录查看 `Zephyr_DIR`，读到的才是这次选中的位置。

<a id="section-9-1-3"></a>

### 9.1.3 BOARD 怎样落实到硬件

P007 用两条命令为同一份 [hello_world 应用](../../zephyr/samples/hello_world/CMakeLists.txt) 选板。第一次配置时，`west build -b mps2/an386` 的 Python 扩展在 `Build._run_cmake()` 中拼出 `-DBOARD=mps2/an386`。直接执行 CMake 时，同一个参数由读者写在命令行上。CMake 的 `-D` 把完整字符串存入构建目录的缓存。应用随后执行 `find_package(Zephyr ...)`，加载的 Zephyr 脚本才赋予这个字符串“选择硬件目标”的含义。[west 组织 CMake 参数的源码](../../zephyr/scripts/west_commands/build.py)

**谁打开了板目录里的 YAML？** `.yml` 和 `.yaml` 是同一种数据格式的两种扩展名。格式规定怎样写列表和键值，各工具约定读哪个文件、各字段有什么用。执行 `west update` 时，west 读取工作区清单 `west.yml` 里的项目路径和修订号，据此同步 Git 仓库。

在普通 CMake 工程中，目录旁边放一份 YAML 文件，<span style="color:var(--typora-code-color-175cd3, #175cd3)">只有工程脚本安排读取，它的内容才会影响配置</span>。Zephyr 在应用加载的构建脚本里安排了这一步。

```mermaid
sequenceDiagram
    participant W as west build<br/>（Python）
    participant C as CMake 进程
    participant P as list_boards.py<br/>（Python）
    W->>C: ① 启动配置，传入<br/>-DBOARD=mps2/an386
    Note over C: 直接运行 cmake 时<br/>从这里进入
    C->>C: ② 执行 boards.cmake<br/>拆出 mps2 和 an386
    C->>P: ③ execute_process<br/>查询板名 mps2
    P->>P: ④ 打开 board.yml<br/>读取板名和支持的 SoC
    P-->>C: ⑤ 返回板目录与可选目标
    C->>C: ⑥ 检查 mps2/an386<br/>是否在列表中
```

在 `boards.cmake` 中搜索 `parse_board_components`。它从缓存中的完整目标取出板名 `mps2` 和限定符 `an386`，配置阶段分别用 `BOARD` 和 `BOARD_QUALIFIERS` 保存这两项。

随后 `execute_process` 用 Python 运行 `scripts/list_boards.py`，查询参数是板名 `--board=mps2`。在脚本的 `load_v2_boards()` 中可以看到真正的读取动作：`board_yml.open(...)` 打开文件，`yaml.load(...)` 解析内容。[CMake 发起板查询](../../zephyr/cmake/modules/boards.cmake) · [Python 读取板声明](../../zephyr/scripts/list_boards.py)

打开 `boards/arm/mps2/board.yml`，可以看到 `name: mps2` 下方列出的 `socs` 中有一项 `name: an386`。Python 把板声明与 SoC 描述组合起来，返回板目录和可选目标。CMake 收到列表后检查 `mps2/an386` 是否在其中。

若在新的构建目录中把目标误写为 `mps2/an368`，查询仍能找到 MPS2，<span style="color:var(--typora-code-color-b54708, #b54708)">随后 CMake 会指出限定符无效</span>，并列出可选目标。

同一板目录里还有一份 `mps2_an386.yaml`，其中的 `simulation` 等字段供 Zephyr 测试工具 Twister 选择模拟环境。要查“这块板支持哪个 SoC”，应看前一份文件的 `socs`。[MPS2 的板声明](../../zephyr/boards/arm/mps2/board.yml) · [AN386 的测试平台描述](../../zephyr/boards/arm/mps2/mps2_an386.yaml)

官方板移植指南把 `board.yml` 定义为板名、SoC 和变体的声明。上图中的 Python 函数和进程调用则是本章所用 Zephyr 修订实现这个约定的方式。[官方板目录说明](https://docs.zephyrproject.org/latest/hardware/porting/board_porting.html#create-your-board-directory) · [boards.cmake](../../zephyr/cmake/modules/boards.cmake)

**板名怎样变成配置符号？** 查询成功以后，`kconfig.cmake` 把 `BOARD` 和 `BOARD_QUALIFIERS` 作为环境变量交给 Kconfig。Kconfig 根据配置规则求出本次构建启用的功能。下面两条规则摘自 `boards/Kconfig.v2`，它们决定板目标符号的名字和初值。[配置环境与 Kconfig 调用](../../zephyr/cmake/modules/kconfig.cmake) · [实验修订中板目标符号的定义（第 5–14 行）](../../zephyr/boards/Kconfig.v2)

```kconfig
BOARD_TARGET_STRING := $(normalize_upper,$(BOARD)/$(BOARD_QUALIFIERS))

config BOARD_$(BOARD_TARGET_STRING)
    def_bool y
```

把本例的值代入第一行，`normalize_upper` 将 `mps2/an386` 变成 `MPS2_AN386`。第二行的名字于是展开为 `BOARD_MPS2_AN386`，`def_bool y` 将它定义为默认启用的布尔符号。同一文件还按板名启用 `BOARD_MPS2`。这两个符号使板级规则选中 AN386，SoC 规则再选出处理器内核（CPU）Cortex-M4。后续 CMake 脚本据此接入平台代码。

| 从哪里开始读 | 看到的选择 | 下一步结果 |
| --- | --- | --- |
| `boards/arm/mps2/Kconfig.mps2:8` | `BOARD_MPS2_AN386` 时 `select SOC_AN386` | 选中对应 SoC |
| `soc/arm/mps2/Kconfig.soc:23` | AN386 归属 `SOC_SERIES_MPS2` | 系列和家族进入配置 |
| `soc/arm/mps2/Kconfig:23` | `SOC_AN386` 选择 `CPU_CORTEX_M4` 等能力 | 使用 Cortex-M4 架构支持 |
| `soc/arm/CMakeLists.txt:4` | 按 `CONFIG_SOC_SERIES` 加载子目录 | 进入 `soc/arm/mps2` |
| `soc/arm/mps2/CMakeLists.txt:3` | `zephyr_sources(soc.c)` | 这份平台实现进入构建 |

**CMake 怎样读回这个结果？** Kconfig 把求出的值写入 `zephyr/.config`。`kconfig.cmake` 调用 `import_kconfig()` 读取这份文件，将带 `CONFIG_` 前缀的名字变成 CMake 可以使用的变量。例如 MPS2 的 `board.cmake` 写有 `elseif(CONFIG_BOARD_MPS2_AN386)`。进入这个分支，就给 QEMU 选择 `-machine mps2-an386` 和 Cortex-M4。

C 源码用的同名宏则由 Kconfig 写入生成的 `autoconf.h`。这解释了为什么能搜到 CMake 的条件判断，而符号的定义要在 Kconfig 的命名规则里找。[读取 .config 的实现](../../zephyr/cmake/modules/extensions.cmake)（[实验版 25c8f4a2](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/cmake/modules/extensions.cmake)） · [QEMU 机型选择](../../zephyr/boards/arm/mps2/board.cmake)

打开 [P007 首次构建](P007_选择应用与硬件目标并构建.md) 中自己完成的输出目录 `build/learning-tools/first-ucrt-west` 或 `build/learning-tools/first-ucrt-zip`（Linux、PowerShell 读者用各自路线目录）。在每个文件中搜索下表的内容。若两条路线都已构建，两个目录应给出相同的选板结果。

| 构建目录中的文件 | 本例可查到的内容 | 它回答的问题 |
| --- | --- | --- |
| `CMakeCache.txt` | `BOARD:STRING=mps2/an386` | 调用者传入的完整板目标是什么？`STRING` 是缓存条目的字符串类型。 |
| `build_info.yml` | 板名 `mps2`、限定符 `an386`、设备树源文件 `mps2_an386.dts` | 板查询与设备树选择实际落到了哪里？这份 YAML 由构建过程生成。 |
| `zephyr/.config` | `CONFIG_BOARD_MPS2_AN386=y`、`CONFIG_SOC="an386"`、`CONFIG_CPU_CORTEX_M4=y` | 板目标、SoC 和处理器的配置分别是什么？ |
| `zephyr/include/generated/zephyr/autoconf.h` | `#define CONFIG_BOARD_MPS2_AN386 1` | C 代码看到的板目标宏是什么？ |

回到开头的 `soc.c`，在同一目录的 `compile_commands.json` 中搜索 `soc/arm/mps2/soc.c`。板和 SoC 的配置确定了子目录，子目录中的 `zephyr_sources(soc.c)` 才让编译器收到这份源文件。[板级选择源码（第 8 行）](../../zephyr/boards/arm/mps2/Kconfig.mps2) · [SoC 选入源码（第 3 行）](../../zephyr/soc/arm/mps2/CMakeLists.txt)

官方板位于默认源码搜索范围内，通常不需要 `BOARD_ROOT`。当 [P03 P006](../P03_zephyr_project_architecture/P006_为已有SoC新增开发板.md) 创建树外练习板时，`BOARD_ROOT` 才用于增加搜索根；它应指向**下面包含 boards 目录的上层目录**，而不是 `board.yml` 文件。模块的 `build.settings.board_root` 也能提供搜索根，这是前面先发现模块再找板的原因。

`SOC_ROOT`、`DTS_ROOT` 分别扩展 SoC 和设备树相关文件的查找范围，各有目录约定。新增驱动、板、SoC 是不同工作，不能只增加 BOARD_ROOT 就声称芯片已完成支持。依据：[BOARD 变量参考](https://docs.zephyrproject.org/latest/build/cmake-ref/variable/BOARD.html)（原件 `doc/build/cmake-ref/variable/BOARD.rst`，第 4 行附近）；[BOARD_ROOT 变量参考](https://docs.zephyrproject.org/latest/build/cmake-ref/variable/BOARD_ROOT.html)（原件 `doc/build/cmake-ref/variable/BOARD_ROOT.rst`，第 4 行附近）；[板选择的说明与实现（第 6 行）](../../zephyr/cmake/modules/boards.cmake)（原件 `cmake/modules/boards.cmake`，第 6 行附近）；[外部项目模块说明](https://docs.zephyrproject.org/latest/develop/modules.html)（原件 `doc/develop/modules.rst`，第 3 行附近）。

<a id="section-9-1-4"></a>

### 9.1.4 CONF_FILE 选文件，Kconfig 决定有效值

打开 [samples/hello_world/prj.conf](../../zephyr/samples/hello_world/prj.conf)，里面只有一行注释 `# nothing here`。这个应用没有要求打开串口，为什么在 AN386 上仍会编进 UART 驱动？先看应用提供的是哪份输入，再看板的默认配置。

在 [cmake/modules/configuration_files.cmake](../../zephyr/cmake/modules/configuration_files.cmake) 中搜索 `if(NOT DEFINED CONF_FILE)`。默认分支用 `NAMES "prj.conf"` 查找应用配置，也会查找与 SoC 和板匹配的片段。需要改变应用输入时，有两种选择：

假设已在应用配置目录准备好 `prj.conf` 和 `test.conf`。要验证一项临时改动，应保留自动找到的输入。若要验证精确指定的一组文件，则自己给全基础列表。

| 试验目的 | 配置命令参数 | 应用 `find_package` 前的等效单一来源写法 |
| --- | --- | --- |
| 只用指定的应用基础片段 | `"-DCONF_FILE=prj.conf;test.conf"` | `set(CONF_FILE prj.conf test.conf)` |
| 在原有选择后再读一份 | `-DEXTRA_CONF_FILE=test.conf` | `list(APPEND EXTRA_CONF_FILE test.conf)` |

相对文件名从 `APPLICATION_CONFIG_DIR` 解读，通常是应用目录。前者改变应用片段的自动选择，板的默认配置仍参与求值。后者不会替换主文件。这里和下一节的参数都可直接交给 `cmake`，也可放在 `west build` 的 `--` 后。

两者接受的是路径。文件中请求的功能还要与板的默认值和 Kconfig 依赖一起求值。有效结果写入 `zephyr/.config`，C 代码可用的宏写入 `zephyr/include/generated/zephyr/autoconf.h`。

如果请求了驱动，而它依赖的总线没有启用，就要读配置阶段的 Kconfig 诊断，再检查 `zephyr/.config` 中的最终值。

把这条规则落到当前控制台：`mps2_an386_defconfig` 默认请求 `SERIAL`、`CONSOLE` 和 `UART_CONSOLE`；`drivers/serial/Kconfig.cmsdk_apb` 定义的 `UART_CMSDK_APB` 又依赖设备树给出的 `DT_HAS_ARM_CMSDK_UART_ENABLED`，条件满足时默认开启。最终 `.config` 的 `CONFIG_UART_CMSDK_APB=y`，才是下一步 CMake 选入驱动文件时读取的值。不是在应用里随便写一个同名变量就能跳过这些依赖。[UART 配置定义（第 6 行）](../../zephyr/drivers/serial/Kconfig.cmsdk_apb)。

<a id="section-9-1-5"></a>

### 9.1.5 设备树输入怎样成为编译信息

要把控制台从 UART0 换成 UART1，改软件开关能改变引脚接线吗？先从板的 `.dts` 和 SoC 的 `.dtsi` 建立设备树，再把应用的修改叠加上去。假设 `uart1.overlay` 已放在应用配置目录，可按下面两种意图交给 [configuration_files.cmake](../../zephyr/cmake/modules/configuration_files.cmake)。

| 要保留什么 | 配置命令参数 | 应用 `find_package` 前的写法 |
| --- | --- | --- |
| 保留板描述，自选基础 overlay | `-DDTC_OVERLAY_FILE=uart1.overlay` | `set(DTC_OVERLAY_FILE uart1.overlay)` |
| 还要保留自动选中的应用 overlay | `-DEXTRA_DTC_OVERLAY_FILE=uart1.overlay` | `list(APPEND EXTRA_DTC_OVERLAY_FILE uart1.overlay)` |

两项都可以按应用顺序列多个文件，命令行用带引号的分号列表。[dts.cmake](../../zephyr/cmake/modules/dts.cmake) 先用基础列表，再用追加列表。同一属性被重新赋值时，后面的值生效。两节的 `EXTRA_` 文件列表使用 `MERGE REVERSE`，普通单镜像且无 snippets 时按应用当前值、环境、缓存的顺序合并，去重保留最后出现的位置。它与稍后模块根的合并顺序不同。

沿 AN386 的控制台看这次配置。板文件 `mps2_an386.dts` 包含 `mps2_base.dtsi`。后者把控制台指向 `uart0`，在这个节点写入设备类型 `compatible = "arm,cmsdk-uart"` 和寄存器范围 `reg = <0x40004000 0x1000>`。地址来自这份板的硬件描述。另一份文件 `dts/bindings/serial/arm,cmsdk-uart.yaml` 声明此类 UART 的 `reg` 属性必须存在。这样的文件叫设备树绑定（binding），用来规定工具怎样解释和检查这一类节点。[MPS2 的 UART 节点](../../zephyr/boards/arm/mps2/mps2_base.dtsi) · [CMSDK UART 绑定](../../zephyr/dts/bindings/serial/arm,cmsdk-uart.yaml)

在本章修订中，`dts.cmake` 先运行预处理器展开包含文件，再把设备树和绑定搜索目录交给 `gen_edt.py`。脚本调用 Python 的 `edtlib.EDT`，按节点的 `compatible` 找到匹配的绑定，并校验属性。构建目录的 `zephyr/zephyr.dts` 可用来核对最终节点值。`gen_defines.py` 根据解析结果生成 `zephyr/include/generated/zephyr/devicetree_generated.h`，在该文件中搜索 `uart_40004000_REG_IDX_0_VAL_ADDRESS`，可以看到数值旁边的注释 `0x40004000`。这样就能从编译期地址一路查回板上的硬件描述。[官方绑定匹配与校验说明](https://docs.zephyrproject.org/latest/build/dts/bindings-intro.html) · [实验修订的设备树解析入口（第 45 行）](../../zephyr/scripts/dts/gen_edt.py)

启用外设一般还涉及 Kconfig 选择驱动，所以“设备树节点 okay”与“驱动功能启用”需要分别成立。这正是 Zephyr 没有把所有配置都混进一个 CMake 变量的原因：硬件数据、功能依赖和目标构建关系由各自工具处理，再共同进入固件。依据：[设备树配置入口（第 9 行）](../../zephyr/cmake/modules/dts.cmake)（原件 `cmake/modules/dts.cmake`，第 9 行附近）；[构建阶段说明](https://docs.zephyrproject.org/latest/build/cmake/index.html#build-and-configuration-phases)（原件 `doc/build/cmake/index.rst`，第 52 行附近）。

驱动通过 `zephyr/devicetree.h` 提供的接口使用生成的硬件信息。下面的图沿两个方向读：设备树一支给驱动提供该实例的地址，配置一支让构建系统把相应驱动源文件加入镜像。

![设备树输入怎样成为编译信息](assets/p011-diagram-01.svg)

**读图**　沿 uart0 的硬件描述向右可找到设备树生成头，沿配置定义和片段可找到 .config 与选源脚本。开启 UART_CMSDK_APB 时两条支路汇入同一个驱动编译动作。

分别追踪“源文件是否加入”与“实例使用哪些地址”，不能把两者合成一个开关。

从完整硬件支持看，UART 只是其中一项。复位/向量/C 运行环境由 Cortex-M 的 `reset.S`、`vector_table.S`、`prep_c.c` 实现；`irq_manage.c` 通过 CMSIS NVIC 接口管理中断；`cortex_m_systick.c` 提供系统时钟；DTS 与共用链接脚本决定内存布局；GPIO/pinctrl 各有内置驱动。它们都有可追的 CMake 选择规则，本次编译并不是绕过硬件抽象直接执行应用。

MPS2 另外也有 [Arm Keil 独立 BSP Pack](https://www.keil.arm.com/packs/v2m-mps2_cmx_bsp-keil/boards/)。这说明“厂商提供包”与“当前 Zephyr 构建采用哪些实现”是两件事；本例使用 Zephyr 架构/SoC/驱动与外部 CMSIS，没有直接把那个 Pack 加入构建。P007 的职责对照表列出完整来源，这里继续用一条 UART 路径展示查证方法。

该驱动第 27 行起定义 CMSDK UART 寄存器结构，第 113 行直接写波特率寄存器；实例的寄存器基址由第 515 行 `DT_INST_REG_ADDR(n)` 取得。**MPS2 的这项硬件支持已由 Zephyr 内置驱动实现**，没有要求另下载一个 MPS2 HAL/DDL。其他芯片驱动可以采用另一种实现：调用厂商 HAL 函数；那时再根据它的 include、调用和模块 CMake 查外部厂商库，不能由“同为 Arm”推断。依据：[板级 UART 节点（第 116 行）](../../zephyr/boards/arm/mps2/mps2_base.dtsi)、[CMSDK UART 驱动（第 104 行）](../../zephyr/drivers/serial/uart_cmsdk_apb.c)。


<a id="section-9-1-6"></a>

### 9.1.6 对照配置结果和编译任务

要从固件中的设备对象反查它的来源，可以打开[设备树与配置产物的并行通路](assets/p011-diagram-02.svg)。沿驱动编译的输入往回看，`.config` 解释源码是否入选，硬件生成头解释这份源码为哪些节点建立实例。

打开同一输出目录，在 `zephyr/zephyr.dts` 中核对控制台节点的 `compatible` 和 `status`，在 `zephyr/.config` 中查 `CONFIG_UART_CMSDK_APB=y`，然后在 `compile_commands.json` 中找 `uart_cmsdk_apb.c`。

若最终 DTS 中能找到 UART，编译清单中却没有相应驱动，先查配置开关及其依赖，再查 `drivers/serial/CMakeLists.txt` 的选源条件。想区分“驱动编进来了”和“该节点生成了可用的设备实例”，可跟着 [P03 的双串口实验](../P03_zephyr_project_architecture/P008_从配置产物追到驱动实例.md#console-overlay-check)核对两个目标地址。[构建与配置阶段](../../zephyr/doc/build/cmake/index.rst) · [设备树产物和生成头文件](../../zephyr/doc/build/dts/howtos.rst)

<a id="toolchain-contract"></a>

<a id="section-9-2"></a>

## 9.2 从编译命令辨认工具链输入

选定上一步查到的驱动编译命令。开头是要执行的编译器，后面是传给它的参数。即使两个人把 SDK 放在不同目录，同一块板仍然要求兼容的 CPU 指令集。把程序路径和 `-mcpu` 各抄一项，就能分别回查工具位置和板目标。

需要核对独立工具链时，按[从目标文件核对交叉工具链](reference/从目标文件核对交叉工具链.md)生成并读回一个对象。这个实验不需要更换应用或开发板。

<a id="module-contract"></a>
<a id="section-9-3"></a>

## 9.3 从包含路径辨认外部依赖

再看同一条编译命令的 `-I` 参数。如果它指向 CMSIS 的 `Core/Include`，先对照构建目录中的 `zephyr_modules.txt` 确认源码根，再读该模块的接入脚本，找出它在什么条件下把目录交给目标。此处只反查已有依赖。

[从 CMSIS 头文件反查模块入口](reference/从CMSIS头文件反查模块入口.md)给出逐项核对方法。若问题是怎样引入自己维护的库，继续读[模块发现与接入](../P03_zephyr_project_architecture/P003_自定义源码模块与配置开关.md)。若问题是为何重配仍沿用旧值，沿本章使用的构建目录进入下一章。

<a id="input-lifetime"></a>


---

上一章　[第 8 章 · west 工作区与构建入口](P008_west工作区与构建入口.md)　·　下一章　[第 10 章 · 从构建目录读懂一次 Zephyr 构建](P010_CMake缓存与构建排错.md)
