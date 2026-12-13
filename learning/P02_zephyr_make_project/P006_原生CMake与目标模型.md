---
id: learning.cmake.native-foundation
title: 用 CMake 描述编译目标
kind: engineering
status: maintained
domains: [zephyr, cmake, tools]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 第 6 章　用 CMake 描述编译目标

一个 `main.c` 可以直接交给编译器。假如把其中一个函数移进库，谁告诉编译器去哪里找头文件，又是谁让链接器把这个库接回程序？先用一个普通 C 工程做出这个变化，再读 Zephyr 应用的 `find_package(Zephyr)`。

1. 只有一个源文件时，先生成可执行程序，分清配置、生成与构建各做了什么。
2. 把函数移进库后，用两个 CMake 目标表达谁提供实现、谁调用它。改一个输入，观察下一次要重编译哪些文件。

**实验环境**　使用 UCRT64 的主机 GCC 生成 Windows 程序。Linux 和原生 PowerShell 读者可先跟读目标关系，第 7 章另有对应终端的 Zephyr 首次构建。通过内部 Git、west 或离线包取得源码，沿用的仍是相同的构建模型。

[按步骤复制本章命令](commands/current/P006_原生CMake与目标模型/README.md)

<a id="section-6-1"></a>

## 6.1 先认识三种工作，而不是背三条命令

只有一个 `main.c` 时，直接调用编译器也能得到程序。文件变多后，我们还要描述哪些文件组成一个库、谁使用这个库、哪些头文件目录和编译条件应传给使用者，以及修改一个头文件后需要重编译哪些对象。这些关系不能靠“把目录里的所有文件都编译一次”表达。

CMake 执行项目的 `CMakeLists.txt` 和 `.cmake` 文件，建立目标及依赖，再将它们转换为所选构建工具的规则。选择 Ninja 生成器就得到 build.ninja，选择 Unix Makefiles 就得到 Makefile；对应执行器读取规则，决定需要更新的任务，再调用编译器、链接器等程序。这里的“目标”是 CMake 管理的构建对象，可能产生可执行文件、库，也可能表示自定义任务。

下面的图展开本章 Windows Ninja 实验。Linux 可以用 Make 完成同类构建，下一章提供完整 Zephyr 对照实验。需要区分的是：CMake 的“生成器”决定规则格式，Make/Ninja 是执行规则的程序，而 GCC 等编译器处理源语言。Linux 内核的 Kbuild 直接提供 Makefile/Kbuild 规则，不经过这里的 CMake 生成阶段；后续遇到 `make menuconfig` 时，要先确认命令正在读取哪个工程的规则。

![原生 CMake 生成规则，Ninja 调用编译器与链接器](assets/p007-diagram-01.svg)

**读图**　实线传递项目声明、规则或编译产物，虚线表示调用。配置并生成 out/build.ninja 后，cmake --build out 才启动 Ninja 执行任务。

CMake 建模和生成规则之后，<span style="color:var(--typora-code-color-175cd3, #175cd3)">Ninja 才按规则调用编译器</span>；my_app.exe 属于本章主机实验。

一次 `cmake -S ... -B ...` 通常连续完成 configure 和 generate，所以终端里相邻出现 `Configuring done` 与 `Generating done`。两者是同一次 CMake 调用中的不同工作，并不是必须分开执行的两个命令。配置阶段也可能做编译器探测；应用的完整编译和链接由后续构建阶段完成。

