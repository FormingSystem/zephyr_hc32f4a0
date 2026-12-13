---
id: zephyr-project-architecture-lab-offline-cmake
title: 用离线 Zephyr 与 CMSIS 源码包构建同一应用
kind: lab
status: maintained
domains: [zephyr, build]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 用离线 Zephyr 与 CMSIS 源码包构建同一应用

你拿到一份 `product/app`，现场还有两份按清单修订准备的源码归档。要复现同一个问候程序，首先得确定本次 CMake 会打开磁盘上的哪一份 Zephyr，以及编译时 Cortex-M 的头文件来自哪里。这个实验沿用 `p03_hello` 的三个应用文件和 [product/zephyr/module.yml](downstream-workspace.md#product-files)。如果从本页开始，可以先按[产品仓库实验](downstream-workspace.md)摆好这些文件；下载依赖的步骤由手中的归档代替。开始前准备好匹配的 Python 依赖、CMake、Ninja、设备树编译器和 SDK。

```mermaid
%%{init: {"markdownAutoWrap": false, "flowchart": {"wrappingWidth": 240}}}%%
flowchart LR
    A["product/app/<br/>CMakeLists.txt"] --> F["find_package<br/>载入 Zephyr"]
    Z["Zephyr 归档内的<br/>ZephyrConfig.cmake"] -->|Zephyr_DIR| F
    M["模块根<br/>product/ 和 cmsis_6/"] -->|ZEPHYR_MODULES| C["配置 mps2/an386"]
    F --> C
    C --> E["检查 CMakeCache.txt<br/>和 reader.elf"]
```

归档名可以随下载方式改变。真正需要对齐的是解包后 `ZephyrConfig.cmake` 与 `zephyr/module.yml` 所在的位置。

## 把归档解到能直接找到入口的目录

| 现有材料 | 放在 `workspace/` 下的位置 | 解包后直接检查 |
| --- | --- | --- |
| Zephyr 源码，修订 `f19d03c7…` | `zephyr/` | `zephyr/VERSION` 与 `zephyr/share/zephyr-package/cmake/ZephyrConfig.cmake` |
| CMSIS_6 源码，修订 `b2dfbe1a…` | `modules/hal/cmsis_6/` | `modules/hal/cmsis_6/zephyr/module.yml` |
| 自己的清单仓库和应用 | `product/` | `product/zephyr/module.yml` 与 `product/app/CMakeLists.txt` |

GitHub 归档通常自带一层含提交名的目录。按表中实际入口放置两份源码，保留 SDK 的独立位置。[Zephyr 固定修订源码](https://github.com/zephyrproject-rtos/zephyr/tree/f19d03c78ba70a670e3dadc2121523d33984a5c7) · [CMSIS_6 固定修订源码](https://github.com/zephyrproject-rtos/CMSIS_6/tree/b2dfbe1a20bbd49c2d2c605073799671074bbb30)

`Zephyr_DIR` 是给 **CMake 包查找器**的目录，里面有 `ZephyrConfig.cmake`。`ZEPHYR_BASE` 指向这份 **Zephyr 源码根**；`ZEPHYR_MODULES` 给 Zephyr 提供本次构建的**完整模块列表**，各项指向模块根。在可见的 west 工作区中，只补充额外模块时才用 `EXTRA_ZEPHYR_MODULES`。SDK 的位置用于查找交叉工具链，不能替代这三个源码位置。[Zephyr CMake package](https://docs.zephyrproject.org/latest/build/zephyr_cmake_package.html) · [模块发现入口 zephyr_module.cmake](../../../zephyr/cmake/modules/zephyr_module.cmake)

进入本页的 `workspace/`，也就是能够并排看见 `product/`、`zephyr/` 和 `modules/` 的目录。沿用 P02 已启用的项目 Python 环境。若环境变量 `ZEPHYR_BASE` 仍指向别的源码根，按下游实验清除此会话变量，再把刚才实际找到的目录作为参数传入。下面的 [PowerShell](#offline-powershell) 和 [UCRT64 Bash](#offline-ucrt64) 是同一项实验的两种写法，选当前使用的一种。新建 `build/offline` 可让本次缓存与其他上游的缓存分开。

<a id="offline-powershell"></a>

## 在 PowerShell 下指定本地路径

前三行先让 PowerShell 确认三个目录都在，再把绝对路径整理成原生 CMake 可读取的正斜杠形式。`-S product/app` 选择应用，`-B build/offline` 接收生成物。

```powershell
$z = (Resolve-Path zephyr).Path.Replace('\', '/')
$cmsis = (Resolve-Path modules/hal/cmsis_6).Path.Replace('\', '/')
$product = (Resolve-Path product).Path.Replace('\', '/')
cmake -S product/app -B build/offline -G Ninja "-DBOARD=mps2/an386" `
  "-DZephyr_DIR=$z/share/zephyr-package/cmake" "-DZEPHYR_BASE=$z" `
  "-DZEPHYR_MODULES=$product;$cmsis" -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
cmake --build build/offline
Select-String 'Zephyr_DIR|ZEPHYR_BASE|ZEPHYR_MODULES' build/offline/CMakeCache.txt
Get-Item build/offline/zephyr/reader.elf
```

<a id="offline-ucrt64"></a>

## 在 UCRT64 Bash 下指定本地路径

`cygpath -am` 从当前工作目录生成带盘符的绝对路径。`-DZEPHYR_MODULES=…` 要整体加引号，里面的分号交给 CMake 用来分隔两个模块根。配置成功后才运行 `cmake --build`，后面的检查都读同一个 `build/offline/`。

```bash
z=$(cygpath -am zephyr)
cmsis=$(cygpath -am modules/hal/cmsis_6)
product=$(cygpath -am product)
cmake -S product/app -B build/offline -G Ninja -DBOARD=mps2/an386 \
  "-DZephyr_DIR=$z/share/zephyr-package/cmake" "-DZEPHYR_BASE=$z" \
  "-DZEPHYR_MODULES=$product;$cmsis" -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
cmake --build build/offline
grep -E '^(Zephyr_DIR|ZEPHYR_BASE|ZEPHYR_MODULES):' build/offline/CMakeCache.txt
ls build/offline/zephyr/reader.elf
```

## 读缓存，确认 CMake 选中这两份源码

先在 `build/offline/CMakeCache.txt` 找到三个输入。`Zephyr_DIR` 和 `ZEPHYR_BASE` 应属于同一个解开的 Zephyr 目录，`ZEPHYR_MODULES` 应同时含有 `product` 和 `cmsis_6` 的绝对路径。这里保存的是配置用过的参数。再打开 `build/offline/zephyr_modules.txt`，核对模块脚本实际识别出的 `p03_product` 和 `cmsis_6`。如果停止在 `find_package(Zephyr)`，首先回查 `ZephyrConfig.cmake` 是否在传入的位置；如果已选中 AN386 却找不到 `core_cm4.h`，则沿 CMSIS 的模块目录和头文件继续查。

最后在 `build/offline/compile_commands.json` 的 `file` 字段中找到 `product/app/src/main.c`，并在 `build/offline/zephyr/` 中找到 `reader.elf`。同事手上即使没有你的旧构建目录，也能据此说明这份镜像来自哪一套应用与依赖。

这次直接启动了 CMake。应用的 `find_package` 加载 Zephyr 包之后，板枚举和模块发现脚本仍分别读取 `board.yml` 与 `module.yml`；应用照常取得 `CONFIG_BOARD_TARGET`。日后运行 Twister，它才会解释 `tests.yaml`。要辨认一份 YAML 的用途，先查哪个程序打开它。[P002 的文件分工](../P002_从应用到固件的工程分工.md#project-files)

[返回源码包和搜索路径的分工](../P010_树外下游与树内贡献工程.md#offline-zephyr) · [返回专题大纲](../大纲.md)
