<!-- SPDX-License-Identifier: Apache-2.0 -->

<a id="84_windows-powershell-使用原生路径"></a>

# PowerShell 首次构建：为 AN386 编译 hello_world

在 Windows PowerShell 中，用原生 CMake 读取[样例的入口文件](../../../../zephyr/samples/hello_world/CMakeLists.txt)，以 `mps2/an386` 为板目标。从 Zephyr 源码根执行，配置和编译共用一个输出目录。

## 选定解释器和模块来源

先准备[项目的 Windows Python](../../P002_环境安装与源码准备_PowerShell.md#section-2-4)、[ARM SDK](../../reference/用PowerShell安装Windows版Zephyr_SDK.md) 和 [CMSIS 模块](../../P005_源码依赖与离线准备.md#53_先核验文件再让配置过程确认发现结果)。命令直接调用项目中的 `python.exe`，新开 PowerShell 也能使用。

完整复制下面的配置块。源码来自归档时，保留 `$route = 'zip'`，两个模块目录会作为一个参数交给 CMake；由 west 管理时，将它改为 `'west'`，先检查工作区和项目路径。工具安装在别处时，同步调整开头的路径。

```powershell
# Windows PowerShell。按 P002 PowerShell 准备源码和 venv，按 P004 安装 SDK，按 P005 核验模块。
$ErrorActionPreference = 'Stop'
if (-not (Test-Path -LiteralPath ./samples/hello_world/CMakeLists.txt)) { throw "请先进入 Zephyr 源码根" }
$route = 'zip'                   # 正确 west 工作区可改为 west
$src = (Get-Location).Path.Replace('\', '/')
$sdk = if ($env:ZEPHYR_SDK_INSTALL_DIR) { $env:ZEPHYR_SDK_INSTALL_DIR } else { "$src/../zephyr-sdk-1.0.1" }
$py = "$src/.venv/Scripts/python.exe"
$build = "$src/build/learning-tools/first-powershell-$route"
$env:ZEPHYR_BASE = $src
$cmake = (Get-Command cmake -CommandType Application).Source
$ninja = (Get-Command ninja -CommandType Application).Source
foreach ($file in @("$src/samples/hello_world/CMakeLists.txt",
                    "$sdk/cmake/Zephyr-sdkConfig.cmake", $py)) {
    if (-not (Test-Path -LiteralPath $file -PathType Leaf)) { throw "缺少 $file" }
}
& "$sdk/gnu/arm-zephyr-eabi/bin/arm-zephyr-eabi-gcc.exe" --version
if ($LASTEXITCODE -ne 0) { throw 'ARM 编译器未就绪' }
& $py -m pip check
if ($LASTEXITCODE -ne 0) { throw 'Python 依赖检查失败' }
& $cmake --version
& $ninja --version
$moduleArgs = @()
if ($route -eq 'zip') {
    $cmsis = (Resolve-Path -LiteralPath '..\modules\hal\cmsis').Path.Replace('\', '/')
    $cmsis6 = (Resolve-Path -LiteralPath '..\modules\hal\cmsis_6').Path.Replace('\', '/')
    if (-not (Test-Path "$cmsis/zephyr/module.yml")) { throw 'CMSIS 入口缺失' }
    if (-not (Test-Path "$cmsis6/CMSIS/Core/Include/core_cm4.h")) { throw 'Core 头缺失' }
    $moduleArgs = @("-DZEPHYR_MODULES=$cmsis;$cmsis6")
} elseif ($route -eq 'west') {
    & $py -m west topdir
    if ($LASTEXITCODE -ne 0) { throw '当前不是有效 west 工作区' }
    & $py -m west list cmsis cmsis_6 -f '{name} {abspath}'
    if ($LASTEXITCODE -ne 0) { throw '清单未解析成功' }
} else {
    throw 'route 只能为 zip 或 west'
}
# -S 选择 hello_world，-B 保存本次缓存，-G Ninja 生成构建规则。BOARD 选择 mps2/an386。
# Zephyr_DIR 指向 ZephyrConfig.cmake 所在目录。PYTHON_EXECUTABLE 和 Python3_EXECUTABLE 都指向项目 venv。
# CMAKE_MAKE_PROGRAM 选择主机 Ninja。ZEPHYR_SDK_INSTALL_DIR 指定 Arm 交叉工具链所在的 SDK。
# route=zip 时把两个 CMSIS 根合为一个 ZEPHYR_MODULES 参数；west 时数组为空，由已有工作区提供项目根。
# CMAKE_EXPORT_COMPILE_COMMANDS=ON 导出 compile_commands.json，可查 main.c 用的编译器和头文件路径。
$configureArgs = @(
    '-S', "$src/samples/hello_world", '-B', $build, '-G', 'Ninja',
    '-DBOARD=mps2/an386',
    "-DZephyr_DIR=$src/share/zephyr-package/cmake",
    "-DPYTHON_EXECUTABLE=$py", "-DPython3_EXECUTABLE=$py",
    "-DCMAKE_MAKE_PROGRAM=$ninja", "-DZEPHYR_SDK_INSTALL_DIR=$sdk",
    '-DCMAKE_EXPORT_COMPILE_COMMANDS=ON'
) + $moduleArgs
& $cmake @configureArgs
if ($LASTEXITCODE -ne 0) { throw '配置失败；不继续构建，先查首个错误' }
```

**配置成功后**，先看 `-B` 指向的目录中有没有 `CMakeCache.txt` 和 `build.ninja`。参数数组保留了模块列表中的分号，关键原生程序之后用 `$LASTEXITCODE` 检查退出码。回查参数时，从代码块的第一行注释起数。

![PowerShell 显式传入两个 CMSIS 根，配置 AN386](../../assets/p007-powershell-zip.svg)

只把 `route` 改成 `west`，模块参数数组就为空。下面从同一条 CMake 命令追到工作区提供的根。两次配置写入不同目录，分别检查 `zephyr_modules.txt` 和 `compile_commands.json`。

![PowerShell 从已有 west 工作区取得项目根并生成规则](../../assets/p007-powershell-west.svg)

## 构建固件并从输出验证选择

下一块再次进入同一源码根。把 `$route` 设为配置时使用的值，`cmake --build` 就会在同一目录调用 Ninja。

```powershell
# Windows PowerShell；上方配置成功；route 与上方保持相同。
if (-not (Test-Path -LiteralPath ./samples/hello_world/CMakeLists.txt)) { throw "请先进入 Zephyr 源码根" }
$route = 'zip'
$build = "build/learning-tools/first-powershell-$route"
cmake --build $build
if ($LASTEXITCODE -ne 0) { throw '编译或链接失败' }
Get-Item -LiteralPath "$build/zephyr/zephyr.elf" -ErrorAction Stop
Select-String -LiteralPath "$build/zephyr/.config" -Pattern '^CONFIG_(SOC_AN386|CPU_CORTEX_M4|UART_CMSDK_APB)=y$'
Select-String -LiteralPath "$build/zephyr/zephyr.dts" -SimpleMatch 'zephyr,console ='
```

| 到构建目录看 | 本例应能确认的结果 |
| --- | --- |
| `zephyr/zephyr.elf` | 编译器和链接器已经为这次配置生成固件。运行效果还要在模拟器或硬件上观察。 |
| `zephyr/.config` | `CONFIG_SOC_AN386=y`、`CONFIG_CPU_CORTEX_M4=y`、`CONFIG_UART_CMSDK_APB=y` 分别对应芯片、内核与串口驱动。 |
| `zephyr/zephyr.dts` | 在 `chosen` 中找到 `zephyr,console`，顺着引用定位控制台设备。 |

[回到第 7 章，用 ELF、设备树和配置核对本次构建](../../P007_选择应用与硬件目标并构建.md#firmware-formats)
