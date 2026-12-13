<!-- SPDX-License-Identifier: Apache-2.0 -->

# 下游仓怎样使用 west

在标准工作区根运行 `west list -f "{name} {path} {cloned}"`。执行 `west update` 后，第一行的 manifest 是下游 Git 仓库 `hc32-downstream/`。后面三行分别指向 Zephyr、CMSIS_6、华大 HAL 的独立 Git 工作树。每一项应显示 `cloned`。已有紧凑布局使用 `west init -l hc32`，它的 manifest 行显示 `hc32`，其他三项路径相同。[工程清单与两种布局](../source-baseline.md)

| 读哪个文件 | 谁读取 | 读取后发生什么 |
| --- | --- | --- |
| 工作区 `.west/config` | west | 用 `manifest.path` 和可选的 `manifest.file` 定位初始清单。 |
| 下游根 `west.yml` | west | `self.path` 命名新克隆，`self.import` 引入 `hc32/west.yml`。 |
| `hc32/west.yml` | west | 向 Git 提供三个项目的 URL、修订、路径。Zephyr 项目的 `west-commands` 注册了 `west build` 等扩展。 |
| `apps/<应用>/CMakeLists.txt` | CMake | 添加板与 SoC 搜索根，向 `EXTRA_ZEPHYR_MODULES` 加入 `hc32`，调用 `find_package(Zephyr)`。 |
| `hc32/zephyr/module.yml` | Zephyr 的模块发现脚本，由构建系统调用 | 把模块的 CMake、Kconfig 与硬件根交给后续构建步骤。 |

运行 `west build -b uyup_rpi_a/hc32f4a0pitb apps/bringup -d build/bringup` 时，终端位于下游 Git 根；`west update` 可以从同一工作区的任意目录运行。离线 ZIP 使用显式模块路径，命令见[源码基线](../source-baseline.md)。想观察对应的 Git 操作可进入[west 教程](../../learning/P05_west_workspace/大纲.md)。[west 工作区](https://docs.zephyrproject.org/west/latest/workspaces.html) · [Zephyr 模块](https://docs.zephyrproject.org/latest/develop/modules.html)
