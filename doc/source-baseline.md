<!--
SPDX-FileCopyrightText: Copyright The zephyr_hc32f4a0 Contributors
SPDX-License-Identifier: Apache-2.0
-->

# 下游工作区与固定源码版本

下游 Git 保存应用、板卡、SoC 和驱动。west 工作区把这份 Git 与三个上游项目组合起来。使用远端清单初始化时，`hc32-downstream/` 与官方 `zephyr/` 是并列目录，两者可以分别查询 Git 状态。

## 在线从远端清单建立工作区

在已安装 west 1.5、Git 的终端中，从现有 west 工作区以外的目录执行。PowerShell 和 Bash 使用相同命令。

```shell
west init -m https://github.com/FormingSystem/zephyr_hc32f4a0.git hc32-workspace
cd hc32-workspace
west update
west manifest --validate
west list -f "{name} {path} {revision}"
```

```text
hc32-workspace/                 west topdir
├── .west/config                manifest.path = hc32-downstream
├── hc32-downstream/            本项目的 Git 根目录
│   ├── west.yml                west 入口，self.import 引入 hc32/west.yml
│   ├── apps/                   bringup、usb_console、usb_stdio 应用
│   ├── hc32/
│   │   ├── west.yml            锁定三个上游依赖
│   │   ├── zephyr/module.yml   指定模块 CMake、Kconfig 和硬件搜索根
│   │   ├── boards/             板目标、PCB 接线和 runner
│   │   ├── soc/                芯片型号、启动与链接
│   │   ├── dts/                芯片设备树与绑定
│   │   └── drivers/            下游驱动
│   └── learning/               中文教材
├── zephyr/                     上游内核、工具和构建系统
└── modules/hal/
    ├── cmsis_6/                Arm CMSIS_6
    └── xhsc/                   华大 HAL
```

