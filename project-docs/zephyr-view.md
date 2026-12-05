---
id: project.zephyr-view
title: 用 Zephyr View 识别下游应用与上游板卡
kind: project
status: maintained
domains: [zephyr, workspace, vscode]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 第1章\_用 Zephyr View 识别下游应用与上游板卡

本项目有三个可分别构建的应用。**在已初始化的 west 工作区中，用 VS Code 打开 `hc32-downstream/` 可以看到三个候选；只打开 `hc32-downstream/apps/bringup/` 会直接选中 bringup。** 以下假设工作区里的 `zephyr/`、`hc32-downstream/` 和 `modules/` 是同级目录，依赖已就位。

## 1.1\_选对打开目录

1. 用 VS Code 的“打开文件夹”打开下游仓库 `hc32-downstream/`，并在信任该项目的窗口中运行 Zephyr View。命令面板入口为“打开 Zephyr 调试目标”（`zephyrWorkbench.open`）。
2. 在应用候选中选择 `apps/bringup`、`apps/usb_console` 或 `apps/usb_stdio`。三者都是独立应用。若从第一步就打开其中一个应用目录，插件会把当前目录作为应用。
3. 在构建目标里选择 `uyup_rpi_a/hc32f4a0pitb`。检查板级设备树预览，源文件应当是 `hc32/boards/uyup/uyup_rpi_a/uyup_rpi_a_hc32f4a0pitb.dts`。这是源码中的板级输入，应用 overlay 合并后的设备树要到构建目录里看 `zephyr/zephyr.dts`。

| 打开的目录 | Zephyr View 能从哪里找到源码 | 应用的预期结果 |
| --- | --- | --- |
| 已初始化工作区里的 `hc32-downstream/` | 向上找到 `.west/config`，使用 west 解析导入后的 manifest，定位 `zephyr` 项目 | 自动列出三个应用，读者选定本次构建一个 |
| 同一工作区的 `hc32-downstream/apps/bringup/` | 同一份工作区清单 | 自动选中当前应用 |
| 上游的 `zephyr/samples/hello_world/` | 向上找到包含自己的 Zephyr 源码根 | 自动选中当前样例；选择 `mps2/an386` 能定位 `boards/arm/mps2/mps2_an386.dts` |
| 同时包含 `hc32-downstream/` 和 `zephyr/` 的工作区最外层 | 工作区清单能定位源码 | 此版本默认扫描深度没有覆盖 `hc32-downstream/apps/*`；改为打开第一行的目录 |

## 1.2\_插件凭什么找到这些文件

| 问题 | 本项目提供的输入 | 谁读它，结果是什么 |
| --- | --- | --- |
| 哪个源码版本属于此项目？ | 下游根 `west.yml` 的 `self.import`、`hc32/west.yml` 的 `projects` | west 合并清单并给出各项目的路径与修订。插件借助 west 解析导入，再通过源码根内的 `VERSION` 与 `share/zephyr-package/cmake/ZephyrConfig.cmake` 核实位置 |
| 目录是不是可构建的应用？ | `apps/<应用>/CMakeLists.txt` 中的 `find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})` | 插件在当前目录及其认识的 `apps/` 等容器中找应用入口。构建时由 CMake 实际执行该语句并加载 Zephyr 构建系统 |
| HC32 的板和 SoC 在哪？ | 三个应用在 `find_package` 前声明 `BOARD_ROOT`、`SOC_ROOT`，均指向 `hc32` | 插件可以在首次构建前解析这些简单路径。板目录使用所选 Zephyr 源码里的 `scripts/list_boards.py`，读取板与 SoC 描述，列出完整目标。真正配置时 Zephyr CMake 使用相同的硬件根 |
| 驱动、Kconfig、设备树绑定怎样进入构建？ | 应用的 `EXTRA_ZEPHYR_MODULES` 指向 `hc32/`，其中的 `zephyr/module.yml` 声明构建入口与硬件根 | Zephyr 的模块处理脚本解析元数据，CMake、Kconfig 与设备树工具分别读取本层输入。板级预览只涉及其中一部分 |

例如，`uyup_rpi_a` 是板名，`hc32f4a0pitb` 是 [board.yml](../hc32/boards/uyup/uyup_rpi_a/board.yml) 的 `socs[].name`。读者可以先查看板描述，再打开预览指向的 DTS，与完整目标逐项对照。Zephyr 对应用位置、CMake 包发现和硬件模型的定义分别见官方说明。[应用类型](https://docs.zephyrproject.org/latest/develop/application/index.html#application-types) · [Zephyr CMake 包](https://docs.zephyrproject.org/latest/build/zephyr_cmake_package.html) · [板卡移植指南](https://docs.zephyrproject.org/latest/hardware/porting/board_porting.html)

## 1.3\_只拿到源码压缩包时

打开压缩包展开后的 `zephyr/samples/hello_world/`，插件沿父目录就能找到源码根，目录名可以不同。对于分别解压到同一个父目录的 `hc32-downstream/` 和 `zephyr/`，单独打开下游时仍然能发现应用；缺少 `.west/config` 时，单凭一个下游清单不能推断出磁盘上兄弟目录就是那份上游。

如果依赖已按清单中的路径放好，可以在**两者的共同父目录**执行以下命令。前一条从本地下游建立工作区，后一条显示解析到的模块及路径。两条命令都可在 PowerShell 和 UCRT64 Bash 使用。

```text
west init -l hc32-downstream
west list -f "{name} {path}"
```

输出应包含 `manifest hc32-downstream`、`zephyr zephyr`、`cmsis_6 modules/hal/cmsis_6` 和 `hal_xhsc modules/hal/xhsc`。确认每个已下载目录确实对应清单修订，然后打开 `hc32-downstream/`。已有工作区直接用 `west topdir` 与 `west list` 核对。若旧配置仍指向其他源码，检查当前工作区的 `zephyrWorkbench.locations`、`ZEPHYR_BASE` 和已选构建目录；旧缓存与手工指定的位置都会影响显示。

## 1.4\_实测范围

使用 VS Code 1.149.0 的隔离扩展宿主和已安装的 Zephyr View 0.5.72 运行了工作台实际调用的 manifest、应用、板目录与 DTS 预览逻辑。每个用例从空构建目录开始，没有预填插件路径。标准工作区的三个应用均找到了 HC32 完整目标和板级 DTS，树内 `hello_world` 找到了 `mps2/an386` 的 DTS。另外核对了无 west 的源码目录、临时新增的树内样例和缺少上游的独立下游。上述结果覆盖发现与配置前预览；编译、烧录和实板运行是独立的验收步骤。

模块采用 `hc32/boards/`、`hc32/soc/`、`hc32/dts/` 后，在 VS Code 1.149.0 和 Zephyr View 0.5.73 中重新核对了三个下游应用。分别从下游根选择和直接打开应用，两种入口均能定位 `uyup_rpi_a/hc32f4a0pitb` 及其在 `hc32/boards/` 下的 DTS。
