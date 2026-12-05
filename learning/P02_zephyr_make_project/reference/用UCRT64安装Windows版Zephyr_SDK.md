<!-- SPDX-FileCopyrightText: Copyright The zephyr_hc32f4a0 Contributors -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

# 用 UCRT64 安装 Windows 版 Zephyr SDK

按[源码版本和主机架构选包](../P004_SDK准备与编译器选型.md#section-4-2-1)，将所选归档与同版校验清单放到下载目录。完整 GNU 包完成校验、解压后可直接核验编译器；Minimal 还需补装 ARM 组件。普通命令在 UCRT64 运行，调用 Windows 安装脚本的位置会提示切换 PowerShell。

<a id="section-4-2-2"></a>

## 4.2.2 校验后用 7-Zip 解压所选 SDK 包

前提：P003 的 7-Zip 已可用；归档与 `sha256.sum` 来自同一发行，已放在 `G:\zephyr_practice`。如果其中已经有 `zephyr-sdk-1.0.1`，先去 4.2.4 核验已有安装，不覆盖合并。

**先校验，再用鼠标解压。** `sha256.sum` 保存每个附件的 SHA256（SHA-256，256 位安全散列算法）摘要；`sha256sum --check` 计算本地文件摘要并与清单比较。下列命令在 UCRT64 执行。`archive` 是本块临时变量，完整 GNU 路线保持原值；Minimal 路线只把这一行的文件名改为 `zephyr-sdk-1.0.1_windows-x86_64_minimal.7z`。

```bash
# Windows UCRT64；下载目录；只校验，随后用 7-Zip 界面解压。
cd /g/zephyr_practice
archive=zephyr-sdk-1.0.1_windows-x86_64_gnu.7z
grep -F " $archive" sha256.sum | sha256sum --check
```

**看到所选文件名和 `OK` 才继续。** 没有匹配项、报 `FAILED` 或找不到文件时，重新核对下载版本、文件名与完整性，不能跳过校验。原生 PowerShell 的校验写法在 4.2.5。

1. 在资源管理器打开 `G:\zephyr_practice`，右键所选 `.7z` 文件，选择 **7-Zip → 提取文件…（Extract files…）**；Windows 11 可能要先点“显示更多选项”。也可启动 7-Zip 文件管理器，选中归档后点“提取”。
2. 将“解压到”填写为 **`G:\zephyr_practice\`**。归档内部已经有 `zephyr-sdk-1.0.1` 目录，不必再人为加一层压缩包名称。确认目标安装目录不存在，再开始解压。
3. 等待完成后打开生成的 `zephyr-sdk-1.0.1`。应直接看到 `sdk_version`、`cmake` 和 `setup.cmd`。下图给出了要找的这一层；图中选中的脚本稍后再决定是否运行。

![资源管理器中的 SDK 根：cmake、sdk_version 与 setup.cmd 位于同一层](../assets/p003-sdk-saved-17-2.png)

**对着图找 `sdk_version` 和 `setup.cmd`，而不是只认文件夹名字。** 图中是已有 GNU 内容的 SDK，因此还有 `gnu`；Minimal 刚解压时尚没有可用的 `gnu/arm-zephyr-eabi`。若使用“解压到同名文件夹”多包了一层，真正 SDK 根仍是直接包含这些文件的内层。本文统一用单层路径 `G:\zephyr_practice\zephyr-sdk-1.0.1`；旧截图中的较长外层目录不是必须建立的目录。

**命令替代：校验和解压连续完成。** 还未用界面解压时，可以改用下列对应的一块命令；已经完成鼠标操作就跳过。`&&` 表示上一项成功才继续；7-Zip 的 `-o` 指定解压目录。`test ! -e` 要求目标安装目录尚不存在，防止误覆盖已有 SDK。

**① 完整 GNU 路线：**

```bash
# Windows UCRT64；下载目录；已取得 GNU 包与同版 sha256.sum。
cd /g/zephyr_practice
# 必须输出 OK；失败就停止，不解压。
grep -F ' zephyr-sdk-1.0.1_windows-x86_64_gnu.7z' sha256.sum |
  sha256sum --check &&
  test ! -e zephyr-sdk-1.0.1 &&
  7z x zephyr-sdk-1.0.1_windows-x86_64_gnu.7z "-o$(cygpath -m "$PWD")"
```

解压后在 UCRT64 中应得到 `/g/zephyr_practice/zephyr-sdk-1.0.1`。已有 `gnu/arm-zephyr-eabi`，直接到 [4.2.4](#section-4-2-4) 核验，不再补装。

**② Minimal 路线：**

```bash
# Windows UCRT64；下载目录；选择 Minimal 才执行。
cd /g/zephyr_practice
# 必须输出 OK；失败就停止，不解压。
grep -F ' zephyr-sdk-1.0.1_windows-x86_64_minimal.7z' sha256.sum |
  sha256sum --check &&
  test ! -e zephyr-sdk-1.0.1 &&
  7z x zephyr-sdk-1.0.1_windows-x86_64_minimal.7z "-o$(cygpath -m "$PWD")"
```

解压后 SDK 根已经有 `sdk_version`、`setup.cmd`、`cmake`。下一节补装 ARM。资源管理器“解压到同名文件夹”可能多包一层目录：SDK 根始终是直接含 `sdk_version` 的内层，后续所有路径应填写那一层。本期命令把归档解压到父目录，使用上面的单层安装路径。

下载失败时，先确认能打开对应 Release 和附件；SDK 附件由 GitHub Releases 提供，修改 pip 或 pacman 镜像不会改变该通道。校验失败就重新核对发行版和文件完整性，不跳过摘要继续安装。

<a id="install-arm"></a>

## 4.2.3 Minimal 补 ARM：在线或已有归档二选一

完整 GNU 包的读者跳到 4.2.4；只有 Minimal 还缺 ARM。补装可选：双击脚本交互下载、用命令精确下载 ARM，或者用已经下载的组件归档手动解压。三种方法取得同一个 `gnu/arm-zephyr-eabi`，选一种即可。

**方式一：在资源管理器双击 `setup.cmd`，按提示补装。** 回到上图的 SDK 根，双击选中的 `setup.cmd`。它打开的是 Windows 命令窗口，由脚本依次提问，不是图形安装向导；每个问题按 Y 或 N 作答。CMake、7-Zip 必须已经能被 Windows 的 PATH 找到。若窗口一闪而过，用本节后面的 PowerShell 方式运行，才能保留错误输出。

先看下面的完整 GNU 安装现场，认识提问的格式和结果区域，再按表中的 **Minimal 列** 操作。完整 GNU 已含所有目标，因此这张图没有逐目标提问；Minimal 会多问是否安装所有目标，以及分别安装哪些目标。

![双击 setup.cmd 后的交互窗口：上半部是安装选择，下半部是 host tools 与注册结果](../assets/p003-sdk-saved-17-1.png)

| 窗口问题 | Minimal 只补 ARM 时怎样回答 | 已有完整 GNU 时怎样回答 |
| --- | --- | --- |
| Install GNU toolchain | **Y**，需要 GNU 工具链 | **N**，已有工具链，无须补装 |
| Install GNU toolchains for all targets | **N**，只选当前需要的目标 | 完整安装时通常不出现 |
| Install '某目标' GNU toolchain | `arm-zephyr-eabi` 回答 **Y**，其他目标回答 **N** | 不需要逐目标选择 |
| Install LLVM toolchain | **N**，本系列使用 GNU | **N** |
| Install host tools | **N**；SDK 1.0.1 的 Windows 脚本该分支只报告跳过 | **N** |
| Register Zephyr SDK CMake package | 希望当前用户自动发现选 **Y**；按本文显式传路径选 **N** | 同左；这是可选注册，详见 4.3.2 |

**图中的 Y / N / Y / Y 是那次操作的答案，不是每次安装的固定答案。** 特别看 `SKIPPED: Windows host tools are not available yet.`：它说明本版 Windows 的 host tools 安装分支没有执行实际安装，不能据此认为 QEMU 等工具已经装好。再看 `Registering ...` 和 `has been added ...`：它们说明脚本写入了当前用户的 CMake 包记录，并非编译了应用。本文显式路径路线最后一问选 N，输出中也就没有这段注册结果。

Minimal 选择 ARM 后，应看到该目标的下载、解压过程，最终出现 `All done.`。出现下载或解压错误时先停止；若留下不完整的 ARM 目录，不要以为重跑会自动修好：脚本会跳过已有目标目录。确认它是本次失败产生的目录后，在资源管理器移到单独备份位置，再重新补装；不要移动其他可用工具链。

**方式二：用命令只补 ARM，减少交互选择。** 从开始菜单打开 **Windows PowerShell**，执行下面一块。`Set-Location` 重新进入 SDK 根，`/t arm-zephyr-eabi` 指定目标；脚本读取 `sdk_version` 组织同版下载地址，安装到 `gnu/arm-zephyr-eabi`。本块没有 `/c`，因此不会注册 CMake 包。

```powershell
# Windows PowerShell；Minimal 已解压，且尚未安装 ARM 工具链。
Set-Location -LiteralPath 'G:\zephyr_practice\zephyr-sdk-1.0.1'
Get-Command cmake, 7z -ErrorAction Stop
if (Test-Path '.\gnu\arm-zephyr-eabi') {
    throw '已有 ARM 目录，请先核验，不重复安装'
}
.\setup.cmd /t arm-zephyr-eabi
if ($LASTEXITCODE -ne 0) { throw '安装失败，检查下载输出' }
```

如果 `Get-Command` 或 setup 报 7z 不存在，先重开终端让安装后的 PATH 生效；仍不可用再返回 P003。不要在 UCRT64 Bash 中输入 `.\setup.cmd`：这是 Windows 脚本调用写法。查看帮助使用 PowerShell 的 `.\setup.cmd /?`；本版会先检查 CMake 和 7z，帮助退出码为 1 不代表下载失败。

![已有 GNU SDK 执行 ARM 安装命令后直接结束：All done 不等于发生了下载](../assets/p003-sdk-saved-21-1.png)

**这张图展示的是“已有目标”的结果。** 命令后没有 `Installing 'arm-zephyr-eabi' GNU toolchain ...` 与下载过程，直接出现 `All done.`。目录已存在时脚本会跳过，所以不能把这张图作为 Minimal 首次补装成功的证据。无论用哪种方法，都继续到 4.2.4 检查实际文件并运行编译器。

<details>
<summary>想核对 setup 参数时：查看帮助截图及其对应命令</summary>

在 PowerShell 进入 `G:\zephyr_practice\zephyr-sdk-1.0.1`，输入 `.\setup.cmd /?`。下图顶部列出 `/t`、`/l`、`/h`、`/c` 的职责，下半部列出可安装目标；本章只使用其中的 `arm-zephyr-eabi`。截图用 `?` 触发帮助，当前正文统一使用 `/?`。

![setup 帮助：t 指定 GNU 目标，l 安装 LLVM，h 处理主机工具，c 注册 CMake 包](../assets/p003-sdk-saved-20-1.png)

</details>

**方式三：已有同版 ARM 组件包，用 7-Zip 手动补入。** 先在 UCRT64 校验该组件；这一步仅检查下载内容，尚不解压：

```bash
# Windows UCRT64；下载目录；仅校验准备手动补装的 ARM 组件。
cd /g/zephyr_practice
grep -F ' toolchain_gnu_windows-x86_64_arm-zephyr-eabi.7z' sha256.sum |
  sha256sum --check
```

输出 `OK` 后，在 7-Zip 中打开组件归档，确认最外层是 **`arm-zephyr-eabi`**。点击“提取”，把目标设为 **`G:\zephyr_practice\zephyr-sdk-1.0.1\gnu\`**，不要设成 `...\gnu\arm-zephyr-eabi\`，否则会多套一层。`gnu` 不存在时可以在已确认的 SDK 根内新建此文件夹。解压结束后进入 `gnu\arm-zephyr-eabi\bin`，应找到 `arm-zephyr-eabi-gcc.exe`。整套目录一起保留，不能只拖出一个 GCC 程序。

若希望校验、检查已有安装、解压连续完成，可用以下命令 **替代** 上述鼠标操作：

```bash
# Windows UCRT64；Minimal 已解压；ARM 包来自同版 Release。
cd /g/zephyr_practice
# 摘要须输出 OK；归档从 arm-zephyr-eabi/ 开始。
grep -F ' toolchain_gnu_windows-x86_64_arm-zephyr-eabi.7z' sha256.sum |
  sha256sum --check &&
  test -f zephyr-sdk-1.0.1/cmake/Zephyr-sdkConfig.cmake &&
  test ! -e zephyr-sdk-1.0.1/gnu/arm-zephyr-eabi &&
  7z x toolchain_gnu_windows-x86_64_arm-zephyr-eabi.7z \
    "-o$(cygpath -m "$PWD/zephyr-sdk-1.0.1/gnu")"
```

任一检查失败就停止：先核对 Minimal 的 CMake 文件是否存在、是否已有 ARM 目录，以及下载的工具链是否来自同一 Release。最终应有 `zephyr-sdk-1.0.1/gnu/arm-zephyr-eabi/bin/arm-zephyr-eabi-gcc.exe`。要保留整套工具链的目标库与头文件，不能只复制一个 GCC 可执行文件。**组装完成不要求注册；下一节先核验文件，再在 4.3 选择发现方式。**

依据：[SDK 1.0.1 的 Windows setup 源码](https://github.com/zephyrproject-rtos/sdk-ng/blob/v1.0.1/scripts/template_setup_win)，对应本机 SDK 的官方 `setup.cmd`：`/t` 参数与 `process` 分支。

<a id="section-4-2-4"></a>

## 4.2.4 核验安装结果

先用资源管理器核对文件落点，再用命令确认程序能运行。打开 `G:\zephyr_practice\zephyr-sdk-1.0.1`，按顺序检查：

| 打开哪里 | 应看见什么 | 缺少时回到哪一步 |
| --- | --- | --- |
| SDK 根，用文本编辑器打开 `sdk_version` | `1.0.1` | 检查下载版本与 SDK 根层级 |
| SDK 根下的 `cmake` | `Zephyr-sdkConfig.cmake` | 检查是否误把独立 ARM 组件当作 SDK |
| SDK 根下的 `gnu\arm-zephyr-eabi\bin` | `arm-zephyr-eabi-gcc.exe` 及其他工具 | 完整 GNU 检查解压；Minimal 检查补装与多套目录 |

**不要双击 GCC 来判断安装是否成功**：它是命令行程序，无参数时窗口可能立即关闭。回到 UCRT64 执行下面的只读查询，才能稳定看到返回信息：

```bash
# Windows UCRT64；GNU 或 Minimal + ARM 均用相同目录核验。
cd /g/zephyr_practice/zephyr-sdk-1.0.1
cat sdk_version
ls cmake/Zephyr-sdkConfig.cmake
./gnu/arm-zephyr-eabi/bin/arm-zephyr-eabi-gcc.exe --version
./gnu/arm-zephyr-eabi/bin/arm-zephyr-eabi-gcc.exe -dumpmachine
```

预期分别是 `1.0.1`、存在的包配置文件、包含 `14.3.0` 的 GCC 版本输出，以及 `arm-zephyr-eabi`。文件不存在先查解压层级和补装结果。这里验证的是安装可用；只有后续配置具体应用后，才能证明那个构建选中了这套工具。

安装核验完成后，[回到第 4 章，把 SDK 根目录交给 CMake](../P004_SDK准备与编译器选型.md#sdk-discovery)。
