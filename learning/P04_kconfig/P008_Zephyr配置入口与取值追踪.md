---
id: zephyr-kconfig-mechanism-08
title: Zephyr配置入口与取值追踪
kind: engineering
status: maintained
domains: [zephyr, kconfig]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 第 8 章　Zephyr配置入口与取值追踪

产品说自己采样间隔是 45 秒，但开发者在定义里找到的是 10，应用默认文件里又写着 15。先让程序告诉我们收到的值，再查是谁提供的。

## 8.1 在同一构建目录做三次配置

把 [period_probe](labs/period_probe/) 整个应用放在 `zephyr-main` 同级。准备好第 4 章用的 Zephyr SDK、Python 环境、CMake、Ninja 与 CMSIS 6。以下从 `zephyr-main/` 运行，使用 UCRT64 Bash。把 `build/period` 留作本次实验的新目录。这里的 `ZEPHYR_MODULES` 固定为本板需要的 CMSIS 6 根，整个实验不改变它。

```bash
export ZEPHYR_BASE="$(cygpath -am .)"
cmsis="$(cygpath -am ../modules/hal/cmsis_6)"
# 先不指定额外应用片段。主配置来自 period_probe/prj.conf
cmake -S ../period_probe -B build/period -G Ninja -DBOARD=mps2/an386 "-DZEPHYR_MODULES=$cmsis"
cmake --build build/period
cmake --build build/period --target traceconfig
grep READER_PERIOD build/period/zephyr/kconfig-trace.md
cmake --build build/period --target run
```

应看到 `CMake period = 15`，报告的 `assigned` 指向 `prj.conf:2`，串口打印 `period=15 console=1`。程序仅打印配置，不会让读者实际等 15 秒。每次在 QEMU 中按 Ctrl+A 再按 X，回到同一终端。

```bash
# 先不改输入，观察 Loaded configuration 是否指向已有的 zephyr/.config
cmake -S ../period_probe -B build/period
# 在主文件之后合入 slow.conf，相对路径从应用配置目录算
cmake -S ../period_probe -B build/period -DEXTRA_CONF_FILE=slow.conf
cmake --build build/period
cmake --build build/period --target traceconfig
grep READER_PERIOD build/period/zephyr/{.config,kconfig-trace.md,include/generated/zephyr/autoconf.h}
cmake --build build/period --target run
```

这次 `Merged configuration` 中应有 `slow.conf`。报告指向 `slow.conf:2`，C 头文件中能找到 `#define CONFIG_READER_PERIOD 45`，串口为 `period=45 console=1`。如果只删掉终端中的 `-D`，缓存里还保留着追加文件。执行下面的命令撤销它。

```bash
# 清除这一个缓存键，保留板和工具链设置
cmake -S ../period_probe -B build/period -UEXTRA_CONF_FILE
cmake --build build/period
cmake --build build/period --target traceconfig
grep READER_PERIOD build/period/zephyr/kconfig-trace.md
# 独立目录做拼写反例。预期配置失败，不继续编译这个目录
cmake -S ../period_probe -B build/period-typo -G Ninja -DBOARD=mps2/an386 "-DZEPHYR_MODULES=$cmsis" -DEXTRA_CONF_FILE=typo.conf
```

正常目录恢复为 15。反例把 `PERIOD` 错写为 `PEROID`，查看 `typo.conf:2` 对未定义符号的赋值警告。教材版本随后提示 `Aborting due to Kconfig warnings`。此时排查的是符号名和定义入口，不用查链接器。

## 8.2 哪些文件让这个值进入工程

![以追加 slow.conf 为例，定义、设备树与请求如何汇合，再交给三个消费者](assets/kconfig-engine.svg)

先打开 [应用入口](labs/period_probe/Kconfig)。`source "Kconfig.zephyr"` 从 Zephyr 的源码根接上系统定义树，`rsource "settings/Kconfig"` 从应用入口所在目录找到[自定义符号](labs/period_probe/settings/Kconfig)。漏掉后者，即使文件存在，应用片段也无法给新符号赋值。

