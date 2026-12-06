# 不同板目标的构建与配套移植实验命令

从[第 15 章](../../../P015_用同一应用核验不同板目标.md)复现实验时，按所选目标查找对应操作。编写新板与重建芯片模块的命令分别对应 P03 的两份实验，表中的链接指向实际步骤。

| 操作 | 终端 | 所属讲解 | 内容 |
| --- | --- | --- | --- |
| 001 | bash | [先认识已有的 MPS2 与 AN386](../../../P015_用同一应用核验不同板目标.md#section-15-1) | [完整命令](001-bash.txt) |
| 002 | bash | [恢复环境并检查输入](../../../labs/p015/构建AN386基准.md#section-15-2-1) | [完整命令](002-bash.txt) |
| 003 | bash | [恢复环境并检查输入](../../../labs/p015/构建AN386基准.md#section-15-2-1) | [完整命令](003-bash.txt) |
| 004 | bash | [恢复环境并检查输入](../../../labs/p015/构建AN386基准.md#section-15-2-1) | [完整命令](004-bash.txt) |
| 005 | bash | [配置，再执行构建](../../../labs/p015/构建AN386基准.md#section-15-2-2) | [完整命令](005-bash.txt) |
| 006 | bash | [配置，再执行构建](../../../labs/p015/构建AN386基准.md#section-15-2-2) | [完整命令](006-bash.txt) |
| 007 | bash | [替代路线：直接使用独立 ARM 工具链](../../../labs/p015/构建AN386基准.md#section-15-2-3) | [完整命令](007-bash.txt) |
| 008 | bash | [替代路线：直接使用独立 ARM 工具链](../../../labs/p015/构建AN386基准.md#section-15-2-3) | [完整命令](008-bash.txt) |
| 009 | bash | [替代路线：直接使用独立 ARM 工具链](../../../labs/p015/构建AN386基准.md#section-15-2-3) | [完整命令](009-bash.txt) |
| 010 | bash | [确认不是编错了板或模块](../../../P015_用同一应用核验不同板目标.md#section-15-3) | [完整命令](010-bash.txt) |
| 011 | bash | [P03 练习板 · 先登记新板身份](../../../../P03_zephyr_project_architecture/labs/practice-mps2-board.md#section-15-4-1) | [完整命令](011-bash.txt) |
| 012 | bash | [P03 练习板 · 先登记新板身份](../../../../P03_zephyr_project_architecture/labs/practice-mps2-board.md#section-15-4-1) | [完整命令](012-bash.txt) |
| 013 | bash | [P03 练习板 · 加入硬件描述和默认配置](../../../../P03_zephyr_project_architecture/labs/practice-mps2-board.md#section-15-4-2) | [完整命令](013-bash.txt) |
| 014 | bash | [P03 练习板 · 用同一应用验证最小增量](../../../../P03_zephyr_project_architecture/labs/practice-mps2-board.md#section-15-4-3) | [完整命令](014-bash.txt) |
| 015 | bash | [P03 练习板 · 用同一应用验证最小增量](../../../../P03_zephyr_project_architecture/labs/practice-mps2-board.md#section-15-4-3) | [完整命令](015-bash.txt) |
| 016 | bash | [先确认这套 HC32 实现需要的厂商文件](../../../P015_用同一应用核验不同板目标.md#section-15-5-1) | [完整命令](016-bash.txt) |
| 017 | bash | [P03 参考模块 · 登记模块和 SoC 身份](../../../../P03_zephyr_project_architecture/labs/hc32-reference-module.md#section-15-6-1) | [完整命令](017-bash.txt) |
| 018 | bash | [P03 参考模块 · 描述芯片资源，再描述 PCB 连接](../../../../P03_zephyr_project_architecture/labs/hc32-reference-module.md#section-15-6-2) | [完整命令](018-bash.txt) |
| 019 | bash | [P03 参考模块 · 描述芯片资源，再描述 PCB 连接](../../../../P03_zephyr_project_architecture/labs/hc32-reference-module.md#section-15-6-2) | [完整命令](019-bash.txt) |
| 020 | bash | [P03 参考模块 · 接入复位、时钟和链接布局](../../../../P03_zephyr_project_architecture/labs/hc32-reference-module.md#section-15-6-3) | [完整命令](020-bash.txt) |
| 021 | bash | [P03 参考模块 · 把 HAL 能力接成 Zephyr 驱动](../../../../P03_zephyr_project_architecture/labs/hc32-reference-module.md#section-15-6-4) | [完整命令](021-bash.txt) |
| 022 | bash | [P03 参考模块 · 检查工作模块与配套材料是否一致](../../../../P03_zephyr_project_architecture/labs/hc32-reference-module.md#section-15-6-5) | [完整命令](022-bash.txt) |
| 023 | bash | [编译所选 HC32 板的同一个应用](../../../labs/p015/组装并验证HC32支持.md#hc32-build) | [完整命令](023-bash.txt) |
| 024 | bash | [编译所选 HC32 板的同一个应用](../../../labs/p015/组装并验证HC32支持.md#hc32-build) | [完整命令](024-bash.txt) |
| 025 | bash | [本次 HC32 同时生成 ELF、HEX 和 BIN](../../../labs/p015/组装并验证HC32支持.md#hc32-firmware-formats) | [完整命令](025-bash.txt) |
| 026 | bash | [按阶段验收，留下可以解释的结果](../../../P015_用同一应用核验不同板目标.md#section-15-8) | [完整命令](026-bash.txt) |

## 配套完整操作

下列操作保留已验证实验的目录名，按当前正文前提选择；不能批量执行。与上面的逐块命令相比，它们包含创建文件或恢复必要环境的完整过程。

| 操作 | 说明 |
| --- | --- |
| [12.1-01.txt](complete/12.1-01.txt) | 先认识已有的 MPS2 与 AN386 |
| [12.2.1-01.txt](complete/12.2.1-01.txt) | 恢复环境并检查输入 |
| [12.2.1-02.txt](complete/12.2.1-02.txt) | UCRT64；源码根；仅恢复此前手动选择过工具链的终端。 |
| [12.2.1-03.txt](complete/12.2.1-03.txt) | Windows UCRT64；只读检查，不下载、不注册、不编译。 |
| [12.2.2-01.txt](complete/12.2.2-01.txt) | 配置，再执行构建 |
| [12.2.2-02.txt](complete/12.2.2-02.txt) | 配置，再执行构建 |
| [12.2.3-01.txt](complete/12.2.3-01.txt) | Windows UCRT64；源码根；已完成 P003 主机工具/Python 与 P005 CMSIS 下载。 |
| [12.2.3-02.txt](complete/12.2.3-02.txt) | Windows UCRT64；源码根；15.2.3 上一块配置成功后执行。 |
| [12.2.3-03.txt](complete/12.2.3-03.txt) | Windows UCRT64；源码根；15.2.3 已完成配置和构建。 |
| [12.3-01.txt](complete/12.3-01.txt) | 确认不是编错了板或模块 |
| [12.4.1-01.txt](complete/12.4.1-01.txt) | P03 练习板 · 先登记新板身份 |
| [12.4.1-02.txt](complete/12.4.1-02.txt) | P03 练习板 · 先登记新板身份 |
| [12.4.2-01.txt](complete/12.4.2-01.txt) | P03 练习板 · 加入硬件描述和默认配置 |
| [12.4.3-01.txt](complete/12.4.3-01.txt) | P03 练习板 · 用同一应用验证最小增量 |
| [12.4.3-02.txt](complete/12.4.3-02.txt) | P03 练习板 · 用同一应用验证最小增量 |
| [12.5.1-01.txt](complete/12.5.1-01.txt) | Windows UCRT64；仅 HC32 路线；选择已存在的实际模块根，不下载或改名。 |
| [12.6.1-01.txt](complete/12.6.1-01.txt) | P03 参考模块 · 登记模块和 SoC 身份 |
| [12.6.2-01.txt](complete/12.6.2-01.txt) | P03 参考模块 · 描述芯片资源，再描述 PCB 连接 |
| [12.6.2-02.txt](complete/12.6.2-02.txt) | P03 参考模块 · 描述芯片资源，再描述 PCB 连接 |
| [12.6.3-01.txt](complete/12.6.3-01.txt) | P03 参考模块 · 接入复位、时钟和链接布局 |
| [12.6.4-01.txt](complete/12.6.4-01.txt) | P03 参考模块 · 把 HAL 能力接成 Zephyr 驱动 |
| [12.6.5-01.txt](complete/12.6.5-01.txt) | P03 参考模块 · 检查工作模块与配套材料是否一致 |
| [12.7-01.txt](complete/12.7-01.txt) | Windows UCRT64；源码根；已恢复工具链、选好厂商 HAL 并备好适配模块。 |
| [12.7-02.txt](complete/12.7-02.txt) | 编译所选 HC32 板的同一个应用 |
| [12.8-01.txt](complete/12.8-01.txt) | 按阶段验收，留下可以解释的结果 |
| [12.9.5-01.txt](complete/12.9.5-01.txt) | 用工程用户预设长期保存 SDK 选择 |
| [12.9.5-02.txt](complete/12.9.5-02.txt) | 用工程用户预设长期保存 SDK 选择 |
| [12.9.5-03.txt](complete/12.9.5-03.txt) | 用工程用户预设长期保存 SDK 选择 |
| [firmware-formats.txt](complete/firmware-formats.txt) | Windows UCRT64；源码根；HC32 构建已成功。 |
