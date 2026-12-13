---
id: zephyr-module-metadata
title: 从模块目录设计 zephyr/module.yml
kind: reference
status: maintained
domains: [zephyr, cmake, modules]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 从模块目录设计 zephyr/module.yml

拿到一个已有仓库，先问两件事。工程从哪里得到模块根 `R`？从这个根往下，哪些文件需要交给 Zephyr？[模块发现](../P003_自定义源码模块与配置开关.md#section-3-1-2)解决第一问。本篇从第二问开始，按要交付的能力选字段。

## 1. 只交付一个库，最少要写什么

假定目录是 `radio/zephyr/module.yml`、`radio/port/CMakeLists.txt` 和 `radio/src/radio.c`。若候选是 `radio/`，写在声明里的路径从 `radio/` 出发。下面的 `port` 是目录。源文件由那个目录里的构建规则登记。

```yaml
name: radio
build:
  cmake: port
```

YAML 用缩进表达层级。下文 `build.cmake` 表示先进入 `build:`，再找下一层的 `cmake:`。写成单个键 `build.cmake: port` 会丢掉这个层级。`[bus, codec]` 是列表，等价于另起两行分别写 `- bus` 与 `- codec`。布尔量用无引号的 `true` 或 `false`，像 `"on"`、`"1.0"` 这样容易被 YAML 转型的字符串要加引号。

[字段定义](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/scripts/schemas/module-schema.yaml)约束数据类型，[读取程序](https://github.com/zephyrproject-rtos/zephyr/blob/25c8f4a23988dd3b2cfb463613622738298c2d6c/scripts/zephyr_module.py)决定实际用途。本版根对象没有必填键。空映射 `{}` 与空文件不同，空文件会读成空值。写错键名也可能通过结构检查，要继续核对生成物。

| 位置 | 表达方式和缺省行为 | 谁使用这个值 |
| --- | --- | --- |
| `name` | 可选字符串，省略取 `R` 的末级目录名 | `parse_modules` 用它去重和匹配依赖。`my-radio` 生成变量时会变成 `MY_RADIO`，避免和 `my_radio` 共用变量名 |
| `build` | 可选映射。省略时沿用常规入口探测 | 下面各项都缩进到这一层，具体入口各自独立 |
| `build.cmake` | 字符串目录，常用 `.`、`port`。省略探测 `zephyr/CMakeLists.txt` | `process_cmake` 检查目录中的 `CMakeLists.txt`。显式指定却找不到会报错，默认位置缺失则记录空入口 |
| `build.kconfig` | 字符串文件名，如 `Kconfig` 或 `port/Kconfig.radio`。省略探测 `zephyr/Kconfig` | `process_kconfig` 为配置系统生成引入语句。显式文件必须存在，缺少默认文件时仍可登记模块身份 |
| `build.depends` | 模块名字符串列表，默认无。例 `depends: [bus, codec]` | 两个依赖都要能发现。按依赖先后排序，缺项或环会停止配置。下载版本仍由项目管理者决定 |
| `build.cmake-ext`、`build.kconfig-ext` | 两个独立布尔量，默认 `false` | `true` 时相应入口转到外置规则，优先于同类本地路径。按[外置接入示例](../P005_HC32与外部源码模块接入.md#section-4-5-1)核对 `modules/modules.cmake` |
| `build.sysbuild-cmake`、`build.sysbuild-kconfig` | 分别为目录字符串和文件路径字符串，省略不额外引入对应的 sysbuild 文件 | 交给组织多个镜像的上层构建，各镜像内的常规入口仍由前两项指定 |
| `build.sysbuild-cmake-ext`、`build.sysbuild-kconfig-ext` | 各为布尔量，默认 `false` | 对应的 sysbuild 入口改用外置规则 |
| `build.settings` | 可选映射。一个搜索根也不提供时整段省略 | `process_settings` 只输出认识的根，供后面的查找步骤追加 |

**试着只删去 `cmake: port` 这一行。** 同时删除空的 `build:` 行，保留 `name: radio`。若 `R/zephyr/` 里只有声明，模块仍可被识别，但 `zephyr_modules.txt` 第三列为空。重新指定 `cmake: port` 后第三列应变成 `R/port`。如果改成 `cmake: port/CMakeLists.txt`，脚本会把文件名当目录再补一次文件名。

<a id="settings"></a>

## 2. 模块还带硬件时，如何选择 settings

![从同一份模块声明中分开读取身份、构建入口和搜索根](../assets/p003-module-fields.svg)

从图中任一蓝色字段沿箭头核对橙色输出。前三行描述模块自己。后三行把目录提供给其他查找程序，能单独取舍。举例说，只给已有芯片做一块新板，仓库只有 `R/hw/boards/`，就只写这一项。

```yaml
build:
  settings:
    board_root: hw
```

`process_settings` 遍历下面七个已知键。**键名由 Zephyr 约定，值由目录布局决定。** 每项可省略，每项只填一个路径字符串。给路径加引号仍是字符串。相对路径按 `R / 值` 拼接，绝对路径会让模块依赖本机目录。脚本不会在这里执行 CMake 或展开 `${变量}`、`~`。多个模块可以各交一个同类根，同一工程的多个根也可以从 [CMake 的列表输入](../P007_把新SoC接入已有架构.md#hc32-settings)追加。

| `build.settings` 下面的键 | 生成的 CMake 列表 | 若值为 `hw`，后续从哪里找 |
| --- | --- | --- |
| `board_root` | `BOARD_ROOT` | `R/hw/boards/` 下的板目录和 `board.yml` |
| `soc_root` | `SOC_ROOT` | `R/hw/soc/` 下的 `soc.yml` 和芯片支持 |
| `dts_root` | `DTS_ROOT` | `R/hw/dts/` 下的描述文件和 `dts/bindings/`。包含语句与节点的 `compatible` 决定具体用到哪些 |
| `arch_root` | `ARCH_ROOT` | `R/hw/arch/` 下的新架构实现。沿用上游 Arm 时无需再登记 |
| `snippet_root` | `SNIPPET_ROOT` | `R/hw/snippets/` 下可选的构建片段 |
| `module_ext_root` | `MODULE_EXT_ROOT` | `R/hw/modules/modules.cmake` 登记的外部模块接入规则 |
| `sca_root` | `SCA_ROOT` | `R/hw/sca/<工具名>/` 下的静态分析工具集成 |

**反向核对。** 看见 `R/company/boards/厂商/板名/board.yml`，把 `boards/` 连同后面部分去掉，再把开头 `R/` 去掉，剩下 `company`。看见 `R/boards/…` 就填 `.`。只移动板时只改板根。[两份可对照的布局](../P007_把新SoC接入已有架构.md#hc32-settings)展示板、芯片和设备树各自的落点。

## 3. 哪些字段交给构建之外的工具

`tests`、`samples`、`boards` 都在顶层，都是可选的路径字符串列表。例如 `tests: [tests/unit, tests/driver]`。`process_twister` 为测试与样例目录生成测试搜索参数，`boards` 提供测试工具用的板根。要让应用构建能找到新板，仍须按上一节登记构建用的板根。

| 顶层开始的字段 | 取值和使用者 |
| --- | --- |
| `runners` | 对象列表，每项必填 `file` 字符串，指向实现烧录或调试 runner 的 Python 文件。例 `runners: [{file: scripts/probe.py}]` |
| `package-managers.pip.requirement-files` | 依赖文件路径字符串列表，供 Python 包管理工具汇集模块需求 |
| `security.external-references` | 字符串列表，提供外部安全标识，供软件物料清单等工具关联 |
| `blobs` | 二进制依赖对象列表，按下表逐项描述。声明、获取和校验分开进行 |

| `blobs[]` 内部 | 取值范围和位置 |
| --- | --- |
| 必填 `path`、`license-path` | 两个字符串。前者相对 `R/zephyr/blobs/`，后者相对 `R/`，分别定位载荷和许可文件 |
| 必填 `type`、`version`、`sha256` | 类型只取 `img` 或 `lib`。版本填字符串，摘要填 SHA-256 十六进制字符串，供实际文件校验 |
| 必填 `url`、`description` | 地址为单个字符串或字符串列表，说明为字符串 |
| 可选 `click-through`、`doc-url`、`fetcher`、`size` | 分别为许可确认布尔量、文档地址字符串、获取器名称字符串、以字节计的整数大小 |

[官方模块指南](https://docs.zephyrproject.org/latest/develop/modules.html) · [回到自定义库实验](../P003_自定义源码模块与配置开关.md#section-3-2)
