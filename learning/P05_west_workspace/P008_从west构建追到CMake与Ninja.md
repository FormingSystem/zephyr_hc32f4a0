---
id: zephyr-west-mechanism-08
title: 从west构建追到CMake与Ninja
kind: engineering
status: maintained
domains: [zephyr, west]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 第 8 章　从west构建追到CMake与Ninja

已经下载了源码，为什么 `west build` 仍然要运行 CMake？先让命令停在生成构建规则的时刻，看磁盘上还缺什么。

## 8.1 先生成规则，再生成固件

这次进入**已经初始化的 Zephyr 工作区里的 Zephyr 源码根**，里面应有 `samples/hello_world`、`scripts/west-commands.yml`。需要可用的 Zephyr Python 环境、CMSIS 6、SDK、CMake 和 Ninja。选择一个从未用过的构建目录，避免把上一次的 ELF 当成本次结果。以下使用 UCRT64 Bash。

```bash
# 查提供者与命令是否可用。普通 basic 工作区没有这个扩展
west topdir
west help build
# 板和输出目录由 build 解析。双横线之后的选项交给 CMake
west -v build -b mps2/an386 -d build/west-kw --cmake-only samples/hello_world -- -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
# 只执行了配置和生成，此时没有 ELF
grep -E '^(BOARD|CMAKE_GENERATOR|CMAKE_EXPORT_COMPILE_COMMANDS):' build/west-kw/CMakeCache.txt
ls build/west-kw/build.ninja build/west-kw/compile_commands.json
test ! -f build/west-kw/zephyr/zephyr.elf && echo "rules only"
# 复用同一目录，运行生成的构建系统，然后再构建一次
west -v build -d build/west-kw
ls build/west-kw/zephyr/zephyr.elf
west -v build -d build/west-kw
```

首次日志应能找到 `Running CMake` 和 `-DBOARD=mps2/an386`。下一次能找到 `cmake --build` 与编译、链接输出。没有输入变化时第三次可见 Ninja 的 `no work to do`。若有总是执行的自定义目标，则以是否重编 `main.c` 为准。若要运行，执行 `west build -d build/west-kw -t run`，看到 `Hello World!` 后按 Ctrl+A 再按 X 退出模拟器。

## 8.2 为什么第二次可以省略板名和源目录

![从实际 build 参数经过 Build、CMake 和 Ninja 到输出文件](assets/build-call.svg)

`west build` 是工作区扩展。第一次它将选定的应用、板、构建目录和 CMake 选项合成配置命令。CMake 从应用 `CMakeLists.txt` 开始，加载 Zephyr，组织模块、设备树、Kconfig 与各个目标，生成构建规则。`--cmake-only` 在此返回。第二次提供 `-d`，扩展可以依据已有缓存找到相同应用和板，随后由 CMake 调用生成器对应的构建工具。

要传新的 CMake 值，把 `-D键=值` 放在 `--` 后面。只想要求重新配置可用 `-c`。更换板或应用时可选另一个新目录。`-p always` 会清理选定构建目录的生成物后再配置，应先确认目录归属。源码能否离线使用取决于依赖是否齐全。获取仓库由 `west update` 负责，现有工作区中使用 `west build` 也可以完全离线。

## 8.3 从一条参数追到 Python 的调用边界

从 [命令规格](../../zephyr/scripts/west-commands.yml) 的 `name: build` 进入 [Build](../../zephyr/scripts/west_commands/build.py)。在 `do_run` 内按本例输入逐项查找。

| 参数 | 成员或方法 | 下游实际看到的值 |
| --- | --- | --- |
| `samples/hello_world` 和 `--` 后面的选项 | `_parse_remainder` 分配 `args.source_dir` 与 `args.cmake_opts`，`_find_source_dir` 确认 `self.source_dir` | `-S` 对应的应用目录与 `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON` |
| `-b mps2/an386` | `args.board` 经 `_find_board` 选出板和来源 | `_run_cmake` 构造 `-DBOARD=mps2/an386` |
| `-d build/west-kw` | `_setup_build_dir` 从 `args.build_dir` 确认 `self.build_dir` | 配置时的 `-B`，下一次构建所选的目录 |
| `--cmake-only` | `args.cmake_only` 控制 `do_run` 提前返回 | 没有对应的 CMake 缓存键，首次不会进入 `_run_build` |
| 第二次不传该选项 | `_run_build(args.target, args.domain)` 调用 [zcmake.py](../../zephyr/scripts/west_commands/zcmake.py) 的 `run_build` | `cmake --build` 启动 Ninja，读取 `build.ninja` |

可以从 [P03 的构建入口](../P03_zephyr_project_architecture/P002_从应用到固件的工程分工.md#cmake-entry) 直接运行 CMake，对照配置与构建两个阶段。直接入口省去扩展命令解析，仍要明确工具链和模块根。对照阅读 [构建烧录与调试](https://docs.zephyrproject.org/latest/develop/west/build-flash-debug.html)、[不使用west](https://docs.zephyrproject.org/latest/develop/west/without-west.html)。

[上一章　配置作用域与命令分发](P007_配置作用域与命令分发.md) · [专题大纲](大纲.md) · [下一章　建立第一个多仓库工作区](P009_建立第一个多仓库工作区.md)
