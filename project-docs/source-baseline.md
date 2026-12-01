<!--
SPDX-FileCopyrightText: Copyright The zephyr_hc32f4a0 Contributors
SPDX-License-Identifier: Apache-2.0
-->

# 下游工作区与固定源码版本

克隆本仓库后，打开的 `zephyr_hc32f4a0/` 就是工作区根目录。官方 Zephyr 源码放在根下的 `zephyr/`，两个上游模块放在 `modules/hal/`。我们维护的板卡、SoC、驱动和模块声明都放在 `hc32/`。Git 记录下游代码、示例、教材、版本清单和补丁；每位开发者在自己的电脑上准备三份上游源码。

```text
zephyr_hc32f4a0/                 项目根目录
├── zephyr/                      官方 Zephyr 源码目录
│   ├── VERSION
│   ├── CMakeLists.txt
│   └── kernel/
├── modules/hal/
│   ├── cmsis_6/                 Arm CMSIS_6
│   └── xhsc/                    华大 HAL
├── hc32/                        本项目的 HC32 模块
│   ├── west.yml                 三个上游项目及其固定提交
│   ├── zephyr/module.yml        本模块交给 Zephyr 构建系统的声明
│   ├── hardware/                板卡、SoC 和设备树
│   └── drivers/                 HC32 驱动
├── samples/                     下游应用
├── patches/                     下游需要的上游补丁
└── learning/                    中文教材
```

[west 清单](../hc32/west.yml)固定以下修订。Zephyr 版本标记为 4.4.99，完整提交号用来区分版本号相同的不同快照。表中 ZIP 链接均指向官方仓库的指定提交。Python、SDK 和 pyOCD 的版本见[依赖锁](../dependencies.lock.json)。

| 官方下载 | 解压位置，相对于本仓库根 | 固定提交 |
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

五项都应为 `True`。其中 `zephyr/VERSION` 检查官方源码的位置，`hc32/zephyr/module.yml` 检查本项目的 HC32 模块入口。离线机器可以直接接收这三个 ZIP，按以上步骤解压后继续应用补丁。

## 使用 west 获取同一组源码

已安装 Git、Python 和 west 1.5 且采用在线工作区时，在刚克隆的项目根目录执行。west 将为三个依赖分别建立 Git 工作树。

```shell
west init -l hc32
west update
west topdir
west list -f "{name} {path} {revision}"
```

`west topdir` 应输出当前仓库根，依赖路径应与上表一致。已经配置好的工作区可直接执行 `west update`。若仓库所在的父目录也由 west 管理，在本项目根运行 `python scripts/configure_west.py` 建立本项目的 `.west/config`，再执行 `west update`。对已经放入官方解压包的目录，直接使用上一节的离线路线。

## 从已有工作区制作离线包

在已经用 west 取得三个固定提交的电脑上，从本仓库根执行以下命令。输出的三份归档已带上目标目录前缀。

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

## 应用 HC32 补丁并构建

项目使用上游 DWC2 USB 驱动。仓库里的补丁在该驱动加入三行条件包含，使它在选中 HC32 USB 控制器时加载我们放在 `hc32/drivers/` 的实现。取得干净的上游代码后，从**本仓库根目录**执行第一条检查，成功后再执行第二条。两条命令都适用于官方解压包和 west 下载的工作树。

```shell
git apply --directory=zephyr --check patches/zephyr/0001-udc-dwc2-hc32f4a0.patch
git apply --directory=zephyr patches/zephyr/0001-udc-dwc2-hc32f4a0.patch
```

完成[主机环境准备](environment.md)后仍在仓库根执行。工程脚本选取 `zephyr/` 提供的构建系统、`hc32/` 提供的硬件和两个 HAL；产物在 `build/bringup/zephyr/`。补丁的对应源码与反向检查见[USB 驱动接入](../patches/README.md)。

```shell
python scripts/project_env.py doctor
python scripts/project_env.py build
```

工程的三份固定依赖服务于 HC32 固件构建。复现教材实验时，使用各章注明的板目标与修订。
