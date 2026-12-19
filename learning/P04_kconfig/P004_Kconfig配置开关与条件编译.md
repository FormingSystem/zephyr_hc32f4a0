---
id: zephyr-kconfig-selection
title: Kconfig 配置开关与条件编译
kind: engineering
status: maintained
domains: [zephyr, kconfig, cmake]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 第 4 章　Kconfig 配置开关与条件编译

一份产品固件需要问候功能，另一份要去掉它。两个版本都要维护同一份应用和同一个库。如果只删掉库的实现，应用还在调用它，链接就会失败。怎样让一个选择同时控制实现和调用？

[P03 的模块发现](../P03_zephyr_project_architecture/P003_自定义源码模块与配置开关.md)解释了根目录怎样交给 Zephyr。本章保持模块根、应用、板和工具链不变。先看同一个配置结果怎样交给两个读取者，再用两份独立构建目录验证预测。即使没有做模块实验，也可以直接用本章的[九份独立实验文件](labs/p006/README.md)。

<a id="section-4-1"></a>
<a id="section-4-1-1"></a>

## 4.1 一个布尔选择怎样同时控制两个源文件

### 4.1.1 定义、请求和生效值分别在哪里

模块作者知道自己的功能有哪些选项，应用作者知道产品要用哪些功能。板和其他软件又可能对这些选项提出限制。Zephyr 把这些信息交给 Kconfig 求值，再把同一份结果交给构建脚本和编译器。因此阅读配置时，要区分三个位置。

| 谁做决定 | 本章文件中的写法 | 这个位置能说明什么 |
| --- | --- | --- |
| 模块作者定义选项 | `Kconfig` 中 `config APP_GREETING`、`bool`、`default n` | 定义一个默认关闭的布尔符号，提示文字让使用者可以设置它 |
| 应用作者请求取值 | `prj.conf` 中 `CONFIG_APP_GREETING=y` | 本应用希望打开功能。附加片段可以提出后续请求 |
| Kconfig 求值 | 生成的 `zephyr/.config` | 在当前依赖条件下实际有效的值。应修改输入后重新配置，手改生成文件不能作为项目配置交付 |

