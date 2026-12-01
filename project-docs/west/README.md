<!-- SPDX-License-Identifier: Apache-2.0 -->

# 下游仓怎样使用 west

工作区根目录也是下游 Git 根目录。在这里用 `git status` 查看 HC32 代码和教材的改动。清单在这个仓库的 `hc32/` 子目录内，因此 `west list -f "{name} {path} {cloned}"` 会将清单项显示为 `manifest hc32 not-cloned`。用 west 取得的三个上游项目各有自己的 Git 根目录，这三项显示为 `cloned`。直接解压的官方下载包可以用目录中的 `VERSION` 或 `zephyr/module.yml` 核对布局。

同一个工作区里，下游仓和三份依赖各有自己的 Git 历史。west 在每个依赖中维护 `manifest-rev`，其值对应最近一次 `west update` 选定的修订。Zephyr 构建时再读取模块的 `zephyr/module.yml`，把下游硬件定义接入 CMake、Kconfig 和设备树。这两个步骤分别回答“取得哪份源码”和“这份源码怎样参与编译”。[west 工作区说明](https://docs.zephyrproject.org/west/latest/workspaces.html) · [Zephyr 模块说明](https://docs.zephyrproject.org/latest/develop/modules.html)

本仓的 [hc32/west.yml](../../hc32/west.yml) 是工作区清单。它声明三个项目及各自的远程、路径和修订。在仓库根执行 `west init -l hc32`，west 就会在根目录写入 `.west/config`，并到 `hc32/` 读取清单。随后运行 `west update` 取得三份依赖，用 `west list` 核对目录和修订。完整命令、目录布局和离线操作见[从空目录建立工作区](../source-baseline.md)。

west 的 `build`、`flash` 等扩展由清单的 Zephyr 项目注册。下游 [hc32/zephyr/module.yml](../../hc32/zephyr/module.yml) 则让 Zephyr 构建系统找到板、SoC、设备树和驱动。更新依赖前先保存自己在依赖仓内的修改，按下游要求复核 USB 补丁。想逐步观察清单如何变成项目、命令怎样调用 Git，可进入[west 教程](../../learning/west/大纲.md)。