`west init` 读取仓库根的清单，使用 `self.path` 为下游克隆命名。导入的清单令 `west update` 按同一套修订取得三个项目。`west list` 的 `manifest` 行应显示 `hc32-downstream`，其余三行对应下表。打开下游 Git 根可审查自有改动，`git -C zephyr status --short` 从工作区根检查上游。[west 清单导入](https://docs.zephyrproject.org/west/latest/manifest.html) · [工程清单](../west.yml)

[west 清单](../hc32/west.yml)固定以下修订。Zephyr 版本标记为 4.4.99，完整提交号用来区分版本号相同的不同快照。表中 ZIP 链接均指向官方仓库的指定提交。Python、SDK 和 pyOCD 的版本见[依赖锁](../dependencies.lock.json)。

| 官方下载 | 解压位置，相对于 west 工作区根或离线下游根 | 固定提交 |
| --- | --- | --- |
| [Zephyr ZIP](https://github.com/zephyrproject-rtos/zephyr/archive/f19d03c78ba70a670e3dadc2121523d33984a5c7.zip) | `zephyr/` | `f19d03c78ba70a670e3dadc2121523d33984a5c7` |
| [CMSIS_6 ZIP](https://github.com/zephyrproject-rtos/CMSIS_6/archive/b2dfbe1a20bbd49c2d2c605073799671074bbb30.zip) | `modules/hal/cmsis_6/` | `b2dfbe1a20bbd49c2d2c605073799671074bbb30` |
| [华大 HAL ZIP](https://github.com/zephyrproject-rtos/hal_xhsc/archive/a84e04900616f68097d80cda2e89eaa8af3afadd.zip) | `modules/hal/xhsc/` | `a84e04900616f68097d80cda2e89eaa8af3afadd` |

## 放入官方下载包

在工程存放目录执行以下命令。已经克隆本仓库的读者直接进入仓库根目录。

```shell
git clone https://github.com/FormingSystem/zephyr_hc32f4a0.git
cd zephyr_hc32f4a0
```

新克隆中，三个上游目录会在准备依赖时建立。在文件管理器中解压表中的三个 ZIP。以 Zephyr 为例，GitHub 归档最外层是 `zephyr-f19d03…/`。把**包含 `VERSION` 的这一层目录**命名为 `zephyr`，放在本仓库根下。若已经建好空的 `zephyr/`，把这一层的全部内容放进去。两个 HAL 也按表中路径放置，让各自的 `zephyr/module.yml` 位于模块根之下。已有源码的目录先核对版本和本地修改，避免覆盖。

从工程根目录验证解压层级。PowerShell 和 Bash 均可执行：

```shell
python -c "from pathlib import Path; files = ['zephyr/VERSION', 'zephyr/CMakeLists.txt', 'modules/hal/cmsis_6/zephyr/module.yml', 'modules/hal/xhsc/zephyr/module.yml', 'hc32/zephyr/module.yml']; print(*(str(Path(p).is_file()) + '  ' + p for p in files), sep='\n')"
```

五项都应为 `True`。其中 `zephyr/VERSION` 检查官方源码的位置，`hc32/zephyr/module.yml` 检查本项目的 HC32 模块入口。离线机器可以直接接收这三个 ZIP，解压后直接配置工程。

<a id="reading-source-links"></a>

## 让教材直接打开本机的 Zephyr 源码

P01—P03 的源码链接从下游仓库根的 `zephyr/` 查找文件。例如 P03 的「应用的 CMakeLists.txt」打开 [hello_world/CMakeLists.txt](../zephyr/samples/hello_world/CMakeLists.txt)。如果你把官方下载包解压在本仓，只要 `zephyr/VERSION` 位于这一层，就可以直接在本地阅读器里点开。

如果你用上方的 west 清单建立了工作区，实际源码在下游仓库旁边。可以在下游目录建立指向那份源码的目录链接。两种终端选一种执行；示例同时接入 `zephyr/` 和 `modules/hal/`，这样教材中的 CMSIS 与厂商代码也能点开。已有对应目录时直接复用。

**Windows PowerShell**，从工作区根进入下游仓库：

```powershell
cd hc32-downstream
if ((Test-Path -LiteralPath ../zephyr/VERSION) -and !(Test-Path -LiteralPath zephyr)) {
    New-Item -ItemType Junction -Path zephyr -Target (Resolve-Path ../zephyr).Path
}
if ((Test-Path -LiteralPath ../modules/hal/cmsis_6) -and !(Test-Path -LiteralPath modules/hal)) {
    New-Item -ItemType Directory -Path modules -Force | Out-Null
    New-Item -ItemType Junction -Path modules/hal -Target (Resolve-Path ../modules/hal).Path
}
Get-Item zephyr/samples/hello_world/CMakeLists.txt
```

**Linux 或 macOS Bash**，从工作区根进入下游仓库：

```bash
cd hc32-downstream
if [ -f ../zephyr/VERSION ] && [ ! -e zephyr ] && [ ! -L zephyr ]; then
    ln -s ../zephyr zephyr
fi
if [ -d ../modules/hal/cmsis_6 ] && [ ! -e modules/hal ] && [ ! -L modules/hal ]; then
    mkdir -p modules
    ln -s ../../modules/hal modules/hal
fi
ls zephyr/samples/hello_world/CMakeLists.txt
```

两个路径指向同一份文件，源码仍由 west 管理，下游 Git 忽略这个阅读入口。对照历史实验时，先看章节注明的修订；本机版本有差异时，可用正文保留的固定修订链接核对当时的实现。

## 在已有下游克隆中使用 west

已经采用 `仓库根/zephyr` 与 `仓库根/modules/hal` 的工作目录可以保留这个布局。在一个新克隆的下游 Git 根执行 `west init -l hc32`，接着执行 `west update`。此时 `west topdir` 是下游 Git 根，`west manifest --path` 指向 `hc32/west.yml`，应用仍位于 `apps/`。已存在下载文件的目录请使用上节的离线路线。处于另一个 west 工作区之内、需要独立管理的旧布局，可从本工程根运行 `python scripts/configure_west.py`。

## 从已有工作区制作离线包

在已经用 west 取得三个固定提交的电脑上，从 `west topdir` 显示的工作区根执行以下命令。输出的三份归档已带上目标目录前缀。

```shell
git -c core.autocrlf=false -C zephyr archive --format=tar.gz --prefix=zephyr/ -o ../zephyr-src.tar.gz f19d03c78ba70a670e3dadc2121523d33984a5c7
git -c core.autocrlf=false -C modules/hal/cmsis_6 archive --format=tar.gz --prefix=modules/hal/cmsis_6/ -o ../../../cmsis6-src.tar.gz b2dfbe1a20bbd49c2d2c605073799671074bbb30
git -c core.autocrlf=false -C modules/hal/xhsc archive --format=tar.gz --prefix=modules/hal/xhsc/ -o ../../../xhsc-src.tar.gz a84e04900616f68097d80cda2e89eaa8af3afadd
```

临时关闭自动换行转换可使归档的文本字节与 Git 中记录的一致。归档遵循上游的 `export-ignore` 规则，省略 Git 管理文件。离线交付时记录三份归档的 SHA-256，并在接收端核对。把归档放到新克隆的下游仓库根目录后执行：

```shell
tar -xf zephyr-src.tar.gz
tar -xf cmsis6-src.tar.gz
tar -xf xhsc-src.tar.gz
```

## 在原版上游构建 HC32

完成[主机环境准备](environment.md)后，在下游 Git 根运行。假设已经激活工程 Python 环境、选好 SDK。

```shell
west build -b uyup_rpi_a/hc32f4a0pitb apps/bringup -d build/bringup
west build -b uyup_rpi_a/hc32f4a0pitb apps/usb_stdio -d build/usb_stdio
```

两个目录应各自产生 `zephyr/zephyr.elf`。`apps/*/CMakeLists.txt` 在加载 Zephyr 前添加硬件搜索根和 `hc32` 模块，模块声明把设备树根、Kconfig 配置和驱动加入同一份构建。USB 平台钩子由模块编入上游 DWC2 的翻译单元。[USB 驱动接入](../hc32/drivers/README.md#usb-dwc2)

离线解压时，工程入口显式将官方 Zephyr 包、HC32 模块和两个 HAL 交给 CMake。仍在下游 Git 根执行。

```shell
python scripts/project_env.py doctor
python scripts/project_env.py build
```

Git 工作树可以用 `git rev-parse HEAD` 核对修订。官方 ZIP 没有提交元数据，请保留下载地址与归档哈希。教材中使用其他目标的实验以该章指定的源码版本为准。
