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
| `name` | 可选字符串，省略取 `R` 的末级目录名 | `parse_modules` 用它去重和匹配依赖。`my-radio` 生成变量时会变成 `MY_RADIO`，避免和 `my_radio` 共用变量名。转成 `CURRENT` 的名称会与构建系统的当前模块变量冲突，配置时报错 |
| `build` | 可选映射。省略时沿用常规入口探测 | 下面各项都缩进到这一层，具体入口各自独立 |
| `build.cmake` | 字符串目录，常用 `.`、`port`。省略探测 `zephyr/CMakeLists.txt` | `process_cmake` 检查目录中的 `CMakeLists.txt`。显式指定却找不到会报错，默认位置缺失则记录空入口 |
| `build.kconfig` | 字符串文件名，如 `Kconfig` 或 `port/Kconfig.radio`。省略探测 `zephyr/Kconfig` | `process_kconfig` 为配置系统生成引入语句。显式文件必须存在，缺少默认文件时仍可登记模块身份 |
| `build.depends` | 模块名字符串列表，默认无。例 `depends: [bus, codec]` | 两个依赖都要能发现。按依赖先后排序，缺项或环会停止配置。下载版本仍由项目管理者决定 |
| `build.cmake-ext`、`build.kconfig-ext` | 两个独立布尔量，默认 `false` | `true` 时相应入口转到外置规则，优先于同类本地路径。按[外置接入示例](../P008_HC32与外部源码模块接入.md#section-4-5-1)核对 `modules/modules.cmake` |
| `build.sysbuild-cmake`、`build.sysbuild-kconfig` | 分别为目录字符串和文件路径字符串，省略不额外引入对应的 sysbuild 文件 | 交给组织多个镜像的上层构建，各镜像内的常规入口仍由前两项指定 |
| `build.sysbuild-cmake-ext`、`build.sysbuild-kconfig-ext` | 各为布尔量，默认 `false` | 对应的 sysbuild 入口改用外置规则 |
| `build.settings` | 可选映射。一个搜索根也不提供时整段省略 | `process_settings` 只输出认识的根，供后面的查找步骤追加 |

<a id="probe-module"></a>

### 1.1 不编译就能验证哪些字段

想知道自己的一行 YAML 到底有没有被读取，可以先单独运行发现脚本。它会给出模块和搜索根记录，不会执行库的 `CMakeLists.txt`。这里用一个只含声明和空规则文件的 `radio` 目录，把构建入口与硬件搜索根分开观察。

```bash
# UCRT64，已准备 Zephyr Python 依赖，从含 VERSION 的 Zephyr 源码根运行。
# 只在新目录写样例。若同名实验已存在，请另选一个未用过的目录名。
source .venv/Scripts/activate
mkdir -p build/learning-tools
trial=build/learning-tools/module-metadata
mkdir "$trial" && (
  cd "$trial" || exit 1
  mkdir -p radio/zephyr radio/port
  touch radio/port/CMakeLists.txt
  cat > radio/zephyr/module.yml <<'YAML'
name: radio
build:
  cmake: port
  settings:
    board_root: hw
YAML
)
```

确认上一步成功，打开 `$trial/radio/zephyr/module.yml` 检查缩进。以下命令可以重复执行。每次只改一项，保持其他行原样。

```bash
# UCRT64，仍在 Zephyr 源码根，trial 沿用上段的实验目录。
# --modules 只给一个候选根。成功后再读两份输出，避免把之前的结果当成本次结果。
python scripts/zephyr_module.py --zephyr-base "$(cygpath -am .)" \
  --modules "$(cygpath -am "$trial/radio")" \
  --cmake-out "$trial/zephyr_modules.txt" \
  --settings-out "$trial/zephyr_settings.txt" && \
  cat "$trial/zephyr_modules.txt" "$trial/zephyr_settings.txt"
```

以 `R` 代指 `radio` 的完整路径。模块记录是 `"radio":"R":"R/port"`，搜索根记录是 `"BOARD_ROOT":"R/hw"`。即使没有建立 `hw/boards/`，仍会写出第二条记录。原因是 `process_settings()` 在此处只拼路径，具体哪块板可用还要由找板程序判断。

接下来每次只替换 `cmake: port` 一行，运行同一条 Python 命令。最后恢复原行。

| 换成哪一行 | 此时能观察到什么 | 哪段实现决定结果 |
| --- | --- | --- |
| `cmake: [port]` | 报错中有 `$.build.cmake`，要求字符串 | `process_module()` 用字段定义校验类型。列表即使只有一项也不符合要求 |
| `cmake: port/CMakeLists.txt` | 报指定目录中缺少 `CMakeLists.txt` | `process_cmake()` 调用 `validate_setting()`，把给定值当目录，再接一次文件名 |
| `cmkae: port`，刻意把字母写反 | 脚本成功，但第三列为 `""` | 教材版本允许未知键。读取 `meta["build"]` 时没有取到 `cmake`，默认的 `R/zephyr/CMakeLists.txt` 也不存在 |

所以要交付源码库，除了检查脚本退出状态，还要检查第三列指向的目录。若有明确的模块记录却没有编译规则，可回到 [P003 的变量对照](../P003_自定义源码模块与配置开关.md#module-implementation)查 CMake 最终得到的值。

<a id="settings"></a>

## 2. 模块还带硬件时，如何选择 settings

![从同一份模块声明中分开读取身份、构建入口和搜索根](../assets/p003-module-fields.svg)

从图中任一蓝色字段沿箭头核对橙色输出。前三行描述模块自己。后三行把目录提供给其他查找程序，能单独取舍。举例说，只给已有芯片做一块新板，仓库只有 `R/hw/boards/`，就只写这一项。

```yaml
build:
  settings:
    board_root: hw
```

`process_settings` 遍历下面七个已知键。**键名由 Zephyr 约定，值由目录布局决定。** 每项可省略，每项只填一个路径字符串。给路径加引号仍是字符串。相对路径按 `R / 值` 拼接，绝对路径会让模块依赖本机目录。脚本不会在这里执行 CMake 或展开 `${变量}`、`~`。多个模块可以各交一个同类根，同一工程的多个根也可以从 [CMake 的列表输入](../P010_把新SoC接入已有架构.md#hc32-settings)追加。

| `build.settings` 下面的键 | 生成的 CMake 列表 | 若值为 `hw`，后续从哪里找 |
| --- | --- | --- |
| `board_root` | `BOARD_ROOT` | `R/hw/boards/` 下的板目录和 `board.yml` |
| `soc_root` | `SOC_ROOT` | `R/hw/soc/` 下的 `soc.yml` 和芯片支持 |
| `dts_root` | `DTS_ROOT` | `R/hw/dts/` 下的描述文件和 `dts/bindings/`。包含语句与节点的 `compatible` 决定具体用到哪些 |
| `arch_root` | `ARCH_ROOT` | `R/hw/arch/` 下的新架构实现。沿用上游 Arm 时无需再登记 |
| `snippet_root` | `SNIPPET_ROOT` | `R/hw/snippets/` 下可选的构建片段 |
| `module_ext_root` | `MODULE_EXT_ROOT` | `R/hw/modules/modules.cmake` 登记的外部模块接入规则 |
| `sca_root` | `SCA_ROOT` | [FindScaTools.cmake](../../../zephyr/cmake/modules/FindScaTools.cmake) 查找 `R/hw/cmake/sca/<工具名>/sca.cmake` |

**反向核对。** 看见 `R/company/boards/厂商/板名/board.yml`，把 `boards/` 连同后面部分去掉，再把开头 `R/` 去掉，剩下 `company`。看见 `R/boards/…` 就填 `.`。只移动板时只改板根。[两份可对照的布局](../P010_把新SoC接入已有架构.md#hc32-settings)展示板、芯片和设备树各自的落点。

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