符号在定义处叫 `APP_GREETING`。配置片段、CMake 和 C 代码使用带前缀的 `CONFIG_APP_GREETING`。本例没有额外依赖，后读入的 `n` 能将先前的 `y` 关掉。如果另一个选项写了 `depends on UART_CONSOLE`，就还要检查该依赖是否成立。未定义符号、依赖未满足、明确关闭是三种不同原因。[官方配置说明](https://docs.zephyrproject.org/latest/build/kconfig/setting.html) · [本版配置说明](../../zephyr/doc/build/kconfig/setting.rst)

<a id="section-4-1-2"></a>

### 4.1.2 为什么目录里有 Kconfig，应用才有可能认识这个开关

沿综合图找到 `Kconfig/Kconfig.modules`。它把模块的定义文件接进配置树。另一条线从应用的 `prj.conf` 出发。两条线在求值处汇合。先看汇合点和右侧两条橙线，左侧具体命令在 4.3 使用。

![同一配置结果怎样决定库的实现和应用的调用，分别保留两条构建入口](assets/p003-component-boundaries.svg)

[configuration_files.cmake](../../zephyr/cmake/modules/configuration_files.cmake) 选择要读的文件，[kconfig.cmake](../../zephyr/cmake/modules/kconfig.cmake) 调用 [kconfig.py](../../zephyr/scripts/kconfig/kconfig.py) 处理符号定义和配置请求。后续有两个不同的决定。

- **先选源文件。** CMake 读入 `.config` 的结果，模块脚本的 `if(CONFIG_APP_GREETING)` 决定是否登记 `greeting.c`。关闭时编译清单里不再有这个文件。
- **再选应用代码。** 编译 `main.c` 时预处理器读取 `zephyr/include/generated/zephyr/autoconf.h`。开启时生成 `#define CONFIG_APP_GREETING 1`，关闭时该宏未定义。应用用同一条件包围头文件和函数调用，关闭时编译备用分支。

可以先做一个预测。若关闭后仍然引用头文件，可能在预处理时就因缺少包含目录失败。若自行保留声明而继续调用，链接器就会找不到实现。比较两个版本时，要同时看 `.config`、编译清单和运行输出。

<a id="section-4-2"></a>

## 4.2 在独立的工程中加入问候开关

<a id="section-4-2-1"></a>

### 4.2.1 给已有组件增加一份定义文件

本章使用独立副本，P03 的 `module-lab/` 保持原样。沿用 [AN386 首次构建](../P02_zephyr_make_project/P007_选择应用与硬件目标并构建.md) 的环境。从 Zephyr 源码根在 UCRT64 中执行 `export ZEPHYR_BASE="$PWD"`。以下 `../` 从这里计算。只使用本章这一份组件，避免追加两个同名副本。

组件和应用共九份[配套原件](labs/p006/README.md)。按下列布局把工作副本与现有源码、依赖放在一起。

本章读者自行创建模块根 **`../components/app_greeting`**，应用另放在 **`../applications/component_hello`**。二者不属于官方源码原有目录，也不是 west update 下载结果；先检查目标是否已存在，存在就读现有文件，不覆盖。

```text
<工作区>/
├── components/app_greeting/        # 本章自行创建，可供多个应用使用
│   ├── zephyr/module.yml           # 模块名和接入文件位置
│   ├── CMakeLists.txt              # 条件选择源文件与头文件目录
│   ├── Kconfig                     # 定义可见开关APP_GREETING
│   ├── include/app_greeting/greeting.h
│   └── src/greeting.c
├── applications/component_hello/   # 本章自行创建，含 main.c、CMakeLists.txt、prj.conf、off.conf
├── modules/hal/cmsis_6/            # P02 第 5 章已准备的外部依赖
└── <Zephyr 源码根>/                # 当前工作目录，$ZEPHYR_BASE 指向这里
```

可以在 VS Code 新建这些目录和文件，依次填写下述完整内容；也可以打开 [create-greeting-component 完整操作](commands/current/P004_Kconfig配置开关与条件编译/complete/create-greeting-component.txt)，在 UCRT64 一次复制执行。该命令块检查模块根尚不存在才创建全部文件，避免覆盖读者已有组件。

在模块的 `zephyr/module.yml` 保留原来的 CMake 入口，并加上 `kconfig: Kconfig`。这样在判断是否编译组件之前，配置系统就能读取开关定义。

```yaml
# SPDX-License-Identifier: Apache-2.0
name: app_greeting
build:
  cmake: .
  kconfig: Kconfig
```

**第三步，核对声明指向的两个入口。**

*  `name: app_greeting` 给模块命名。
* `cmake: .` 让 CMake 后续执行 `<根>/CMakeLists.txt`，`kconfig: Kconfig` 让 Kconfig 载入 `<根>/Kconfig`。两个路径都从 `app_greeting/` 算起。首次配置后，在 `zephyr_modules.txt` 查模块名、根路径和 CMake 入口目录，在 `Kconfig/Kconfig.modules` 查指向这个根下 `Kconfig` 的那一行。两项都存在，再检查 `.config` 和编译清单。

新建模块根 `Kconfig`，定义带提示文字的可见布尔项：

```kconfig
# SPDX-License-Identifier: Apache-2.0
config APP_GREETING
    bool "Application greeting component"
    default n
    help
      Build the reusable greeting function for this application.
```

**对应模块根 `Kconfig` 第 2—4 行：**

* `config APP_GREETING` 定义符号，
* `bool` 声明它是开关，`default n` 让它默认关闭。

应用的 `prj.conf` 则用带前缀的 `CONFIG_APP_GREETING=y` 为该符号赋值。这里先定义它，后面应用才能合法赋值；仅在 prj.conf 写一个从未定义的 CONFIG 名称不会创建功能。默认值 n 表示模块即使被发现，也不默认把业务组件编进所有应用。

<a id="section-4-2-2"></a>

### 4.2.2 用求值结果决定是否登记实现

新建模块根 `CMakeLists.txt`：

```cmake
# SPDX-License-Identifier: Apache-2.0
if(CONFIG_APP_GREETING)
  zephyr_library()
  zephyr_library_sources(src/greeting.c)
  zephyr_include_directories(include)
endif()
```

**对应模块根 `CMakeLists.txt` 第 2—6 行：**

* `if(CONFIG_APP_GREETING)` 读取 Kconfig 合并结果；

* 开启时，第 3 行 `zephyr_library()` 建库，
* 第 4 行 `zephyr_library_sources(src/greeting.c)` 加入实现，
* 第 5 行 `zephyr_include_directories(include)` 提供头文件目录；
* 关闭时整个 `if` 块不执行。
* 模块仍然可以出现在 `zephyr_modules.txt`，但 `greeting.c` 不会因此自动编译。

`zephyr_library` 等是 Zephyr 提供的 CMake 扩展，不是需要下载的 shell 程序。普通 CMake target/使用要求机制在 [P02 P006 原生 CMake](../P02_zephyr_make_project/P006_原生CMake与目标模型.md) 进一步展开。[模块 Build integration](https://docs.zephyrproject.org/latest/develop/modules.html#build-system-integration)；本地 `doc/develop/modules.rst` 与 `cmake/modules/extensions.cmake`。

复制[公开头文件 `include/app_greeting/greeting.h`](labs/p006/components/app_greeting/include/app_greeting/greeting.h)和[实现 `src/greeting.c`](labs/p006/components/app_greeting/src/greeting.c)，保留两者相对模块根的路径。头文件声明 `const char *app_greeting_message(void)`，实现返回字符串 `"Hello from app_greeting"`。应用只通过公开头文件调用这个函数。

<a id="section-4-2-3"></a>

### 4.2.3 在应用里请求取值并保护调用

创建 `../applications/component_hello` 及其 `src` 子目录；目标已有时不覆盖。完整创建命令在 [create-component-application 完整操作](commands/current/P004_Kconfig配置开关与条件编译/complete/create-component-application.txt)，文件内容与下面完全相同。

应用根的 `CMakeLists.txt`：

```cmake
# SPDX-License-Identifier: Apache-2.0
cmake_minimum_required(VERSION 3.28.0)

find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})
project(component_hello)

target_sources(app PRIVATE src/main.c)
```

**对应应用 `CMakeLists.txt`：**

* 第 4 行 `find_package(Zephyr …)` 加载 Zephyr，
* 第 5 行 `project(component_hello)` 给应用命名，
* 第 7 行 `target_sources(app PRIVATE src/main.c)` 把业务源码加入 Zephyr 已建立的 `app` 目标。应用没有直接 `add_subdirectory` 进入组件目录；本章通过模块机制接入组件，使路径由具体构建输入控制。

应用根新建 `prj.conf`：

```ini
# SPDX-License-Identifier: Apache-2.0
CONFIG_APP_GREETING=y
```

再创建 `off.conf`，暂时不用于第一遍构建：

```ini
# SPDX-License-Identifier: Apache-2.0
CONFIG_APP_GREETING=n
```

新建 `src/main.c`：

```c
/* SPDX-License-Identifier: Apache-2.0 */
#include <zephyr/kernel.h>
#include <zephyr/sys/printk.h>

#if defined(CONFIG_APP_GREETING)
#include <app_greeting/greeting.h>
#endif

int main(void)
{
#if defined(CONFIG_APP_GREETING)
	printk("%s\n", app_greeting_message());
#else
	printk("Greeting component is disabled\n");
#endif

	return 0;
}
```

**对应 `src/main.c` 的两处 `#if defined(CONFIG_APP_GREETING)`：** 文件开头的条件控制是否包含组件头文件，`main()` 内的条件控制是否调用 `app_greeting_message()`；关闭时两处一起排除，转入 `#else` 打印应用自己的提示。这与模块 CMake 的条件一致，否则关闭组件后应用仍调用函数，就会产生链接时 undefined reference。该示例特意只有一个开关，便于同时检查调用方和提供方。

应用没有写 BOARD，也没有复制 MPS2 的启动文件。下一节配置时仍选择官方 mps2/an386，借用其已有平台支持。真正变化的是业务应用和额外组件。

<a id="section-4-3"></a>

## 4.3 构建开启版，追踪组件怎样进入固件

应用和组件都已就位。先向配置命令提供组件根，沿发现记录、Kconfig 结果与编译清单追踪开启版。

<a id="section-4-7-7"></a>
<a id="section-4-1-7"></a>

<a id="section-4-3-1"></a>

### 4.3.1 使用默认应用配置构建开启版

先构建开启版，预期 `prj.conf` 请求的 `y` 生效。使用现有工作区和 CMSIS_6。使用源码归档时可直接转到 [4.3.4](#section-4-3-4)。[完整命令](commands/current/P004_Kconfig配置开关与条件编译/complete/build-component-on.txt)

```bash
# P004 4.3.1 在 UCRT64 中构建问候组件开启版
cd "$ZEPHYR_BASE"
source .venv/Scripts/activate
export ZEPHYR_BASE="$PWD"

# -b mps2/an386 由 west 转成 CMake 的 -DBOARD=mps2/an386，应用目录交给 -S。
# -d 选择本次构建目录。west 配置时把它交给 -B，随后对同一目录执行 cmake --build。
# -- 之后是 CMake 配置参数。EXTRA_ZEPHYR_MODULES 在清单项目根之外追加 app_greeting 根，CMSIS 仍由清单提供。
# CMAKE_EXPORT_COMPILE_COMMANDS=ON 让 CMake 导出 compile_commands.json，可查 greeting.c 的实际编译命令。
west build -b mps2/an386 ../applications/component_hello \
  -d build/learning-tools/p006/component_hello \
  -- "-DEXTRA_ZEPHYR_MODULES=$PWD/../components/app_greeting" \
  -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
```

从命令里任选一个实参，沿它自己的线向右读。图中的 A1–A6 对应[前面的综合图](#section-4-1-2)，这里画的是这一次构建实际选中的文件和产物。

![开启版 west build 的实参分别如何定位 AN386、应用、构建目录、组件及编译清单，最后生成 ELF](assets/p003-west-build-component-on.svg)

**跟一次组件选源。** 从 `--` 后的 `-DEXTRA_ZEPHYR_MODULES=$PWD/../components/app_greeting` 出发，west 把它交给 CMake。沿 A3 的线，脚本实际打开 `../components/app_greeting/zephyr/module.yml`，登记组件的 `Kconfig` 和 `CMakeLists.txt`。再沿应用路径那条线，`component_hello/prj.conf` 请求 `CONFIG_APP_GREETING=y`。这两路输入在 A4 求值，A5 因此把 `src/greeting.c` 加入组件库。

<a id="section-4-7-8"></a>
<a id="section-4-1-8"></a>

<a id="section-4-3-2"></a>

### 4.3.2 追踪一个值的两处用途

如果两个副本并存，先沿图检查本次选中的根，避免把P03 的无条件版本当成本章的组件。

![从候选根核对本章的模块声明、配置入口和构建入口](assets/p003-module-root-probe.svg)

打开刚生成的 `zephyr_modules.txt`，在 `app_greeting` 那一行从左向右读三个字段：模块名、模块根、CMake 入口目录。这里后两项相同，因为声明写的是 `cmake: .`。再打开 `Kconfig/Kconfig.modules`，找到指向同一根下 `Kconfig` 的 `osource` 行。这两份记录对应[综合图](#section-4-1-2)右侧的两个出口。

继续沿[总图中的两条橙线](#section-4-1-2)走。`.config` 的 `CONFIG_APP_GREETING=y` 让 CMake 的 `if()` 选入 `greeting.c`。`autoconf.h` 中的 `#define CONFIG_APP_GREETING 1` 则让 `main.c` 的 `#if defined(...)` 保留调用。对照同一构建目录，就能从“发现这个根”一直查到“这份源码有没有编译”。

关闭版仍会读取 `module.yml`，所以发现记录里仍有 `app_greeting`。改变的是 `.config` 里的开关和编译清单里的 `greeting.c`。

这是<span style="color:var(--typora-code-color-175cd3, #175cd3)">调用方提供位置、模块提供规则、应用提出需求</span>的合作。<span style="color:var(--typora-code-color-b54708, #b54708)">模块发现成功只是中间一步</span>，不能直接跳到“函数已在固件中”。

<a id="section-4-7-9"></a>
<a id="section-4-1-9"></a>

<a id="section-4-3-3"></a>

### 4.3.3 按发现、配置、编译、链接四步检查

4.3.1 构建成功后，在 UCRT64 打开 `build/learning-tools/p006/component_hello`。下表文件均相对这个目录；需要逐项查询时使用 [check-component-on 完整操作](commands/current/P004_Kconfig配置开关与条件编译/complete/check-component-on.txt)，它读取的也是同一目录：

| 检查点 | 观察文件 | 应有结果 |
| --- | --- | --- |
| 目录是否被接收 | `zephyr_modules.txt` | `app_greeting` 与真实模块根 |
| 功能是否被选择 | `zephyr/.config` | `CONFIG_APP_GREETING=y` |
| 源码是否选入编译 | `compile_commands.json` | `greeting.c` 条目及组件 include 路径；成功构建日志与目标文件另确认执行结果 |
| 应用是否链接完成 | `zephyr/zephyr.elf` | 构建成功产生 ELF |

这些文件都相对本次 `build/learning-tools/p006/component_hello`。`zephyr_modules.txt` 是发现记录，`.config` 是合并结果，编译数据库记录源文件输入，ELF 是链接产物。不要只看第一项就宣布整个接入完成。

仅完成构建时，不能把设计中的问候字符串当成已观察到的运行输出；成功链接与实际执行需要分别证明。4.4.2 保留了配套示例的 QEMU 运行观察，供完成构建后对照。

<a id="section-4-7-11"></a>
<a id="section-4-1-11"></a>

<a id="section-4-3-4"></a>

### 4.3.4 归档环境中的 CMake 构建

沿[原理图的 B 路](#section-4-1-2)，在终端亲自完成配置和构建两次调用。这里的 `-DZEPHYR_MODULES` 取代默认模块候选列表。即使电脑上已安装 west，或在现有工作区中运行这条命令，本次选用的模块根仍由显式列表决定。CMSIS_6 提供本例所需的内核头文件，`app_greeting` 提供问候函数。构建目录 `component_hello-manual` 单独保存这组输入。

```bash
# UCRT64；起点为 Zephyr 源码根，应用、组件和 SDK 已就绪。
cd "$ZEPHYR_BASE"
source .venv/Scripts/activate
workspace_dir="$(cygpath -am ..)"
# -S 选择应用，-B 单独保存手动配置，-G Ninja 生成后端规则。BOARD 仍选 mps2/an386。
# ZEPHYR_MODULES 用完整列表替代工作区项目枚举。双引号让两个根和中间的分号作为一个参数传入。
# 导出编译清单以查 greeting.c。只有生成成功，&& 才让 cmake --build 在同一目录启动 Ninja。
cmake -S ../applications/component_hello \
  -B build/learning-tools/p006/component_hello-manual -G Ninja \
  -DBOARD=mps2/an386 \
  "-DZEPHYR_MODULES=$workspace_dir/modules/hal/cmsis_6;$workspace_dir/components/app_greeting" \
  -DCMAKE_EXPORT_COMPILE_COMMANDS=ON && \
cmake --build build/learning-tools/p006/component_hello-manual
```

![直接 CMake 的两个候选根怎样分别提供 CMSIS 头文件和问候实现](assets/p003-cmake-component-manual.svg)

[复制完整的 CMake 配置与构建命令](commands/current/P004_Kconfig配置开关与条件编译/complete/build-component-manual-modules.txt)。

在 `component_hello-manual/CMakeCache.txt` 中找 `ZEPHYR_MODULES`，本例的值应当是用分号隔开的两个根。再打开这个目录的 `zephyr_modules.txt`，可以逐行核对 `cmsis_6` 与 `app_greeting`。若当前 Python 已安装 west，脚本启动时仍可能通过 `west_projects()` 查询工作区信息；`parse_modules()` 收到显式的 `--modules` 后，采用的仍是命令行给出的列表。在没有安装 west 的 Python 环境中，CMake 可记录 `WEST:INTERNAL=WEST-NOTFOUND`，这两个本地模块仍能接入并链接出 ELF。[west 探测规则](../../zephyr/cmake/modules/west.cmake) · [模块候选列表的读取代码](../../zephyr/scripts/zephyr_module.py)

配置前须备齐应用、模块和 Python 构建依赖。SDK 沿用首次构建已注册的位置或当前终端的 `ZEPHYR_SDK_INSTALL_DIR`。更换板或启用新功能时，按实际依赖补全这份本地列表。

<a id="section-4-4"></a>

## 4.4 保留开启版，对照关闭版与运行结果

接下来只改变问候开关，单独保留第二份构建目录。比较时仍从相同的模块名和源文件名出发。

<a id="section-4-7-10"></a>
<a id="section-4-1-10"></a>

<a id="section-4-4-1"></a>

### 4.4.1 关闭功能，验证被发现与被编译的区别

去掉组件根会连同 `APP_GREETING` 的定义一起去掉。要比较开关效果，两次都得先找到同一个组件，只改交给 Kconfig 的应用配置片段。[配置文件选择脚本](../../zephyr/cmake/modules/configuration_files.cmake) 先选基础文件，再把额外文件排在后面。

| 这次想读什么 | 配置命令中的参数 | 写在应用的 `find_package` 前 |
| --- | --- | --- |
| 沿用默认 `prj.conf` | 两项都省略，使用新目录 | 不加设置 |
| 自己指定基础文件 | `-DCONF_FILE=prj.conf` | `set(CONF_FILE prj.conf)`，取代自动查找 |
| 保留默认输入，再关闭组件 | `-DEXTRA_CONF_FILE=off.conf` | `list(APPEND EXTRA_CONF_FILE off.conf)`，此后该应用每次配置都追加 |

两项都能接收按顺序排列的文件列表。这里的相对文件名从应用配置目录解析，本例就是 `component_hello/`。只比较一次开关时选最后一行的命令行写法，在 `west build` 的 `--` 后传入。若复用关闭版目录，重新配置时用 `-UEXTRA_CONF_FILE` 撤掉缓存项，并查看 `zephyr/.config` 的实际结果。

保留刚才开启状态的输出，使用另一个构建目录。仍然追加模块，额外用 `off.conf` 将应用开关改为 n。命令见 [build-component-off 完整操作](commands/current/P004_Kconfig配置开关与条件编译/complete/build-component-off.txt)。


```bash
# P004 4.4.1 在 Windows UCRT64 中构建关闭版。ZEPHYR_BASE 指向 Zephyr 源码根。
# 沿用开启版的应用、模块和项目 venv，确认 off.conf 与 prj.conf 位于同一应用目录。
cd "$ZEPHYR_BASE"
source .venv/Scripts/activate
export ZEPHYR_BASE="$PWD"
# -b mps2/an386 和应用目录分别交给 CMake 的 BOARD 与 -S。-d 对应 -B，另存关闭版。
# west 将 -- 后的三个 -D 转交给 CMake。EXTRA_ZEPHYR_MODULES 仍追加 app_greeting 根。
# EXTRA_CONF_FILE 相对应用配置目录解析。先读 prj.conf 的 y，再用 off.conf 中的 n 覆盖。
# CMAKE_EXPORT_COMPILE_COMMANDS=ON 导出编译数据库，核对其中有 main.c，且没有 greeting.c。
west build -b mps2/an386 ../applications/component_hello \
  -d build/learning-tools/p006/component_hello-off \
  -- "-DEXTRA_ZEPHYR_MODULES=$PWD/../components/app_greeting" \
  -DEXTRA_CONF_FILE=off.conf \
  -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
```

![关闭版的七项输入怎样仍登记 app_greeting、撤去 greeting.c 的规则并保留 main.c 的备用分支](assets/p003-west-build-component-off.svg)

若走[直接 CMake 路线](#section-4-3-4)，把同一个 `-DEXTRA_CONF_FILE=off.conf` 加在 `cmake -S` 的配置命令里，将 `-B` 和随后 `cmake --build` 的目录都换成 `build/learning-tools/p006/component_hello-manual-off`。这样可以保留开启版供对照。[应用配置文件的路径规则](https://docs.zephyrproject.org/latest/build/kconfig/setting.html#the-initial-configuration) 关闭版的逐参数执行图见 [4.4.1](#section-4-4-1)。

**怎样确认追加成功？** 首次配置关闭版时，在终端输出中应先看到合并 `prj.conf`，随后看到合并 `off.conf`。CMake 的 `kconfig.cmake` 按这个顺序把文件交给 `kconfig.py`。对本例的布尔开关，后读到的 `CONFIG_APP_GREETING=n` 覆盖先前的 `y`。打开关闭版构建目录里的 `zephyr/.config`，应看到 `# CONFIG_APP_GREETING is not set`；开启版同一位置是 `CONFIG_APP_GREETING=y`。以后要改这个请求，编辑应用目录中的配置片段并重新构建，工具会重新生成结果。[合并顺序的源码](../../zephyr/cmake/modules/kconfig.cmake)

从[综合图](#section-4-1-2)的 A3 分两路查。沿 `cmake: .` 到 `zephyr_modules.txt`，仍能找到模块根。沿 `kconfig: Kconfig` 到 A4，`off.conf` 的最后一次赋值让 `APP_GREETING` 取 `n`。前一路说明 CMake 能找到模块的构建文件，后一路决定执行到 `if(CONFIG_APP_GREETING)` 时是否进入条件块。

A5 跳过组件库和 `src/greeting.c`。同时，生成的 `autoconf.h` 中没有 `CONFIG_APP_GREETING`，编译应用时两处 `#if` 都不成立，留下 `#else` 中的提示。A6 到生成 ELF 为止，运行时的输出在下一节核对。

`EXTRA_CONF_FILE` 是附加应用配置，保留默认 prj.conf，再加载这里的覆盖值。用 [check-component-off 完整操作](commands/current/P004_Kconfig配置开关与条件编译/complete/check-component-off.txt) 检查 `build/learning-tools/p006/component_hello-off`：其 `zephyr_modules.txt` 仍有 app_greeting，`zephyr/.config` 应是 `# CONFIG_APP_GREETING is not set`，编译数据库应没有 greeting.c，应用仍可链接。

这说明“下载/创建到磁盘”“被识别为模块”“配置选中组件”“源文件参加编译”是不同阶段。关闭普通功能不需要删除模块，也不需要卸载 SDK。恢复开启时构建 `build/learning-tools/p006/component_hello` 即可，关闭版则为同级 `component_hello-off`；两个目录分别保留各自输入，不把 off.conf 的缓存混入原目录。

<a id="section-4-7-12"></a>
<a id="section-4-1-12"></a>

<a id="section-4-4-2"></a>

### 4.4.2 两次构建的结果与串口输出

两次构建都选择 AN386，各用一个新的构建目录。用 QEMU 分别运行两个目录里的 `zephyr/zephyr.elf`，再对照下表查看模块发现、源文件编译和串口输出各有什么变化。

| 比较位置 | 开启问候组件 | 使用 `off.conf` 关闭组件 |
| --- | --- | --- |
| `zephyr_modules.txt` 是否有 `app_greeting` | 有 | 有 |
| 编译数据库中的 `greeting.c` | 1 条 | 0 条 |
| 模拟串口输出 | `Hello from app_greeting` | `Greeting component is disabled` |

<span style="color:var(--typora-code-color-18794e, #18794e)">两次都能找到同一份问候模块</span>，说明传入的组件根在两次配置中都被发现。

差别出现在选源和应用调用两处：关闭后，组件库不再编译这份实现，应用走备用分支。编译清单能验证第一项变化，运行对应的 ELF 才能看到第二项变化产生的问候文本。

---

[上一章　配置片段的合并与输出](P003_配置片段的合并与输出.md) · [专题大纲](大纲.md) · [下一章　定义树与预处理语法](P005_定义树与预处理语法.md)
