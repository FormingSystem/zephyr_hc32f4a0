---
id: learning.west.zephyr-beginner
title: west 工作区与构建入口
kind: engineering
status: maintained
domains: [zephyr, west, cmake]
---

<!-- SPDX-License-Identifier: Apache-2.0 -->

# 第 8 章　west 工作区与构建入口

先在同一个终端比较两条命令。它们都叫 west，读取的文件和产生的结果各不相同。

| 命令 | 命令由谁提供 | 沿哪份输入查到结果 |
| --- | --- | --- |
| `west update` | west 内置的工作区管理命令 | 从 `.west/config` 找到选用的 manifest，按清单中的项目和修订取得源码 |
| `west build -b mps2/an386 samples/hello_world` | Zephyr 在清单中登记的 west 扩展 | 扩展把应用和板目标交给 CMake；由 Zephyr 的构建规则发现板、处理配置并生成构建系统 |

使用 [P005 准备好的工作区](P005_源码依赖与离线准备.md#section-5-1)可以跟查 `zephyr-main/west.yml`。使用归档的读者也可沿用 P007 的构建结果，先对照后半章的 CMake 调用。8.2.1 节另列由下游维护清单时的目录关系。

![west零基础与Zephyr构建](assets/p009-diagram-01.svg)

沿图先查看工作区和清单，再查扩展如何接收 `-b`。已有完整工作区时，可以全程从查询开始；只有清单项目确实缺失，才需要选择允许访问的来源并更新。

**实验基线**　Windows UCRT64，从 Zephyr 源码根执行，west 1.5.0，Zephyr 修订 `25c8f4a23988dd3b2cfb463613622738298c2d6c`。先按 [P003 恢复项目 Python](P003_主机工具与Python环境_UCRT64.md#section-3-2-2)，再使用[本章命令索引](commands/current/P008_west工作区与构建入口/README.md)。

<a id="west-core"></a>

<a id="section-8-1"></a>

本章的 Windows 操作沿用 Ninja；Linux 读者已经可以在 [P007 Make 实验](P007_选择应用与硬件目标并构建.md#linux-make-build)得到 Make 构建目录。`west build` 对新目录默认使用 Ninja，这个默认值可以覆盖：Linux 首次配置时将 `-G "Unix Makefiles"` 放到命令的 `--` 后面，并选用独立输出目录。`west config build.generator "Unix Makefiles"` 则保存后续新构建的生成器偏好；共享 Windows/Linux 工作区时不宜不加区分地设置它。已有目录继续使用自己的缓存，不能通过修改默认值原地转换生成器。

无论选择哪种后端，`west build -d 构建目录 -t menuconfig` 都是在请求该目录的配置菜单目标，并不是运行名为 `west menuconfig` 的内置命令。直接 CMake 路线和菜单保存规则见 [P007 配置实验](labs/p008/用menuconfig查找配置依赖.md#menuconfig-and-kbuild)。依据：[west 构建配置](https://docs.zephyrproject.org/latest/develop/west/build-flash-debug.html)，本地 `doc/develop/west/build-flash-debug.rst`；默认值与命令分派见 `scripts/west_commands/zcmake.py`、`build.py`。

## 8.1 先把 west 程序与 Zephyr 分开

west 是 Python 程序。`python -m pip install west==1.5.0` 将它装入当时选中的 Python 环境；本系列已在 P003 完成，不要在每次打开终端时重装。激活 `.venv` 后，终端可以找到该环境中的 `west` 入口。west 核心负责按照清单管理多个 Git 项目，也允许项目提供额外命令。

| 命令来自哪里 | 示例 | 操作的对象 |
| --- | --- | --- |
| pip 安装的 west 核心 | init、topdir、config、list、update、status | 工作区、清单、Git 项目 |
| Zephyr 源码提供的扩展 | build、boards、flash、debug、zephyr-export | Zephyr 的构建入口、板和工具 |
| 其他项目可提供的扩展 | 命令名取决于项目声明 | 由扩展实现决定 |

因此 `west --version` 能运行，只能说明 west 程序可用，不能证明 Zephyr 扩展、SDK 或 CMSIS 已经准备好。`west update` 取得源码；`west build` 调用构建。下载源码、选择 SDK 和编译固件是三个不同动作。

```bash
# Windows UCRT64；进入 P002 的源码根，复用 P003 创建的环境。
# UCRT64，从含 VERSION 和 samples 的 Zephyr 源码根执行。
source .venv/Scripts/activate
python --version
west --version
west --help
```

预期 Python 3.12.10、west 1.5.0；帮助中的扩展命令还取决于当前工作区。若 `west` 不存在，返回 [P003 §3.2.2](P003_主机工具与Python环境_UCRT64.md#section-3-2-2) 确认激活的是哪一个 venv，不通过新建 `.west` 解决 Python 安装问题。依据：[west Basics](https://docs.zephyrproject.org/latest/develop/west/basics.html)，源码说明 `doc/develop/west/basics.rst`；west 自身实现位于安装的 Python 包 `west/app`，不是 Zephyr 的 `scripts/west_commands`。

<a id="west-workspace"></a>

<a id="section-8-2"></a>

## 8.2 工作区怎样找到正确的清单

同一台电脑上可能有几份 `west.yml`。运行 `west topdir` 取得当前工作区根后，到它下面打开 `.west/config`。在本例中，`[manifest]` 的 `path = zephyr-main` 和 `file = west.yml` 合在一起才指向接下来要读的文件。因此排查“为什么更新了另一组模块”时，第一步是认出这份清单，再到它的 `projects` 中找模块名。下图中的目录均可沿这两项设置找到。

<span style="color:var(--typora-code-color-175cd3, #175cd3)">工作区是多个项目的共同目录</span>；Zephyr 源码根只是其中一个项目。当前实验的预期结构如下，目录名是本系列选择的名字，west 不要求所有用户都叫 zephyr-main：

```text
工作区根/
├── .west/                            west init 生成的工作区管理目录
│   └── config                        无扩展名的文本文件，保存本地配置
├── zephyr-main/                      P003 下载的官方源码
│   ├── west.yml                      官方原有清单，保留原样
│   ├── scripts/west-commands.yml      官方原有扩展命令声明
│   └── .venv/                        P004 的 Python 环境
└── modules/hal/                       west update 或配套归档准备
    ├── cmsis/
    └── cmsis_6/
```

从 Zephyr 源码根打开 `../.west/config`，可读到工作区选择的清单仓库和清单文件。

**终端显示示例**：第 1 行是带提示符的读取命令，第 2—4 行是返回的文件内容，不要把输出一起当作命令执行。

```text
$ cat ../.west/config
[manifest]
path = zephyr-main
file = west.yml
```

west 从当前目录向上寻找 `.west`；找到后读取 config 中的 `manifest.path` 和 `manifest.file`，组合成活动清单位置。找不到时还有 `ZEPHYR_BASE` 等回退行为，详见官方 Basics；教程明确进入源码根，避免依赖无意继承的旧环境。

![从当前工作区找到活动的 west.yml](assets/p009-diagram-02.svg)

三项结果按“工作区根、清单项目目录、文件名”拼合。本例中 `manifest.path` 相对于工作区根，`manifest.file` 相对于清单项目目录。

先做只读检查，不无条件执行 init：

```bash
# Windows UCRT64；源码根；P004 环境已经存在。
# UCRT64，从含 VERSION 和 samples 的 Zephyr 源码根执行。
source .venv/Scripts/activate
west topdir
west config manifest.path
west config manifest.file
```

本系列预期依次为工作区根、`zephyr-main`、`west.yml`。若一致，直接复用。`already initialized in` 表示工作区已经存在，不是需要删除 `.west` 的理由。若指向其他目录，先核对当前所在位置与已有配置，不能继续下载到错误工作区。

**只有 topdir 明确报告当前没有工作区**，并确认这个源码目录中有 P002 下载的完整 `west.yml` 时，才使用本地清单初始化：

```bash
# Windows UCRT64；仅“尚无工作区”分支。已有工作区跳过整块。
# UCRT64，从含 VERSION 和 samples 的 Zephyr 源码根执行。
source .venv/Scripts/activate
test -f west.yml && west init -l . &&
  west topdir && west config manifest.path && west config manifest.file
```

`-l .` 表示使用当前目录中的现有清单，生成父级工作区的 `.west/config`，不下载另一份 Zephyr，不要求重写清单。解压 ZIP 的源码不含上游 Git 历史，不要为了跟本章而随意补造官方提交；本地清单用法与项目下载的 Git 元数据分别处理。`init` 本身不下载 CMSIS，下载是下一节的 update。依据：[工作区](https://docs.zephyrproject.org/latest/develop/west/workspaces.html)、[west init](https://docs.zephyrproject.org/latest/develop/west/built-in.html#west-init)，本地原件 `doc/develop/west/workspaces.rst`、`built-in.rst`。

工作区就绪后，直接打开本地配置，观察前面的查询值保存在哪里：

```bash
# Windows UCRT64；8.2 已确认当前源码根属于目标工作区。
# UCRT64，从含 VERSION 和 samples 的 Zephyr 源码根执行。
ls -l ../.west/config && cat ../.west/config
```

`ls -l` 显示文件类型、权限、大小和时间，开头的 `-` 表示普通文件；目录则以 `d` 开头。`cat` 才显示文件正文。本系列使用本地初始化后，配置中的清单部分如下，这是工具生成的内容，用来核对，无须另建文件：

```ini
[manifest]
path = zephyr-main
file = west.yml
```

打开工作区根的 `.west/config`，在 `[manifest]` 节中沿两个字段找清单：

1. `path` 是清单仓库相对**工作区根**的位置。用 `west config manifest.path` 查询，本例得到 `zephyr-main`。
2. `file` 是清单相对**清单仓库**的位置。用 `west config manifest.file` 查询，本例得到 `west.yml`。

把两段接起来，UCRT64 中的实际文件是 `工作区根/zephyr-main/west.yml`。打开它才会看到项目和版本；初始化写入 `.west/config` 的只是定位这份清单的信息。

<a id="downstream-manifest"></a>

### 8.2.1 官方清单与下游清单

同样执行 `west update`，为何一台电脑从公司 Git 下载，另一台却连接 GitHub？先运行 `west manifest --path` 确认当前清单位置；本例指向 `zephyr-main/west.yml`。初始化工作区只建立本地与清单的联系，所选项目及其版本要看解析后的清单。

1. **直接使用 Zephyr 清单。** 该源码修订的 `west.yml` 给出 CMSIS 等项目的地址、修订和路径。换了主源码版本，先核对新清单的记录。
2. **清单含有 `import`。** 顶层若只把 Zephyr 指向内部 Git，导入项目中未覆盖的 CMSIS 地址仍可能指向 GitHub。顶层为同名项目提供的完整定义优先，核对其 `url`、`path` 和 `revision`。
3. **解析出的版本与预想不同。** 从项目导入时，west 通常读项目 `manifest-rev` 所指提交中的清单。编辑该项目工作树内的文件未必改变导入结果。补齐允许来源的 Git 对象后，用 `west manifest --resolve` 检查最终项目定义。

要自己建立产品仓库、固定上游并管理这些定义，参见 [P03 的下游工作区](../P03_zephyr_project_architecture/P013_树外下游与树内贡献工程.md#downstream-workspace)。使用归档时，可将与清单修订相符的模块目录交给 P007 的 CMake 路线。

<a id="west-download"></a>

<a id="section-8-3"></a>

## 8.3 清单怎样决定下载什么

这一节只需从现有项目认出来源、修订和放置目录。自己写清单时，[P05 的工作区和清单](../P05_west_workspace/P001_west工作区与清单入口.md)从空目录开始，分别验证默认值、项目组和导入优先级。

这里沿 MPS2 对照查询 `cmsis` 和 `cmsis_6` 两个配套项目。它们的名字可用于 west 查询和下载，是因为当前清单声明了这些项目。当前 Core 头由 cmsis_6 提供，不意味着准备材料时省略 cmsis。随后再查 `hal_xhsc`，用一次缺项查询理解清单的边界：它没有列出某个厂商仓库，不代表这个芯片永远无法使用 Zephyr，而是当前不能按该名字执行 `west update`。HC32 的清单外 HAL 分支在 [P03 P008](../P03_zephyr_project_architecture/P008_HC32与外部源码模块接入.md) 核对来源、取得固定版本，再按模块规则接入。

`west list --all` 可以查看包括非活动组在内的清单项目，但它不是“这个应用所需全部库”的计算结果。是否需要项目，要继续对照板、SoC、功能和源代码；下载以后有没有被采用，还要看本次构建产物。

清单是版本配套契约。项目项的 name 用于命令选择，URL 决定仓库来源，revision 决定要求的修订，path 决定相对工作区根的落点。清单还可能 import 其他清单；因此优先让 west 解析，而不是只用文本搜索猜结果。

```bash
# Windows UCRT64；源码根；8.2 已确认正确工作区。
# UCRT64，从含 VERSION 和 samples 的 Zephyr 源码根执行。
source .venv/Scripts/activate
# 只读解析结果，不下载、不修改清单。
west list cmsis cmsis_6 -f '{name} {url} {revision} {abspath}'
```

沿用本节官方清单时，两行结果分别指向 Zephyr 组织的 CMSIS、CMSIS_6 仓库，以及工作区的 `modules/hal/cmsis`、`modules/hal/cmsis_6`。两个项目分别核对自己的 revision；其中本基线的 cmsis_6 修订为 `1c1840af7a7e757d6e2fec3ddb0e5ce0dfcc93c8`，不能拿它校验 cmsis。公司清单则应与其内部地址及交付记录一致。升级源码后以新清单解析结果为准。

P005 已准备好材料且未更换清单的读者直接核验现有文件。首次获取或清单版本发生变化，而且已确认允许访问解析出的仓库地址时，再执行下面块；禁止 GitHub 的环境不能因为已经有工作区就跳过来源核对。**更新已有模块前先保存其本地修改**，不要拿教程的版本更新覆盖正在开发的依赖。

```bash
# Windows UCRT64；源码根；工作区正确，模块本地修改已保存，项目地址允许访问。
# P003 已核对原生 Git 来源；本块防止当前窗口选回 MSYS2 Git。
# UCRT64，从含 VERSION 和 samples 的 Zephyr 源码根执行。
source .venv/Scripts/activate
type -a git
if test "$(type -t git)" != file; then
  printf 'Git 缺失或被别名/函数遮蔽，回到 P004 修复，不执行更新。\n' >&2
elif python - <<'PY'
import shutil
import sys

git_path = shutil.which("git")
print("Python:", sys.executable)
print("Git:", git_path)
if not git_path:
    raise SystemExit("找不到 Git，回到 P004 修复，不执行更新。")
normalized = git_path.replace("\\", "/").casefold()
if "/usr/bin/" in normalized:
    raise SystemExit("选中了 MSYS2 Git，回到 P004 修复，不执行更新。")
if not normalized.endswith(("/ucrt64/bin/git.exe", "/cmd/git.exe")):
    raise SystemExit("路径不属于本教程已核对的两条入口，回到 P004 确认后再更新。")
PY
then
  west update cmsis cmsis_6 &&
  test -f ../modules/hal/cmsis/zephyr/module.yml &&
  test -f ../modules/hal/cmsis_6/zephyr/module.yml &&
  test -f ../modules/hal/cmsis_6/CMSIS/Core/Include/core_cm4.h &&
  git -C ../modules/hal/cmsis rev-parse HEAD &&
  git -C ../modules/hal/cmsis_6 rev-parse HEAD &&
  git -C ../modules/hal/cmsis_6 rev-parse manifest-rev
fi
```

本块先排除 Bash 别名/函数遮蔽，再由当前 Windows Python 查询 Git。只允许 P003 已核对来源的 `ucrt64/bin/git.exe` 或 Git for Windows `cmd/git.exe` 入口；路径比较忽略扩展名大小写，因此 `git.EXE` 也能通过。路径检查不代替安装来源核对；`None`、`usr/bin` 或其他尚未确认的入口都会阻止更新，应回到 P003 修复。版本字符串是否带 `.windows.` 不再作为门槛。HEAD 和 manifest-rev 应与本次清单要求一致；目录存在不代表版本已经更新成功。`west update` 不带项目名会更新当前清单中适用的项目集合，可能下载很多仓库；本例只请求 cmsis 与 cmsis_6。它不会自动拉取 Zephyr 清单仓库的最新提交，更不会更新 SDK。先选 Zephyr 版本，再让 update 匹配其依赖，才有可复现的组合。

如果出现 `not a valid SHA1`，仅凭该行不能判定是上游删了提交。停止构建，回 P005 核对活动清单、west 实际调用的 Git、下载日志、仓库来源和修订是否可取得；不删除 `.west`，不擅自换成最新 ZIP，不关闭证书检查。清单没有 hal_xhsc 时，`west update hal_xhsc` 无法凭仓库存在就发现它；按 [P03 P008 的厂商模块步骤](../P03_zephyr_project_architecture/P008_HC32与外部源码模块接入.md) 下载并接入。

依据：[清单](https://docs.zephyrproject.org/latest/develop/west/manifest.html)、[west update](https://docs.zephyrproject.org/latest/develop/west/built-in.html#west-update)；原件 `doc/develop/west/manifest.rst`、`built-in.rst`。源码模块是否参加 CMake 构建还取决于模块发现与功能选择，详见 P009；被 west 下载不等于其所有源码都参与当前固件。

<a id="west-extensions"></a>

<a id="section-8-4"></a>

## 8.4 Zephyr 怎样把 build 命令交给 west

west 核心不内置每个版本的 Zephyr 构建细节。它读取清单中的扩展声明，由当前项目提供命令实现。下面都是**官方现有文件的只读摘录**，不能另存后覆盖原文件：

```yaml
# 只读：zephyr-main/west.yml 的 self 内已有此字段；不是新清单。
west-commands: scripts/west-commands.yml
```

```yaml
# 只读：scripts/west-commands.yml 中 build 的原有声明。
- file: scripts/west_commands/build.py
  commands:
    - name: build
      class: Build
      help: compile a Zephyr application
```

声明里的路径相对提供命令的项目根。west 先知道命令名和描述，执行 build 时才加载对应 Python 类；`Build` 继承 west 的命令扩展接口，处理 Zephyr 的板、应用目录、构建目录和相关选项。这就是通用 west 与 Zephyr 版本能够分开维护的原因。

上面的字段位于 `self`，是因为官方让 Zephyr 自己兼任清单仓库。若公司使用独立清单仓库，Zephyr 是 `projects` 中的一个项目，那么这个项目项需要保留相应的 `west-commands: scripts/west-commands.yml` 声明；从上游导入或覆盖项目时也要核对它。只有仓库 URL 和 revision，不能保证 west 知道该项目提供 build 命令。缺少声明时，init/list 等核心命令可能仍能运行，而 build 不可用；这不代表本地源码不能用 P007 的直接 CMake 入口构建。

![west 到哪里寻找 build 的实现](assets/p009-diagram-03.svg)

从 `west build --help` 里的 `build` 可以追到清单、命令声明和 `Build` 类。换一份 Zephyr 源码，这条查找路径会带到那份源码提供的实现。

```bash
# Windows UCRT64；源码根；工作区检查已通过。
# UCRT64，从含 VERSION 和 samples 的 Zephyr 源码根执行。
source .venv/Scripts/activate
west help build
west build --help
```

应看到 `-b/--board`、`-d/--build-dir`、`-c/--cmake`、`--cmake-only`、`-p/--pristine` 等选项。若只识别 update、不识别 build，先看活动清单是否是 Zephyr 清单、声明文件是否完整、是否禁用了扩展 `commands.allow_extensions`；读取配置未设置而返回非零不等于 false，默认行为以官方说明为准。这里不通过重新安装 SDK 解决扩展发现问题。

依据：[扩展机制](https://docs.zephyrproject.org/latest/develop/west/extensions.html)，原件 `doc/develop/west/extensions.rst`；固定源码 [命令声明](../../zephyr/scripts/west-commands.yml)、[Build 实现](../../zephyr/scripts/west_commands/build.py)。

<a id="west-cmake"></a>

<a id="section-8-5"></a>

## 8.5 把 west build 展开为 CMake 调用

本节仍用官方 `samples/hello_world` 与 `mps2/an386`。该目标是 Arm MPS2 的 Cortex-M4 系统配置，不是 HC32 实板；本例无需连接开发板。需要的主机工具、Python、SDK ARM 工具链与 CMSIS 已由 P003—P005 准备，并通过 P007 首次构建检查。

```mermaid
sequenceDiagram
    autonumber
    actor User as 读者
    participant West as west<br/>Python 进程
    participant CMake as CMake<br/>分次启动
    participant Ninja as Ninja<br/>构建后端
    participant Tools as 编译器等<br/>任务进程
    User->>West: west build
    Note over West: 解析参数<br/>检查缓存
    opt 需要配置
        West->>CMake: cmake -S ...<br/>-B ...
        activate CMake
        Note over CMake: 执行构建脚本<br/>生成 build.ninja
        CMake-->>West: 配置结束状态
        deactivate CMake
    end
    West->>CMake: cmake --build<br/>构建目录
    activate CMake
    CMake->>Ninja: 启动后端
    activate Ninja
    Ninja->>Tools: 执行到期任务
    activate Tools
    Note over Tools: 生成、编译、链接<br/>产物写入构建目录
    Tools-->>Ninja: 任务结束状态
    deactivate Tools
    Ninja-->>CMake: 后端结束状态
    deactivate Ninja
    CMake-->>West: 构建结束状态
    deactivate CMake
    West-->>User: 命令结束与结果
```

**图例**　实线箭头是调用或启动，虚线箭头是结束状态返回，窄竖条表示该次活动区间，注释框说明进程内部动作。

节点底色随阅读器主题变化，不承担额外含义；纵向距离不表示耗时，多个活动条也不表示有多个 CPU。

图示常规构建成功路径，<span style="color:var(--typora-code-color-b54708, #b54708)">配置失败时停止</span>，不进入下方构建。

**按上方时序图的箭头编号阅读**：

* 第 1 步把请求交给 west，
* 第 2 步由 west 调用 CMake 配置，
* 第 3 步返回配置与生成结果；
* 第 4 步才进入 `cmake --build`，
* 第 5、6 步分别调用 Ninja 和编译器等工具，
* 第 7 步由任务进程返回状态，产物已经写入构建目录；
* 第 8—10 步依次经 Ninja、CMake、west 把结束结果交回读者。

参与者列按工具角色归类：CMake 列的两次活动代表分别启动的配置进程和构建入口进程，不是一份常驻进程；“编译器等”合并了可能被多次启动的生成、编译和链接任务。`.cmake` 文件由 CMake 进程内部执行，不各自构成一条进程生命线。

已有构建目录且无需重配时，west 可以跳过图中第 2—3 步，但构建规则仍可能因为登记的输入变化触发重新配置。图中合并了任务的并行细节，未展开后端触发的重配置调用。

<a id="section-8-5-1"></a>

### 8.5.1 先只配置，观察 west 传给 CMake 的参数

这里复用 [P007 §7.5](P007_选择应用与硬件目标并构建.md#85_windows-ucrt64-明确工具和路径边界) 已验证的工具、SDK 和 CMSIS；工作区核对见[本章 §8.2](P008_west工作区与构建入口.md#section-8-2)。

用新的 `west-demo` 目录对照 P007 UCRT64 路线的 `first-ucrt-zip`（显式模块）或 `first-ucrt-west`（工作区发现）。两份缓存独立，应用和板目标相同；继续使用同一 SDK、Python 和配套模块，才能比较构建入口的差异。目录是教程选择的输出位置，由工具创建，不是官方原有文件。

```bash
# UCRT64；已完成 P007 的环境准备，当前工作区已有清单指定的 CMSIS。
cd "$ZEPHYR_BASE"
# -b 给出 mps2/an386，west 将应用交给 -S，-d 交给 -B，-- 后的 -D 转交给 CMake。
# -v 打印实际调用。--no-sysbuild 使用应用入口，--cmake-only 到生成规则即返回。
# CMAKE_EXPORT_COMPILE_COMMANDS=ON 导出 compile_commands.json，可查 main.c 用的编译器和头文件路径。
west -v build --no-sysbuild --cmake-only -b mps2/an386 \
  -d build/learning-tools/west-demo samples/hello_world -- \
  -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
```

![west 单镜像配置，从参数追到构建规则和编译数据库](assets/p008-west-demo.svg)

`-v` 显示 west 发起的 CMake 调用。其中 `-b` 对应 `BOARD`，`-d` 对应构建目录，应用目录对应 CMake 的 `-S`。`--` 后的选项使 CMake 同时生成编译命令清单。SDK 与 Python 沿用 P007 的环境，CMSIS 来自已有工作区。

留意命令行上仍是完整的 `-DBOARD=mps2/an386`。前面执行 `west update` 时，west 读取清单里的项目和版本以同步源码。

现在由 CMake 接手，<span style="color:var(--typora-code-color-175cd3, #175cd3)">Zephyr 的构建脚本会另行启动 Python</span> 读取板目录中的 `board.yml`，核对 MPS2 是否支持 AN386。这是两份用途不同的 YAML 文件。直接从 CMake 发起构建，也会经过同一次板查询。[跟踪板查询与配置符号的生成](P009_Zephyr的CMake输入与依赖发现.md#section-9-1-3)

`--no-sysbuild` 选择单镜像流程，`--cmake-only` 运行配置和生成。终端显示 `Configuring done` 和 `Generating done` 后，可以在 `west-demo` 查到配置记录；下一节再执行编译与链接。

west 还会传 `WEST_PYTHON`、`WEST_TOPDIR`、`WEST_VERSION` 等来源信息，图中列出影响本次工程选择的输入。这些是扩展替读者传入的上下文，不要求初学者手动填写。具体依据是 `Build._run_cmake()` 组织参数，然后调用 `zcmake.run_cmake()`。

<a id="section-8-5-2"></a>

### 8.5.2 构建，以及与直接 CMake 共用目录

先完成[§8.5.1 的配置](P008_west工作区与构建入口.md#section-8-5-1)，再运行下面的构建；不要删除刚生成的 `west-demo`。

```bash
# Windows UCRT64；源码根；上一块 west-demo 已配置、生成成功。
# UCRT64，从含 VERSION 和 samples 的 Zephyr 源码根执行。
source .venv/Scripts/activate
if west build -d build/learning-tools/west-demo; then
  ls -l build/learning-tools/west-demo/zephyr/zephyr.elf
else
  printf '%s\n' '本次构建失败，不把已有 ELF 当成本次成功。'
fi
```

**对应上方构建块的第 4 行 `west build -d ...`**：它使用 west-demo 已保存的板和应用选择，不必重写配置参数。第 5 行 `ls -l` 只在构建成功后检查 ELF；第 6—8 行是失败分支。`Build._run_build()` 调用 `zcmake.run_build()`，后者实际执行 `cmake --build`，再由 CMake 调用 Ninja。固件出现只证明构建完成，不代表烧录与运行成功。

同一份 `west-demo` 也可交给直接 CMake 构建；与上面的 west 命令二选一，勿同时操作同一目录。

```bash
# Windows UCRT64；源码根；west-demo 已成功配置，工具位置没有改变。
# UCRT64，从含 VERSION 和 samples 的 Zephyr 源码根执行。
source .venv/Scripts/activate
# 直接 CMake 复用 west 创建的同一缓存和规则。
cmake --build build/learning-tools/west-demo --parallel 4
```

反向实验使用 [P007 §7.5](P007_选择应用与硬件目标并构建.md#85_windows-ucrt64-明确工具和路径边界) 配置成功的 `first-ucrt-zip`；选 `route=west` 时改用 `first-ucrt-west`。未完成该节可先跳过；目录存在并不代表配置成功。

```bash
# Windows UCRT64；源码根；P007 对应路线已配置成功。
# UCRT64，从含 VERSION 和 samples 的 Zephyr 源码根执行。
source .venv/Scripts/activate
# 反向对照：仅 P007 UCRT64 的 route=zip 已成功配置时执行。
# 如果当时选 route=west，则将末尾目录改为 first-ucrt-west。
west build -d build/learning-tools/first-ucrt-zip
```

**对应两个对照块**：前一块的 `cmake --build` 使用 west-demo，后一块的 `west build -d` 使用 P007 的 first-ucrt-zip。两种入口能共用有效构建目录，因为模型和规则相同；不是各自再保存一套板配置。这里使用 P007 已生成的实际目录，不搬迁早期实验缓存。切换入口也不意味着会自动清除旧 SDK 路径或自动换板；改变应用、板、工具链或生成器时，用新构建目录最清楚。

依据：[Zephyr west 构建说明](https://docs.zephyrproject.org/latest/develop/west/build-flash-debug.html)，原件 `doc/develop/west/build-flash-debug.rst`；固定源码 [build.py（第 668 行）](../../zephyr/scripts/west_commands/build.py) 的 `_run_cmake` / `_run_build`，以及 [zcmake.py（第 82 行）](../../zephyr/scripts/west_commands/zcmake.py) 的 `run_build`。

<a id="west-options"></a>

<a id="section-8-6"></a>

## 8.6 常用方式要分清参数交给谁

至此，同一工程已有两种操作：维护清单中的源码版本，或按现有源码编译应用。以后只改 `main.c` 就构建；清单修订变了才核对并更新相应项目；增加清单外组件则调整模块输入。把动作和对象对应起来，比记住一组固定的命令顺序更适合日常开发。

### 为什么同一条命令有的参数写在两个短横线前，有的写在后面

拿“为 AN386 构建应用并留下编译清单”来看。west 先决定从哪里读应用、在哪里保存结果，再启动 CMake。只有后一层才知道怎样生成编译清单。

| 想改变什么 | west 的入口 | 直接运行 CMake 时对应的入口 |
| --- | --- | --- |
| 应用与构建目录 | 应用位置参数和 `-d` | `-S` 和 `-B`，各选一个目录 |
| 硬件目标 | `-b mps2/an386` | `-DBOARD=mps2/an386` |
| 在这次配置打开编译清单 | `-- -DCMAKE_EXPORT_COMPILE_COMMANDS=ON` | 在配置命令中传同一个 `-D`，省掉分隔符 |

更改最后一项时，复用同一目录并传 `OFF`，或在 `--` 后用 `-UCMAKE_EXPORT_COMPILE_COMMANDS` 撤掉缓存值。下面命令中的 `-c` 让 west 再跑配置，`-t` 则选择已经生成的构建目标。

下面三次调用都用同一个构建目录。若只改过应用源文件，可以直接做第三步。若要保留原实验又更换板或工具链，先在新目录配置。

配置选项放在 `--` 后。需要打开配置菜单时，用 `-t menuconfig` 指定目标。单独用 `-c` 重配后会继续构建，第一条命令加上 `--cmake-only` 才会在生成后停下。慎用 `-p always`，它会清除所选目录的旧构建状态。

```bash
# Windows UCRT64；源码根；west-demo 已配置成功。
# UCRT64，从含 VERSION 和 samples 的 Zephyr 源码根执行。
source .venv/Scripts/activate
# -d 沿用 west-demo 的缓存。-c 强制重配，--cmake-only 在生成规则后返回，保留原构建目录。
west build -d build/learning-tools/west-demo -c --cmake-only
# -t help 让 CMake 请求 Ninja 的 help 目标，列出本目录能构建的目标。
west build -d build/learning-tools/west-demo -t help
# -o=-j4 把 -j4 交给 Ninja，最多同时执行四个任务。
west build -d build/learning-tools/west-demo -o=-j4
```

![同一个 west-demo 目录分别用于重新配置、列出目标和四路并行构建](assets/p008-west-reuse.svg)

不要把 `-DBOARD=...` 当作 `-o` 的值；Ninja 不负责解析 Zephyr 的配置变量。west 命令里的 `--` 用于转交 CMake 配置参数，而 `cmake --build ... --` 后的参数交给构建后端，同样的符号在不同命令层级含义不同。

west 的 `.west/config` 和 CMake 的 `CMakeCache.txt` 也不同：前者保存工作区及扩展选项，后者保存一份构建目录的配置结果。venv 又是第三个对象，只隔离 Python 包。`west config --local build.generator Ninja` 会影响这个工作区后续 west 配置调用；不需要它时用 `west config --local --delete build.generator` 删除该显式项，回到默认选择。这是可选设置的解释，不是要求读者先修改；已有缓存仍不能借此安全改换生成器。

`west zephyr-export` 是 [P007 源码包导出](P007_选择应用与硬件目标并构建.md#zephyr-package-export)的 west 封装：`scripts/west_commands/export.py` 调用 CMake，以 `-P` 执行源码的 `share/zephyr-package/cmake/zephyr_export.cmake`。它依赖当前工作区能加载正确的 Zephyr 扩展；导出脚本本身也可直接运行，适用于没有 west 工作区的 ZIP 路线。SDK 的 `setup.cmd /c` 注册 SDK 自己的包，作用范围见 P004。两种注册都不能下载 CMSIS，也不等于把东西安装进 venv。本例已经显式给出 Zephyr_DIR，无须为了构建再重复注册。

### 8.6.1 按失败发生在哪一层处理

| 现象 | 先查哪里 | 不应当用什么替代 |
| --- | --- | --- |
| bash 找不到 west | P003 的 venv 和安装 | 删 .west |
| already initialized | 8.2 的 topdir 与 manifest 配置 | 无条件重复 init |
| 找不到 build 命令 | 8.4 的扩展声明和活动清单 | 重装 SDK |
| update 下载失败 | 8.3 的 Git、URL、revision、网络日志 | 随意更换依赖版本 |
| 找不到 Zephyr-sdk 包 | P004 SDK 发现、P007 配置日志 | 期待 west build 自动下载 SDK |
| 配置成功后编译错误 | 首个编译/链接失败与有效配置 | 反复执行 west init/update |
| 换板后缓存不一致 | 新 -d 完整配置；P010 解释清理 | 只省略旧 -b 参数 |

flash/debug 属于 Zephyr 扩展，通过所选板与生成的 runner 配置调用具体下载/调试工具；并不是 west 自己实现所有探针协议。本章不执行实板命令，[P03 P008](../P03_zephyr_project_architecture/P008_HC32与外部源码模块接入.md) 再结合目标板和已验证配置讲解。

完成本章后，读者应能指出：west 程序装在哪里；`.west/config` 怎样选中官方清单；CMSIS 落在哪个目录；build 命令从哪个源码文件来；一条 west build 怎样成为 CMake configure/generate 和 build；为什么原来的 SDK 查找错误不会因为换入口自动消失。接着读 [P009 输入与依赖发现](P009_Zephyr的CMake输入与依赖发现.md)，深入工程怎样消费已经准备好的对象。


---

上一章　[第 7 章 · 选择应用与硬件目标并构建](P007_选择应用与硬件目标并构建.md)　·　下一章　[第 9 章 · Zephyr 的 CMake 输入与依赖发现](P009_Zephyr的CMake输入与依赖发现.md)
