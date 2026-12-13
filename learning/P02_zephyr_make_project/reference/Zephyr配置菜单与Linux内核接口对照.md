<!-- SPDX-License-Identifier: Apache-2.0 -->

# 为什么同样叫 menuconfig，启动命令却不同

**衔接 Linux 内核时，迁移的是配置与构建的分工。** Linux 的 Kbuild 是内核源码随附的 Makefile/Kbuild 规则体系，使用 GNU Make；其顶层 Makefile 提供 `menuconfig`、`olddefconfig` 等目标。Zephyr 则由 CMake 生成后端规则，再通过其中的 `menuconfig` 目标进入 Python 配置界面。它们都可以处理 Kconfig，但接入程序和命令位置不同。

| 对照项 | Zephyr 实验工程 | Linux 内核工程 |
| --- | --- | --- |
| 构建规则来源 | CMake 根据应用与系统规则生成 Makefile 或 build.ninja | 内核源码中的顶层 Makefile、各目录 Kbuild/Makefile |
| 配置来源 | Kconfig 定义、板默认配置、prj.conf 等 | Kconfig 定义、所选 defconfig 或已有 .config 等 |
| 菜单入口 | `cmake --build 构建目录 --target menuconfig`；west 可用 `-t menuconfig` | 从内核源码调用 `make menuconfig`；分离输出时同样传 `O=输出目录` |
| 自动配置 | CMake 配置阶段自动计算，菜单可选 | 可用 `make defconfig` 或 `make olddefconfig` 等非交互目标，菜单同样可选 |
| 配置产物 | 构建目录的 zephyr/.config 与 zephyr/include/generated/zephyr/autoconf.h | 默认配置位于内核输出树 .config，构建准备生成 include/generated/autoconf.h 等 |

Linux 内核这些命令是两套构建接口的对照，此处不在 Zephyr 目录执行，也不下载或安装内核。后续在 Linux 主机或 WSL Linux 中准备所选内核版本要求的编译器、Make 和菜单依赖，再建立独立内核源码与输出树。Zephyr 的 ARM SDK、BOARD 和 prj.conf 不能直接作为 Linux 内核的配置输入；选择 Ninja 也不是 Linux Kbuild 的可替换后端。

[回到 Zephyr 配置菜单实验](../labs/p008/用menuconfig查找配置依赖.md)
