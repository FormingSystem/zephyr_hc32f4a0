<!-- SPDX-License-Identifier: Apache-2.0 -->

# 用 menuconfig 追踪一个选项的依赖

在配置结果里找到了 PRINTK，它的定义又在哪里？这次只读菜单，不改变固件。[先完成 AN386 的一次单镜像构建](../../P007_选择应用与硬件目标并构建.md#section-7-6-1)，只使用同一套工具和终端对应的目录。

<a id="menuconfig-and-kbuild"></a>

## 构建目录为什么能启动菜单

已经得到 ELF，也就已经执行过软件配置处理。Zephyr 在 CMake 配置阶段读取 Kconfig 定义、板默认配置和应用的 `prj.conf` 等片段，按依赖计算有效值，写入构建目录的 `zephyr/.config` 与 `zephyr/include/generated/zephyr/autoconf.h`。CMake 再据此选择源码，编译器读取配置宏。菜单没有出现，是因为自动配置不需要人逐项选择。

Kconfig 是配置描述与处理体系，`menuconfig` 是交互编辑入口。想查看一个选项为什么不可选、来自哪个文件或依赖什么时，菜单比只看 `.config` 更直观。下面分别复用第 7 章已经成功构建的目录，只执行自己环境的命令；目录不存在时先完成对应构建，不能在源码根直接敲 `make menuconfig`。

## 选择已经构建成功的目录

### Linux Bash

```bash
# Linux Bash；前提：7.3.1 的 first-linux-make 已构建成功。
(
set -e
cd ~/zephyrproject/zephyr
source ../.venv/bin/activate
test -f build/learning-tools/first-linux-make/zephyr/.config
cmake --build build/learning-tools/first-linux-make --target menuconfig
)
```

同一 Make 目录也可用 `make -C build/learning-tools/first-linux-make menuconfig`。若选择的是 7.3 的 Ninja 路线，把上面两处目录换成实际的 `first-linux-zip` 或 `first-linux-west`；CMake 会调用该目录记录的 Ninja，菜单功能相同。

### Windows PowerShell

```powershell
# Windows PowerShell；前提：7.4 的 zip 分支已构建成功。
# 从 Zephyr 源码根执行，先核对对应的构建目录。
if (-not (Test-Path 'build/learning-tools/first-powershell-zip/zephyr/.config')) {
    throw '请先完成 P007 7.4 对应分支的构建'
}
cmake --build build/learning-tools/first-powershell-zip --target menuconfig
if ($LASTEXITCODE -ne 0) { throw '菜单启动失败，请检查实际 Python 与终端依赖' }
```

这里沿用 7.4 找到的原生 CMake，并由构建目录记录的 Python 启动菜单。使用 west 分支时将两处 `first-powershell-zip` 改为 `first-powershell-west`。

### Windows UCRT64

下面的命令只使用 UCRT64 首次构建的目录，菜单沿用这个目录记录的 Python。

```bash
# Windows UCRT64；前提：7.5 的 zip 分支已构建成功。
(
set -e
cd "$ZEPHYR_BASE"
source .venv/Scripts/activate
test -f build/learning-tools/first-ucrt-zip/zephyr/.config
MENU_BUILD=build/learning-tools/first-ucrt-zip
cmake --build "$MENU_BUILD" --target menuconfig
)
```

west 分支改用 `first-ucrt-west`，不要把 Linux 的构建目录拿来复用。若出现 `curses` 导入错误，先核对配置缓存中的 Python，再按对应环境章检查源码 requirements 与 Python 依赖；这是菜单的终端依赖问题，安装 mingw32-make 不会修复它。也可以将目标换为 `guiconfig` 使用图形菜单，但需要该 Python 的 tkinter 支持和可用桌面。

## 查到 PRINTK 后怎样退出

首次打开先不修改值：用 `/` 搜索 `PRINTK`，查看帮助中的定义位置与依赖，再退出且不保存。以后修改选项并保存时，保存到菜单默认的当前构建目录 `.config`，随后再次运行同目录的 `cmake --build`，让配置头和固件一起更新。若希望别人在干净目录中重建同样功能，应把需要的应用配置写回受控的 `prj.conf` 或附加 `.conf`；不要把菜单保存误认为它已替你修改应用输入。配置片段变化、重新合并或清理构建目录都可能覆盖仅留在生成结果里的修改。

需要比较另一套构建系统时，再读[Zephyr 配置菜单与 Linux 内核接口对照](../../reference/Zephyr配置菜单与Linux内核接口对照.md)。

依据：[Zephyr 交互配置](https://docs.zephyrproject.org/latest/build/kconfig/menuconfig.html)与[配置合并](https://docs.zephyrproject.org/latest/build/kconfig/setting.html)，本地为 `doc/build/kconfig/menuconfig.rst`、`setting.rst`；实现为 `cmake/modules/kconfig.cmake` 调用 `scripts/kconfig/kconfig.py`，菜单目标调用 `scripts/kconfig/menuconfig.py`。[Linux 配置目标](https://docs.kernel.org/kbuild/kconfig.html)与[Kbuild Makefiles](https://docs.kernel.org/kbuild/makefiles.html)分别对应内核源码的 `Documentation/kbuild/kconfig.rst`、`makefiles.rst`。两套实现应按各自版本查证。

**检查结果**　能从菜单找到 PRINTK 的定义位置与依赖条件，并退出而不保存，就完成了这次查询。若要长期改变一个功能，转到[应用配置开关实验](../../../P03_zephyr_project_architecture/P004_Kconfig配置开关与条件编译.md)。

[回到第 7 章](../../labs/p008/用menuconfig查找配置依赖.md#menuconfig-and-kbuild)