`CMakeLists.txt` 既是工程描述文件，也是用 CMake 语言写成、在配置阶段执行的脚本。它不直接交给 GCC，也不是预先写好的 Ninja 规则。依据：[CMake 构建系统手册](https://cmake.org/cmake/help/latest/manual/cmake-buildsystem.7.html)，本机原件为 CMake 安装根下 `share/cmake-<版本>/Help/manual/cmake-buildsystem.7.rst`。本章使用稳定的基础接口；本系列已安装的 CMake 4.4.x 满足下文声明的最低版本。

<a id="section-6-2"></a>

## 6.2 用两个文件创建一个普通工程

先从两份手写文件开始：在 `main.c` 写入口函数，在同级 `CMakeLists.txt` 用 `add_executable(my_app main.c)` 把它登记到目标 `my_app`。此时目录中只有输入，CMake 还没有生成任务。指定 `-B out` 配置以后，打开 `out` 才能看到构建规则；执行构建以后，才有可运行的程序。遇到失败时，先看是找不到源文件、没有生成规则，还是编译器执行失败，就能决定应回到哪一步。

<a id="section-6-2-1"></a>

### 6.2.1 工具、目录和文件来源

CMake、Ninja 和主机 GCC 的准备见 [P003 §3.1.1](P003_主机工具与Python环境_UCRT64.md#section-3-1-1)；本节创建自己的练习文件。

终端为 **Windows MSYS2 UCRT64 Bash**，从 Zephyr 源码根开始。本章把练习文件放在源码根的 `build/learning-tools/cmake-native/`，只是为了集中存放练习；它不是 Zephyr 应用，不读取 Zephyr 的根 CMakeLists.txt，也不使用 ARM SDK 编译器。`source/` 是本章自行创建的练习源码目录，`out/` 是 CMake 随后生成的构建目录。

先检查 P003 准备的 CMake 和 Ninja。本章要在 Windows 上直接运行实验程序，选择编译器时看它生成的程序要在哪里运行：

| 要运行的程序 | 使用的编译器 |
| --- | --- |
| 本章的 Windows 小程序 | UCRT64 主机 GCC |
| P004 准备的 ARM 固件 | SDK 中的 `arm-zephyr-eabi-gcc` |

```bash
# Windows UCRT64；源码根；只检查，不安装或编译。
# UCRT64，从含 VERSION 和 samples 的 Zephyr 源码根执行。
cmake --version
ninja --version
command -v gcc
gcc -dumpmachine
```

本例主机 GCC 的目标应为 `x86_64-w64-mingw32`。若缺失，只为这个主机练习安装 UCRT64 GCC：

```bash
# Windows UCRT64；任意目录；仅上一块确认缺少主机 GCC 时执行。
# 这是 Windows 主机练习编译器，不是 Zephyr ARM SDK。
pacman -S --needed mingw-w64-ucrt-x86_64-gcc
gcc -dumpmachine
```

包来源为 [MSYS2 UCRT64 GCC](https://packages.msys2.org/packages/mingw-w64-ucrt-x86_64-gcc)。若已有另一套 GCC，不用复制作者的安装盘符；先核对实际目标，避免误用 ARM 交叉编译器。此练习不需要 Python、west、CMSIS 或已连接开发板。

```text
zephyr-main/
└── build/learning-tools/cmake-native/   本章练习容器，自行创建
    ├── source/                        自行创建的 source tree
    │   ├── CMakeLists.txt              下面写入
    │   └── main.c                      下面写入
    └── out/                           后续 CMake 创建的 build tree
```

首次执行以下完整块。目录已存在会停止，避免覆盖此前练习；复习时直接阅读已有文件或先自行选择新的练习名称，不删除现有目录来“清理环境”。

```bash
# Windows UCRT64；源码根；前提：已确认主机 CMake、Ninja、GCC 可用。
# UCRT64，从含 VERSION 和 samples 的 Zephyr 源码根执行。
if test -e build/learning-tools/cmake-native/source; then
  printf '%s\n' '练习源码已存在，请先检查内容，不覆盖。'
else
  mkdir -p build/learning-tools/cmake-native/source
  cat > build/learning-tools/cmake-native/source/main.c <<'EOF'
#include <stdio.h>

int main(void)
{
    puts("Hello from native CMake");
    return 0;
}
EOF
  cat > build/learning-tools/cmake-native/source/CMakeLists.txt <<'EOF'
# 本教程自行创建的普通 CMake 工程，不是 Zephyr 官方文件。
cmake_minimum_required(VERSION 3.28)
project(native_demo LANGUAGES C)
add_executable(my_app main.c)
EOF
fi
```

### 6.2.2 逐行读懂项目入口

**定位到刚生成的 `build/learning-tools/cmake-native/source/CMakeLists.txt`**，以下行号指这个文件，而非上方创建文件的 Bash 块。第 2 行 `cmake_minimum_required(VERSION 3.28)` 声明最低 CMake 版本和相关策略基线，不安装 CMake。第 3 行 `project(native_demo LANGUAGES C)` 设置项目名称并启用 C 语言，因而触发相应编译器识别；项目名 `native_demo` 不自动等于生成的程序名。

第 4 行 `add_executable(my_app main.c)` 创建名为 `my_app` 的可执行目标，并把 `main.c` 加入其源码集合。`my_app` 是目标标识，`main.c` 是输入文件；在本例 Windows 平台上，构建后通常得到 `my_app.exe`。目标还可以设置输出名称，所以目标名、磁盘文件名、项目名是可以分别讨论的对象。

依据：[project](https://cmake.org/cmake/help/latest/command/project.html)、[add_executable](https://cmake.org/cmake/help/latest/command/add_executable.html)。本机原件分别为 CMake 安装根的 `Help/command/project.rst`、`Help/command/add_executable.rst` 所在帮助目录，不在 Zephyr 源码中。

<a id="section-6-2-3"></a>

### 6.2.3 先配置和生成，再编译和运行

```bash
# Windows UCRT64；源码根；前提：6.2.1 的两个练习文件已经创建。
# UCRT64，从含 VERSION 和 samples 的 Zephyr 源码根执行。
# -S 读取 source/CMakeLists.txt，-B 在 out 保存缓存，-G Ninja 让 CMake 写出 build.ninja。
cmake -S build/learning-tools/cmake-native/source \
  -B build/learning-tools/cmake-native/out -G Ninja
```

![第一阶段从 source 的工程声明到 out 里的程序与输出](assets/p007-diagram-01.svg)

`-S` 选择顶层 CMakeLists.txt 所在的源码目录；`-B` 选择独立的构建目录；`-G Ninja` 选择生成器，即要求 CMake 输出适合 Ninja 的规则。Ninja 必须已安装，`-G` 不会下载它。

先看 C 编译器识别是否指向主机工具，再看 `Configuring done`、`Generating done` 和输出目录。成功后 `out/CMakeCache.txt` 保存配置状态，`out/build.ninja` 保存规则。这时应用还没有完成编译。若配置失败，不继续下一块：缺 GCC 回 6.2.1，找不到 CMakeLists.txt 则核对 `-S` 和文件创建位置。

```bash
# Windows UCRT64；源码根；前提：上一块 configure/generate 正常结束。
# UCRT64，从含 VERSION 和 samples 的 Zephyr 源码根执行。
# --build 指向刚配置的 out，--parallel 4 限制并发数。成功才执行新生成的 my_app.exe。
if cmake --build build/learning-tools/cmake-native/out --parallel 4; then
  ./build/learning-tools/cmake-native/out/my_app.exe
else
  printf '%s\n' '本次构建失败，先检查第一处编译或链接错误。'
fi
```

预期程序输出 `Hello from native CMake`。`cmake --build` 根据这个构建目录已经选定的生成器调用 Ninja；并不是 CMake 自己替代了 GCC。条件分支确保本次构建失败时不会继续运行遗留的旧程序。

对这个已生成 Ninja 规则的目录，`ninja -C build/learning-tools/cmake-native/out` 是直接调用同一后端的形式。日常保留 `cmake --build` 即可，不必把两种形式每次都运行一遍。依据：[CMake 命令行配置与构建](https://cmake.org/cmake/help/latest/manual/cmake.1.html)，本机对应 `Help/manual/cmake.1.rst`。

<a id="section-6-3"></a>

## 6.3 围绕目标增加源码和使用要求

前一个程序把全部逻辑放进 `main.c`。现在把计算函数移进库：应用需要函数声明，库需要自己的源文件，两者在链接时汇合。这正对应 Zephyr 应用调用独立组件的关系。先预测头文件路径应提供给谁，再看 `target_*` 如何表达，而不是把所有目录都加进全局 include 列表。

### 6.3.1 目标是一组属性的归属点

下面是对象组成图，不表示执行顺序。它解释为什么现代 CMake 倾向于对指定目标调用 `target_*`，而不是把所有编译选项都写成全局变量。

![库目标的源码和公开使用要求分别归谁](assets/p007-diagram-02.svg)

沿 `PUBLIC` 这一支可以解释为什么 `main.c` 也能包含 `add.h`。编译宏、选项和链接选项同样可以挂在目标上，具体属性取决于调用的 `target_*` 命令。

`target_sources` 添加源码，`target_include_directories` 添加头文件搜索目录，`target_compile_definitions` 添加宏定义，`target_compile_options` 添加编译选项，`target_link_libraries` 描述目标之间的链接和使用关系。文件出现在磁盘上，不会自动改变这些属性；例如新增一个 `foo.c`，还要通过适当接口把它加进目标。

`add_executable(my_app main.c)` 也可以写成以下**等价入口替换**，不是把新内容追加到旧 `add_executable` 后再创建一次同名目标：

```cmake
# 文件内容：替换练习 source/CMakeLists.txt，保留同一目标 my_app。
cmake_minimum_required(VERSION 3.28)
project(native_demo LANGUAGES C)
add_executable(my_app)
target_sources(my_app PRIVATE main.c)
```

**对应 `source/CMakeLists.txt` 第 4—5 行：** `add_executable(my_app)` 先创建目标，`target_sources(my_app PRIVATE main.c)` 再为它添加输入。此处 `PRIVATE` 表示 `main.c` 属于 `my_app` 自己的构建输入，不作为接口源码传播给使用者。它不是 C 语言访问权限，也不是目录的操作系统权限。

### 6.3.2 加入一个库，观察关系如何传播

现在让程序调用 `add(2, 3)`。这次由读者在练习 `source/` 下新建 `include/add.h` 和 `src/add.c`，并用下面的内容替换当前练习入口与 `main.c`。这是同一个练习的第二阶段，不修改 Zephyr 官方应用。先保存需要保留的个人练习改动；可直接打开[目标定义](labs/cmake_native/02_targets/CMakeLists.txt)、[调用端](labs/cmake_native/02_targets/main.c)、[声明](labs/cmake_native/02_targets/include/add.h)和[实现](labs/cmake_native/02_targets/src/add.c)，对照下面的编译与链接结果。

```text
source/                    本章自行维护
├── CMakeLists.txt          本阶段替换
├── main.c                  本阶段替换
├── include/add.h           本阶段新建
└── src/add.c               本阶段新建
```

`include/add.h` 的完整内容：

```c
/* 本教程自行创建的公开头文件。 */
#ifndef DEMO_ADD_H
#define DEMO_ADD_H
int add(int a, int b);
#endif
```

`src/add.c` 的完整内容：

```c
/* 本教程自行创建的库实现。 */
#include "add.h"
int add(int a, int b)
{
    return a + b;
}
```

`main.c` 的完整替换内容：

```c
#include <stdio.h>
#include "add.h"
int main(void)
{
    printf("2 + 3 = %d\n", add(2, 3));
    return 0;
}
```

`CMakeLists.txt` 的完整替换内容：

```cmake
# 文件内容：本章练习 source/CMakeLists.txt，不是终端命令。
cmake_minimum_required(VERSION 3.28)
project(native_demo LANGUAGES C)

add_library(arithmetic STATIC)
target_sources(arithmetic PRIVATE src/add.c)
target_include_directories(arithmetic PUBLIC
  "${CMAKE_CURRENT_SOURCE_DIR}/include")

add_executable(my_app)
target_sources(my_app PRIVATE main.c)
target_link_libraries(my_app PRIVATE arithmetic)
```

**对应 `source/CMakeLists.txt` 的 `target_include_directories(arithmetic PUBLIC …)`：** 库实现 `src/add.c` 和使用它的 `main.c` 都包含 `add.h`，因此这条头文件搜索规则使用 `PUBLIC`，供库本身与调用方共同使用。`my_app` 通过 `target_link_libraries` 关联 `arithmetic`，同时消费该库声明的使用要求；无需再手写一遍同一个 `-I` 路径。这里传播的是头文件搜索规则，不是把头文件复制到其他目录。

![静态库的公开使用要求怎样传递给应用目标](assets/p007-diagram-03.svg)

**读图**　沿公开 include/ 可以走到两条编译命令，沿 src/add.c 则走到库的目标文件和归档器。最终链接时，库才为 main 的调用提供 add 的定义。

先跟踪 arithmetic 的 PUBLIC 头文件要求怎样交给使用它的 my_app，再看静态库产物怎样参加最终链接。PRIVATE 源文件不会因此复制进调用方的源文件列表。

完成文件编辑后，重跑 6.2.3 的配置块，再构建、运行同一目录，预期变成 `2 + 3 = 5`。若链接报 `add` 未定义，先看是否建立了目标链接关系；若预处理报 `add.h` 缺失，先看 include 目录及使用要求。不要用复制 `.a` 或把头文件到处拷贝来掩盖目标关系缺失。

### 6.3.3 PRIVATE、PUBLIC、INTERFACE 的边界

下表解释的是支持这些关键字的目标接口中，本目标构建要求与传递给使用者的要求；具体命令仍有自己的限制。

| 关键字 | 用于构建当前目标 | 作为使用要求提供给消费者 |
| --- | --- | --- |
| PRIVATE | 是 | 否 |
| PUBLIC | 是 | 是 |
| INTERFACE | 否 | 是 |

对本例 `target_include_directories(arithmetic PUBLIC ...)`，库和程序都收到搜索目录。如果改成 `PRIVATE`，库自己仍可能成功，但 `my_app` 找不到 `add.h`；如果改成 `INTERFACE`，消费者可能成功，而库自己的 `add.c` 找不到头文件。这是从“谁需要该要求”选择关键字，不是“PUBLIC 更高级”。

宏定义和编译选项也按真实使用者归属。例如内部调试宏可以用 `target_compile_definitions(arithmetic PRIVATE ARITHMETIC_TRACE=1)`；若一个宏影响公开头文件的布局，消费者也需要一致值，此时必须设计相应公开要求。不要把所有实现 `.c` 都标成 PUBLIC：`INTERFACE_SOURCES` 可成为消费者的源码，可能造成意外重复编译。

静态库的最终链接依赖还有额外规则：`PRIVATE` 不等于最终可执行文件绝对不会链接它的依赖。区分“编译使用要求传播”和“完成最终链接需要的库”，不能把三列表格当作所有接口的全部语义。依据：[目标构建与传递使用要求](https://cmake.org/cmake/help/latest/manual/cmake-buildsystem.7.html#target-build-specification)，对应 CMake 安装帮助目录的 `Help/manual/cmake-buildsystem.7.rst`；具体接口见 [target_include_directories](https://cmake.org/cmake/help/latest/command/target_include_directories.html)、[target_link_libraries](https://cmake.org/cmake/help/latest/command/target_link_libraries.html)。

<a id="section-6-4"></a>

## 6.4 子目录与包分别从哪里引入规则

前面的目标都在同一个入口里定义。工程变大后，可以继续读取自己的子目录，也可以加载另一个项目提供的包；两种方式解决不同的组织问题。

### 6.4.1 add_subdirectory 继续处理工程内的目录

工程变大时，可以把 `arithmetic` 的 CMake 描述搬到子目录。以下是**布局变体，只读对照**，不是要求在上一阶段继续追加同名库。`add_subdirectory(lib)` 在配置阶段处理 `lib/CMakeLists.txt`，<span style="color:var(--typora-code-color-175cd3, #175cd3)">子目录创建的目标随后供根目录使用</span>。

```text
source/
├── CMakeLists.txt          创建程序，调用 add_subdirectory(lib)
├── main.c
└── lib/
    ├── CMakeLists.txt      创建 arithmetic
    ├── add.c
    └── include/add.h
```

```cmake
# 只读：上述布局的根 source/CMakeLists.txt 主体。
cmake_minimum_required(VERSION 3.28)
project(native_demo LANGUAGES C)
add_subdirectory(lib)
add_executable(my_app main.c)
target_link_libraries(my_app PRIVATE arithmetic)
```

```cmake
# 只读：对应 lib/CMakeLists.txt 主体。
add_library(arithmetic STATIC add.c)
target_include_directories(arithmetic PUBLIC
  "${CMAKE_CURRENT_SOURCE_DIR}/include")
```

**把两个文件对起来读：** 根 `source/CMakeLists.txt` 第 4 行 `add_subdirectory(lib)` 进入子目录；随后 `lib/CMakeLists.txt` 第 4 行的 `CMAKE_CURRENT_SOURCE_DIR` 指向 `lib`，所以 `/include` 解析为 `lib/include`，不再是顶层 `source/include`。这类 CMake 原生目录变量帮助文件在移动位置后仍以所属目录解析路径。普通变量通常有目录作用域；目标是否可见则由目标类型等规则决定，不应简单当作同一套变量作用域。依据：[add_subdirectory](https://cmake.org/cmake/help/latest/command/add_subdirectory.html)。

### 6.4.2 find_package 查找并执行包提供的入口

`find_package` 用来查找包并加载相应规则，它自己不等于下载器。Config 模式查找 `NameConfig.cmake` 或 `name-config.cmake` 一类包入口；Module 模式寻找 `FindName.cmake`。基本调用还可能受模式优先级和配置影响，本文先认识两种入口，不假设每一个包都用相同方法。

下面以 Config 模式找到包的成功路径为例，沿着一次 CMake 配置看它怎样读取并执行包入口：

```mermaid
sequenceDiagram
    autonumber
    actor User as 用户
    participant CMake as CMake 进程
    participant FS as 文件系统
    User->>CMake: cmake -S source<br/>-B out
    CMake->>FS: 读取应用的<br/>CMakeLists.txt
    Note right of CMake: 执行到<br/>find_package(Name CONFIG)
    CMake->>FS: 按候选路径查找<br/>NameConfig.cmake<br/>或 name-config.cmake
    FS-->>CMake: 读取找到的包入口文件
    Note right of CMake: 在当前进程中<br/>执行包脚本<br/>包可定义变量、函数<br/>和导入目标等规则
    Note right of CMake: 返回应用入口<br/>继续执行后续命令
```

**实线箭头表示发起操作，虚线箭头表示读取返回，注释框表示 CMake 内部执行。** 文件系统这一列表示文件访问，不是另一个构建服务；找到的包脚本仍由同一个 CMake 进程解释执行，不会因为 `find_package` 就另开一个包进程。图中省略文件不存在、版本不兼容等失败分支。

例如本系列的 `find_package(Zephyr)` 会进入源码包的 `ZephyrConfig.cmake`。`Zephyr_DIR` 是 CMake 的 `<PackageName>_DIR` 定位约定；Zephyr SDK 的包名为 `Zephyr-sdk`，其入口和路径是另一组对象。找到 Zephyr 源码包，不能推出 SDK 包也已找到。

一般包常提供可供链接的导入目标，但不能把“所有 find_package 都创建一个 app”当成 CMake 的规则。Zephyr 提供的配置脚本执行了自己的初始化，才会创建它的目标。具体调用与 `app` 的来源放在下一章解释。依据：[find_package](https://cmake.org/cmake/help/latest/command/find_package.html)、[Config 模式搜索过程](https://cmake.org/cmake/help/latest/command/find_package.html#config-mode-search-procedure)；本机原件 `Help/command/find_package.rst`。

<a id="section-6-5"></a>

## 6.5 变量、缓存与目标属性各管什么

<a id="trace-scope"></a>

### 同一个程序，怎样只给调试版打开跟踪

假设 `my_app` 和它链接的库都读 `#if DEMO_TRACE`。想用同一份源码保留两个版本，还要让库维持原样。先把问题分开。哪个构建目录要打开跟踪？配置时由 CMake 记住选择。哪些源文件应当收到宏？生成编译命令时由目标决定。这里有两次传值，分别发生在配置阶段和编译阶段。

| 要把选择留在哪里 | 写法 | 谁读取，能保持多久 |
| --- | --- | --- |
| 当前脚本计算中 | `set(trace_default OFF)` | `${trace_default}` 读普通变量。当前目录后续代码和之后进入的子目录可见，重新配置时重新执行 |
| 用户选择的构建目录 | 脚本用 `option(DEMO_TRACE "Trace" OFF)` 给布尔默认值，配置命令用 `-DDEMO_TRACE:BOOL=ON` | `if(DEMO_TRACE)` 读取选择。已有缓存通常沿用，传 `OFF` 可关闭，传 `-UDEMO_TRACE` 后重新按默认值配置 |
| 只给应用的编译命令 | `target_compile_definitions(my_app PRIVATE DEMO_TRACE=1)` | 编译应用各源文件时预处理器看到 `1`。已链接的库有自己的编译命令 |

若在 `option` 后又写 `set(DEMO_TRACE OFF)`，普通变量会遮住同名缓存值。排查时分别打印 `${DEMO_TRACE}` 和 `$CACHE{DEMO_TRACE}`，就能解释为什么缓存显示 ON，脚本却没走进 `if`。函数里的普通赋值留在函数作用域，`set(... PARENT_SCOPE)` 向上一层传值。`macro()` 不建立这样的变量作用域。

以下是可以加到第二阶段练习 CMakeLists.txt **创建 my_app 之后**的内容；`DEMO_TRACE` 是本练习定义的缓存选项，不是 CMake 或 Zephyr 内建功能：

```cmake
# 练习自定义输入；option 写缓存，if 读取，target 接口才影响编译器。
option(DEMO_TRACE "Enable the tutorial trace macro" OFF)
if(DEMO_TRACE)
  target_compile_definitions(my_app PRIVATE DEMO_TRACE=1)
endif()
```

```bash
# Windows UCRT64；源码根；仅已手动加入上一段 option/if 后执行。
# UCRT64，从含 VERSION 和 samples 的 Zephyr 源码根执行。
cmake -S build/learning-tools/cmake-native/source \
  -B build/learning-tools/cmake-native/out -DDEMO_TRACE:BOOL=ON
cmake -N -LAH build/learning-tools/cmake-native/out
```

`-N` 只读取现有缓存，不重新配置；列表中应看到 `DEMO_TRACE:BOOL=ON`。这里没有修改 `main.c`，因此程序输出仍相同；要核对宏是否交给编译器，可在需要重编译时用 `cmake --build ... --verbose` 观察实际命令。`-DDEMO_TRACE` 由 CMake 读取，编译命令里的 `-DDEMO_TRACE=1` 则由 C 编译器读取，中间的 `if` 和目标接口把二者连接起来。

### 加第二个源文件时，为什么不能像开关一样重新赋值

布尔开关一次取一个值，源文件则可以有多个。假设准备把 `main.c` 和新建的 `trace.c` 一起交给已有目标，先看下面这段可在目标创建前执行的列表实验。它只打印文件名，不要求创建文件。

```cmake
# 在练习应用的 CMakeLists.txt 中，放在 project() 后。
set(sources main.c)
list(APPEND sources trace.c)
message(STATUS "sources=${sources}")
```

输出是 `sources=main.c;trace.c`。换成 `set(sources trace.c)` 就只剩后者。要一次写全可以用 `set(sources main.c trace.c)`。等两个文件都存在后，`target_sources(my_app PRIVATE ${sources})` 才把列表交给目标。单独改变量不会回头修改之前已经执行过的命令。

命令行若由脚本读取自定义列表 `DEMO_SOURCES`，Bash 和 PowerShell 都可把 `"-DDEMO_SOURCES:STRING=main.c;trace.c"` 作为一个参数交给配置命令。同名 `-D` 重复赋值后一次生效，CMake 命令行没有通用的 `-D变量+=值` 追加语法。`list(APPEND …)` 修改当前作用域的普通变量，即使起始值来自缓存，也不会自动写回缓存。[列表操作](https://cmake.org/cmake/help/latest/command/list.html) · [命令行缓存参数](https://cmake.org/cmake/help/latest/manual/cmake.1.html)

取消本练习选项时，重新配置同一目录并传 `-DDEMO_TRACE:BOOL=OFF`。本节只建立保存范围概念；缓存优先级、`-U`、clean、fresh、pristine 和预设组合统一在 [P010](P010_CMake缓存与构建排错.md)展开。依据：[option](https://cmake.org/cmake/help/latest/command/option.html)、[set CACHE](https://cmake.org/cmake/help/latest/command/set.html#set-cache-entry)、[目标宏定义](https://cmake.org/cmake/help/latest/command/target_compile_definitions.html)。

## 6.6 把模型带入 Zephyr

同样的区别也适用于 Zephyr。`cmake -DBOARD=mps2/an386` 中的 `-D` 给 CMake 设置名为 `BOARD` 的缓存项。这个名字的含义来自 Zephyr 的选板规则，编译器能使用的板配置宏则由 Zephyr 在配置阶段生成。

以问候组件 `app_greeting` 为例，Kconfig 算出 `CONFIG_APP_GREETING` 的有效值。组件的 `CMakeLists.txt` 读取这个值，决定是否把 `src/greeting.c` 加入库。应用自己的 `main.c` 仍由应用的构建规则加入 `app`。查看一个配置开关的作用，可以先找到它在哪里求值，再找到哪个构建目标使用了它。[问候组件的 CMake 规则](../P03_zephyr_project_architecture/labs/p006/components/app_greeting/CMakeLists.txt)

到这里，读者应能分别指出项目入口、源码目录、构建目录、目标、目标属性、生成器、后端和编译器。下一章只新增一个问题：**Zephyr 的配置包替应用建立了哪些规则和目标？**

| 普通工程的对象 | 下一章的对应关系 |
| --- | --- |
| 自己 add_executable(my_app) | Zephyr 初始化先创建 app 库及其他目标 |
| target_sources(my_app PRIVATE main.c) | 应用向既有 app 添加 src/main.c |
| 主机 GCC 生成 my_app.exe | 按板和架构选择交叉编译器，链接固件 |
| CMake 配置和生成，Ninja 构建 | 同样的阶段，加入 Zephyr 的硬件、功能和依赖规则 |
| 直接 cmake 与 cmake --build | west build 可以组织这些调用，仍使用同一构建模型 |

先能解释本章两目标示例，再读 [P007 Zephyr 应用构建](P007_选择应用与硬件目标并构建.md)。本章没有下载、烧录 HC32，也不能用 Windows 主机程序运行成功证明芯片移植成功。

自查时可以尝试回答：新增一个 `.c` 为什么不一定参与编译；`-G Ninja` 为什么不是选编译器；库的 PUBLIC 头文件目录如何抵达程序；为什么 `cmake --build` 与 Ninja 可以操作同一目录；一个只有源码 ZIP 的 Zephyr 目录还缺哪些外部输入。回答所需的关系应当能从前面的文件和图中逐步指出，不靠记住一串命令。


---

上一章　[第 5 章 · 按清单准备源码依赖](P005_源码依赖与离线准备.md)　·　下一章　[第 7 章 · 选择应用与硬件目标并构建](P007_选择应用与硬件目标并构建.md)
