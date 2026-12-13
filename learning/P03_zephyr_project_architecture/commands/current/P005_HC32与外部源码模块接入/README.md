# P005_HC32与外部源码模块接入：当前命令索引

命令逐块对应[章节与配套实验](../../../P005_HC32与外部源码模块接入.md)。先读正文前提，只执行所选环境与路线，不批量执行本目录。

| 操作 | 终端 | 所属讲解 | 内容 |
| --- | --- | --- | --- |
| 固定快照 | bash | [5.2.2 核对上游版本](../../../labs/核对厂商仓库与上游清单.md#hal-origin) | [完整命令](upstream-manifest.txt) |
| 001 | bash | [5.3_获取并核验持续使用的 HAL 源码](../../../labs/p014/核验厂商HAL.md#section-4-3) | [完整命令](001-bash.txt) |
| 清单内获取 | bash | [仅有清单项、尚未检出](../../../labs/p014/核验厂商HAL.md#section-4-3) | [完整命令](complete/west-update-hal.txt) |
| 002 | bash | [5.3_获取并核验持续使用的 HAL 源码](../../../labs/p014/核验厂商HAL.md#section-4-3) | [完整命令](002-bash.txt) |
| 003 | bash | [5.3_获取并核验持续使用的 HAL 源码](../../../labs/p014/核验厂商HAL.md#section-4-3) | [完整命令](003-bash.txt) |
| 004 | bash | [5.3_获取并核验持续使用的 HAL 源码](../../../labs/p014/核验厂商HAL.md#section-4-3) | [完整命令](004-bash.txt) |
| 005 | bash | [5.3.1_已有目录优先的获取分支](../../../labs/p014/核验厂商HAL.md#section-4-3-1) | [完整命令](005-bash.txt) |
| 006 | bash | [5.5.5_先验证默认发现，再按目标检查额外模块](../../../labs/p014/检查模块发现.md#section-4-5-5) | [完整命令](006-bash.txt) |
| 007 | bash | [5.5.5_先验证默认发现，再按目标检查额外模块](../../../labs/p014/检查模块发现.md#section-4-5-5) | [完整命令](007-bash.txt) |
| 新模块 | bash | [厂商库与外置规则](../../../labs/p014/厂商模块接入实验.md#vendor-configure) | [完整命令](vendor-probe.txt) |
| 008 | bash | [5.6.1_复制适配模块并接入硬件搜索根](../../../labs/核对HC32适配驱动与厂商源码.md#section-4-6-1) | [完整命令](008-bash.txt) |
| 009 | bash | [5.6.3_为这块板选择 hello_world 并配置构建](../../../labs/p014/构建HC32问候程序.md#section-4-6-4) | [完整命令](009-bash.txt) |
| 010 | bash | [5.6.3_为这块板选择 hello_world 并配置构建](../../../labs/p014/构建HC32问候程序.md#section-4-6-4) | [完整命令](010-bash.txt) |
| 011 | bash | [5.6.3_为这块板选择 hello_world 并配置构建](../../../labs/p014/构建HC32问候程序.md#section-4-6-4) | [完整命令](011-bash.txt) |

## 配套完整操作

下面按用途列出相同的操作。先在 003 选择实际 HAL 根，再在同一窗口核对版本并执行发现与构建。

| 操作 | 说明 |
| --- | --- |
| [build-hc32-cmake.txt](complete/build-hc32-cmake.txt) | P005 5.6.3：相同 HC32 输入的直接 CMake 构建 |
| [build-hc32-manual-modules.txt](complete/build-hc32-manual-modules.txt) | P005 5.6.3：HC32 显式 CMSIS、HAL 与适配模块列表 |
| [build-hc32-west.txt](complete/build-hc32-west.txt) | P005 5.6.3：HC32 全部前提就绪后用 west 构建 |
| [check-hal-files.txt](complete/check-hal-files.txt) | P005 5.3：选择已有 HAL 根并核对模块入口及器件文件 |
| [copy-hc32-port.txt](complete/copy-hc32-port.txt) | P005 5.6.1：复制教材适配为工作副本，不覆盖现有目录 |
| [discover-default-modules.txt](complete/discover-default-modules.txt) | P005 5.5.5：读取默认 west 项目的模块发现结果 |
| [discover-extra-hal.txt](complete/discover-extra-hal.txt) | P005 5.5.5：在已核验 HAL 后检查额外模块发现 |
| [download-hal-fixed.txt](complete/download-hal-fixed.txt) | P005 5.3：没有可复用 HAL 时下载固定修订 |
| [fetch-hal-if-missing.txt](complete/fetch-hal-if-missing.txt) | P005 5.3.1：检查两个常用目录后才下载 HAL 的分支 |
| [query-hal-project.txt](complete/query-hal-project.txt) | P005 5.3：只读确认当前清单是否声明 hal_xhsc |
| [verify-hal-revision.txt](complete/verify-hal-revision.txt) | P005 5.3：选择实际 HAL 根并核对 Git 或原归档版本依据 |
