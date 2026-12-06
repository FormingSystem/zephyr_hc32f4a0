<!-- SPDX-License-Identifier: Apache-2.0 -->

<a id="84_windows-powershell-使用原生路径"></a>

# 在 PowerShell 中为 MPS2/AN386 构建 hello_world

在 Windows PowerShell 中把同一个应用与板目标交给原生 CMake。用项目 Python、Windows SDK 和本地 CMSIS 配置，然后在同一输出目录构建并核对芯片与控制台。

执行前可回看[PowerShell 环境恢复](../../P002_环境安装与源码准备_PowerShell.md#section-2-4)与[P005 §5.3 的模块核验](../../P005_源码依赖与离线准备.md#53_先核验文件再让配置过程确认发现结果)；Windows SDK 的安装检查见 [PowerShell 核验完整 GNU SDK](../../reference/用PowerShell安装Windows版Zephyr_SDK.md)。

## 设置原生路径并配置应用

本节用 PowerShell 准备章的 Windows 工具，直接调用项目解释器；不依赖激活脚本的执行策略，也不使用 source、export 或 cygpath。

```powershell
# Windows PowerShell。按 P002 PowerShell 准备源码和 venv，按 P004 安装 SDK，按 P005 核验模块。
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath 'G:\zephyr_practice\zephyr-main'
$route = 'zip'                   # 正确 west 工作区可改为 west
$src = (Get-Location).Path.Replace('\', '/')
$sdk = 'G:/zephyr_practice/zephyr-sdk-1.0.1'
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

<!-- parameter-lines:start -->
| 命令行号（含注释） | 参数 | 读取者与作用 |
| --- | --- | --- |
| 28 | `-DZEPHYR_MODULES=` | Zephyr 使用显式完整模块列表，分号列表须保持为一个参数 |
| 38 | `-S`、`-B`、`-G` | CMake 选择入口目录；普通构建为应用，sysbuild 为 share/sysbuild；CMake 把缓存、规则与产物写入所选构建目录；CMake 选择规则生成器，本例为 Ninja |
| 39 | `-DBOARD=` | Zephyr 选择板、SoC 及适用的核目标 |
| 40 | `-DZephyr_DIR=` | CMake 定位 Zephyr 包入口 |
| 41 | `-DPYTHON_EXECUTABLE=`、`-DPython3_EXECUTABLE=` | 固定 Zephyr 构建脚本使用的 Python；固定 CMake Python3 查找所用解释器 |
| 42 | `-DCMAKE_MAKE_PROGRAM=`、`-DZEPHYR_SDK_INSTALL_DIR=` | CMake 使用指定的构建后端程序；Zephyr 从指定 SDK 根选择工具链 |
| 43 | `-DCMAKE_EXPORT_COMPILE_COMMANDS=` | CMake 导出 compile_commands.json 供核对编译命令 |
<!-- parameter-lines:end -->

## 编译并核验芯片与控制台

参数数组保证模块列表处于同一个参数内。PowerShell 的错误偏好并不替代原生程序退出码检查，因此关键命令后单独检查 `$LASTEXITCODE`。当配置完成，再构建同一路径：

```powershell
# Windows PowerShell；上方配置成功；route 与上方保持相同。
Set-Location -LiteralPath 'G:\zephyr_practice\zephyr-main'
$route = 'zip'
$build = "build/learning-tools/first-powershell-$route"
cmake --build $build
if ($LASTEXITCODE -ne 0) { throw '编译或链接失败' }
Get-Item -LiteralPath "$build/zephyr/zephyr.elf" -ErrorAction Stop
Select-String -LiteralPath "$build/zephyr/.config" -Pattern '^CONFIG_(SOC_AN386|CPU_CORTEX_M4|UART_CMSDK_APB)=y$'
Select-String -LiteralPath "$build/zephyr/zephyr.dts" -SimpleMatch 'zephyr,console ='
```

换窗口后先回到源码根；另一终端的目录和临时变量不会自动继承。

[从 ELF 追查配置与控制台](../../P008_选择应用与硬件目标并构建.md#firmware-formats)。
