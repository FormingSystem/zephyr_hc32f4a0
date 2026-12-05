<!-- SPDX-FileCopyrightText: Copyright The zephyr_hc32f4a0 Contributors -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

# 用 PowerShell 安装 Windows 完整 GNU SDK

这条路线在 Windows PowerShell 中校验、解压和核验完整 GNU 包。包名和发行版本先按[本次实验源码的 SDK_VERSION](../P004_SDK准备与编译器选型.md#section-4-2-1)确定。

<a id="sdk-native-powershell"></a>

## 4.2.5 校验 GNU 归档，解压并核验编译器

本节供只使用 PowerShell 的读者完成同一个 Windows x64 安装。先按 4.2.1 用编辑器读 `SDK_VERSION`、浏览器下载 GNU 归档和 `sha256.sum`，保存到 `G:\zephyr_practice`；无法连接 GitHub 时从联网机器转存这两个文件。目标安装目录应尚不存在。

下面保留完整的命令路线，块内分成“定位 → 校验 → 解压 → 核验”。**希望用鼠标解压时，只执行前两段，摘要一致后按[相同的 7-Zip 鼠标操作](用UCRT64安装Windows版Zephyr_SDK.md#section-4-2-2)解压，再执行末尾核验段**；这些段在同一个 PowerShell 窗口中顺序执行，使用前面定义的变量。若全部用命令，整块复制即可，不再执行 UCRT64 解压或 Minimal 补装。

```powershell
# Windows PowerShell；已下载官方 GNU 归档和同版校验清单。
$ErrorActionPreference = 'Stop'
# 定位：版本、下载文件与安装目标。
$parent = 'G:\zephyr_practice'
$version = (Get-Content -LiteralPath "$parent\zephyr-main\SDK_VERSION" -Raw).Trim()
if ($version -ne '1.0.1') { throw '源码推荐版本已变化；按对应发行重新核对包名与目录' }
$archive = Join-Path $parent ('zephyr-sdk-{0}_windows-x86_64_gnu.7z' -f $version)
$sdkRoot = Join-Path $parent "zephyr-sdk-$version"
if (Test-Path -LiteralPath $sdkRoot) { throw 'SDK 根已存在；先核验已有安装，不覆盖' }
$sevenZip = (Get-Command 7z -ErrorAction Stop).Source
# 校验：文件名必须在同版清单中唯一匹配，SHA256 必须一致。
$fileName = [IO.Path]::GetFileName($archive)
$sumLines = @(Get-Content -LiteralPath "$parent\sha256.sum" |
    Where-Object { $_ -match ('^[0-9a-fA-F]{64}\s+\*?' + [regex]::Escape($fileName) + '$') })
if ($sumLines.Count -ne 1) { throw '清单中必须有唯一的本归档摘要' }
$expected = ($sumLines[0] -split '\s+')[0]
$actual = (Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash
if ($actual -ne $expected) { throw '摘要不匹配；停止解压' }
Write-Host 'SHA256 OK；可以解压'
# 解压：用 7-Zip 界面完成此步时，跳过下面两行。
& $sevenZip x $archive "-o$parent"
if ($LASTEXITCODE -ne 0) { throw 'SDK 解压失败' }
# 核验：命令或鼠标解压完成后，均继续执行。
Get-Content -LiteralPath "$sdkRoot\sdk_version"
Get-Item -LiteralPath "$sdkRoot\cmake\Zephyr-sdkConfig.cmake"
& "$sdkRoot\gnu\arm-zephyr-eabi\bin\arm-zephyr-eabi-gcc.exe" --version
if ($LASTEXITCODE -ne 0) { throw 'ARM 编译器不可运行' }
& "$sdkRoot\gnu\arm-zephyr-eabi\bin\arm-zephyr-eabi-gcc.exe" -dumpmachine
if ($LASTEXITCODE -ne 0) { throw '目标架构查询失败' }
```

校验段中的 `[IO.Path]::GetFileName` 是 .NET 路径接口，只取归档文件名去匹配清单；`Get-FileHash -Algorithm SHA256` 计算实际摘要，二者比较一致才显示 `SHA256 OK`。解压段的 `-o` 指定安装父目录，归档自带 SDK 根目录。

最后应看到 SDK 1.0.1、GCC 14.3.0 与 arm-zephyr-eabi。已有 SDK 时只执行末尾版本、包文件和编译器核验，不重新解压。本教程 P008 直接把这个 SDK 根交给 CMake，因此不要求先写用户注册表；接下来说明该路径由谁读取。

安装核验完成后，[回到第 4 章，把 SDK 根目录交给 CMake](../P004_SDK准备与编译器选型.md#sdk-discovery)。