| 想做的事 | 配置命令或应用 CMakeLists.txt 写法 | 谁在何时读取 |
| --- | --- | --- |
| 按惯例选择入口 | 不传 `KCONFIG_ROOT` | 优先选应用目录的 `Kconfig`，没有时取 Zephyr 根的 `Kconfig` |
| 指定另一个入口 | `-DKCONFIG_ROOT=Kconfig.product` 或 `set(KCONFIG_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/Kconfig.product")` | 在 `find_package(Zephyr)` 之前确定。这里是一个定义文件，普通相对路径按应用源码目录解析。不能把它当片段列表追加 |
| 保留定义入口，只叠加产品值 | `-DEXTRA_CONF_FILE=slow.conf` 或 `list(APPEND EXTRA_CONF_FILE slow.conf)` | 在同一配置阶段选择有序赋值片段。两种写法择一，命令行缓存可用 `-U` 清除 |

再看 `READER_HAS_CONSOLE`。它没有用户提示，取值来自设备树。以下用变量把包含逗号的名字作为**一个参数**传入。

```kconfig
CONSOLE_KEY := zephyr,console
config READER_HAS_CONSOLE
    def_bool $(dt_chosen_enabled,$(CONSOLE_KEY))
```

[设备树查询函数](../../zephyr/scripts/kconfig/kconfigfunctions.py) `dt_chosen_enabled` 接收一个 chosen 属性名，检查选中节点是否启用。直接写 `$(dt_chosen_enabled,zephyr,console)` 会被拆成两个实参。对照 `build/period/zephyr/zephyr.dts` 的 `chosen` 与目标节点，再看程序用 `IS_ENABLED` 得到的 1。

## 8.3 追到实现并把交互修改保存到正确位置

1. [kconfig.cmake](../../zephyr/cmake/modules/kconfig.cmake) 选 `KCONFIG_ROOT` 并组合 `merge_config_files`。教材版检查已有 `.config`、输入校验记录、设备树和上次使用的定义文件等条件，再决定复用或重新合并。这里第一次和修改片段后都从板默认配置开始。
2. [kconfig.py](../../zephyr/scripts/kconfig/kconfig.py) 通过 Kconfiglib 建树，调用 `load_config` 合入请求，检查警告，写出 `.config` 和 `autoconf.h`。CMake 导入配置，[应用构建文件](labs/period_probe/CMakeLists.txt)打印变量值，[main.c](labs/period_probe/src/main.c)使用生成头中的宏。
3. [traceconfig.py](../../zephyr/scripts/kconfig/traceconfig.py) 使用追踪数据生成 `zephyr/kconfig-trace.md`。先找符号，区分用户赋值、默认值及反向选择，再回到报告指向的文件行。若当前结果来自复用的 `.config`，想检查最初的片段来源，可在新目录重跑相同配置。

还可以从正常目录运行 `cmake --build build/period --target menuconfig`，按 `/` 搜索 `READER_PERIOD`，进入条目后用回车输入区间内的新值，保存并退出。再编译查看有效值。交互调整先落在构建目录。确定要交付的产品差异后，把需要的请求写入应用片段，在新构建目录重新验证。查不到某个选项时，先检查定义文件是否读到，再看依赖和值的来源。

对照阅读 [配置系统概述](https://docs.zephyrproject.org/latest/build/kconfig/index.html)、[交互式配置界面](https://docs.zephyrproject.org/latest/build/kconfig/menuconfig.html)、[设置配置值](https://docs.zephyrproject.org/latest/build/kconfig/setting.html)、[Kconfig预处理函数](https://docs.zephyrproject.org/latest/build/kconfig/preprocessor-functions.html)、[追踪配置值来源](https://docs.zephyrproject.org/latest/build/kconfig/tracing.html)。

[上一章　默认值与反向依赖](P007_默认值与反向依赖.md) · [专题大纲](大纲.md) · [下一专题　west](../P05_west_workspace/大纲.md)
