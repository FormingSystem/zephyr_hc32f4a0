---
id: zephyr-project-architecture-lab-offline-cmake
title: 用离线 Zephyr 与 CMSIS 源码包构建同一应用
kind: lab
status: maintained
domains: [zephyr, build]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 用离线 Zephyr 与 CMSIS 源码包构建同一应用

沿用[下游练习中的 product 目录](downstream-workspace.md)。如果直接从本页开始，先建立三个应用文件和 [product/zephyr/module.yml](downstream-workspace.md#product-files)。联网路线用 `west.yml` 下载依赖；本实验直接把已有的依赖目录交给 CMake。

## 放置源码包并选择 CMake 包目录

假设你已有 Zephyr 修订 `f19d03c7…` 和匹配的 CMSIS_6 源码包，也已装好 P02 的 Python 依赖、CMake、Ninja、设备树编译器和 SDK。把 Zephyr 解压到 `workspace/zephyr/`，使 `zephyr/VERSION` 和 `zephyr/share/zephyr-package/cmake/ZephyrConfig.cmake` 都能直接打开。把 **CMSIS_6 修订 `b2dfbe1a…`** 解压到 `workspace/modules/hal/cmsis_6/`。留意 GitHub 归档最外层带提交名的目录，应以实际含入口文件的目录为准。保留 `product/` 和 SDK 的独立位置。[Zephyr 固定修订源码](https://github.com/zephyrproject-rtos/zephyr/tree/f19d03c78ba70a670e3dadc2121523d33984a5c7) · [CMSIS_6 固定修订源码](https://github.com/zephyrproject-rtos/CMSIS_6/tree/b2dfbe1a20bbd49c2d2c605073799671074bbb30)

`Zephyr_DIR` 是给 **CMake 包查找器**的目录，里面有 `ZephyrConfig.cmake`。`ZEPHYR_BASE` 指向这份 **Zephyr 源码根**；`ZEPHYR_MODULES` 给 Zephyr 提供本次构建的**完整模块列表**，各项指向模块根。在可见的 west 工作区中，只补充额外模块时才用 `EXTRA_ZEPHYR_MODULES`。SDK 的位置用于查找交叉工具链，不能替代这三个源码位置。[Zephyr CMake package](https://docs.zephyrproject.org/latest/build/zephyr_cmake_package.html) · [固定修订的模块发现入口](https://github.com/zephyrproject-rtos/zephyr/blob/f19d03c78ba70a670e3dadc2121523d33984a5c7/cmake/modules/zephyr_module.cmake)

在 `workspace/` 执行下列命令。它们直接使用现成的两份依赖和自己的 `product/`。每次换源码或模块根都使用新的构建目录，以便从缓存核对这次选中的实际路径。

## PowerShell 构建与核对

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

## UCRT64 Bash 构建与核对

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

## 从缓存回到配置输入

这次启动的是 `cmake`。板枚举脚本仍会读取 `board.yml`，模块发现脚本仍会读取 `module.yml`，应用仍能取得 `CONFIG_BOARD_TARGET`。**YAML 是文件格式，每种文件的含义由读取它的程序规定。** `west.yml` 服务于工作区与依赖管理；`board.yml` 和 `soc.yml` 服务于 Zephyr 的硬件发现；`tests.yaml` 服务于 Twister。CMake 的 `find_package` 本身只负责加载被找到的包。硬件发现、Kconfig 和设备树的后续调用见 [P001 的文件分工](../P001_从应用到固件的工程分工.md#project-files)。

[返回源码包和搜索路径的分工](../P005_树外下游与树内贡献工程.md#offline-zephyr) · [返回专题大纲](../大纲.md)
