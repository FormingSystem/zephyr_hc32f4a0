---
id: zephyr-project-architecture-lab-offline-cmake
title: 用离线 Zephyr 与 CMSIS 源码包构建同一应用
kind: lab
status: maintained
domains: [zephyr, build]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 用离线 Zephyr 与 CMSIS 源码包构建同一应用

从源码包复现 `mps2/an386` 的树外构建，最后应能在缓存中读出选中的上游路径，并找到 `reader.elf`。沿用[下游练习中的 product 目录](downstream-workspace.md)。从本页单独开始时，先准备三个应用文件和 [product/zephyr/module.yml](downstream-workspace.md#product-files)，并装好 P02 使用的 Python 依赖、CMake、Ninja、设备树编译器和 SDK。

```mermaid
flowchart TD
    A["product/app/CMakeLists.txt"] --> F["find_package 载入 Zephyr"]
    Z["Zephyr 归档内的 ZephyrConfig.cmake"] -->|Zephyr_DIR| F
    M["product/ 和 cmsis_6/ 模块根"] -->|ZEPHYR_MODULES| C["配置 mps2/an386"]
    F --> C
    C --> E["检查 CMakeCache.txt 和 reader.elf"]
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

进入 `workspace/`，按终端选择 [PowerShell](#offline-powershell) 或 [UCRT64 Bash](#offline-ucrt64)。更换源码或模块根时使用新的构建目录，这样缓存就能对应本次选择。

<a id="offline-powershell"></a>

## 在 PowerShell 下指定本地路径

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

上面两组命令的最后两行用于核对结果。在 `build/offline/CMakeCache.txt` 中，`Zephyr_DIR` 应指向刚解出的包目录，`ZEPHYR_BASE` 应落在对应源码根；`ZEPHYR_MODULES` 应同时包含 `product` 和 `cmsis_6` 的绝对路径。随后应能找到 `build/offline/zephyr/reader.elf`。

这次直接启动了 CMake。应用的 `find_package` 加载 Zephyr 包之后，板枚举和模块发现脚本仍分别读取 `board.yml` 与 `module.yml`；应用照常取得 `CONFIG_BOARD_TARGET`。日后运行 Twister，它才会解释 `tests.yaml`。要辨认一份 YAML 的用途，先查哪个程序打开它。[P001 的文件分工](../P001_从应用到固件的工程分工.md#project-files)

[返回源码包和搜索路径的分工](../P005_树外下游与树内贡献工程.md#offline-zephyr) · [返回专题大纲](../大纲.md)
