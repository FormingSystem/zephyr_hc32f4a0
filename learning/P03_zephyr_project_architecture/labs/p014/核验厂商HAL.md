<!-- SPDX-License-Identifier: Apache-2.0 -->

<a id="section-4-3"></a>

# 在当前工作区取得 HC32 HAL 并确认实际版本

从 [GitHub 申请与提交记录](../../P005_HC32与外部源码模块接入.md#hal-origin)得到两个输入。仓库是 [zephyrproject-rtos/hal_xhsc](https://github.com/zephyrproject-rtos/hal_xhsc)，配套移植的 HAL 提交为 `a84e04900616f68097d80cda2e89eaa8af3afadd`。这串 ID 属于 HAL 仓库。只准备 AN386 或做[新模块实验](厂商模块接入实验.md)时无需下载它。

本页各块在同一个 Windows UCRT64 终端执行。先进入实验用的 Zephyr 源码根，按 [P02 的环境准备](../../../P02_zephyr_make_project/labs/p008/UCRT64首次构建.md)激活项目 venv。已经使用独立归档、没有 west 工作区的读者可直接去第二节。

## 先查当前清单和已有检出

```bash
# UCRT64，当前目录是 Zephyr 源码根，west 已可用。先固定后续命令的起点。
export ZEPHYR_BASE="$(cygpath -am .)"
(
set -eu
test -f scripts/zephyr_module.py
# topdir 定位工作区，path 相对工作区根，file 相对清单项目。未单独指定文件名时通常是 west.yml。
west topdir
west config manifest.path
west config manifest.file || printf '%s\n' '请核对 .west/config 中的文件名，默认 west.yml'
# --all 也列出被筛除的项目。先让两次清单解析成功，再对照项目名和版本。
all="$(west list --all -f '{name} {revision} {abspath}')"
active="$(west list -f '{name} {revision} {abspath}')"
printf '%s\n' "$all" | grep '^hal_xhsc ' || printf '%s\n' '全部项目中未找到 hal_xhsc'
printf '%s\n' "$active" | grep '^hal_xhsc ' || printf '%s\n' '活动项目中未找到 hal_xhsc'
)
```

[复制查询命令](../../commands/current/P005_HC32与外部源码模块接入/001-bash.txt)。若任一 `west list` 失败，先处理工作区或导入错误。若项目改过名，按 `west list --all -f '{name} {url}'` 的仓库 URL 反查实际名称。接下来只走符合当前状态的一条路线。

**两次都找到。** 用 `west list hal_xhsc -f '{url} {revision} {abspath}'` 检查 URL 和版本。若清单固定在本章的 SHA，而且工作区内还没有这份源码，在同一终端运行下面一块。已有检出时跳过更新，直接核对实际 HEAD。

```bash
# Windows UCRT64，已确认项目活动且 URL 正确。只在缺少目标目录且版本匹配时允许下载。
(
set -eu
cd "$ZEPHYR_BASE"
test "$(west list hal_xhsc -f '{revision}')" = a84e04900616f68097d80cda2e89eaa8af3afadd
dest="$(west list hal_xhsc -f '{abspath}')"
test ! -e "$dest" || { echo '目标已存在，先核对 HEAD 和本地改动。' >&2; exit 1; }
# west 按当前清单的 URL、revision 和 path 取得这一个项目。
west update hal_xhsc
)
```

**只在全部项目里找到。** 先检查 `west config manifest.group-filter`、项目所属的组和工作区的项目过滤设置。即使磁盘上已有检出，也要确认默认模块记录里是否包含它。

**清单缺项，或工作区修订不适合本例。** 先查是否已有可信副本。若清单写的是 `HEAD`，以实际检出提交为准。需要保留原项目时，可在另一个目录独立取得固定提交，再走[显式完整列表构建](构建HC32问候程序.md)，不用改原清单。

## 取得清单外的固定版本

从 Zephyr 源码根取得一份独立副本，示例放在同级的 `hal_xhsc`。已有合适副本时直接去文件核验。也可以选择下方的[已有目录优先](#section-4-3-1)命令。

```bash
# Windows UCRT64，在 Zephyr 源码根执行。需要能访问 GitHub，目标目录尚不存在。
(
set -eu
test -f scripts/zephyr_module.py
test ! -e ../hal_xhsc || { echo '目录已存在，先核对版本。' >&2; exit 1; }
rev=a84e04900616f68097d80cda2e89eaa8af3afadd
# --no-checkout 先取仓库对象。-C 切到新仓库，--detach 取固定的 HAL 提交。
git clone --no-checkout https://github.com/zephyrproject-rtos/hal_xhsc ../hal_xhsc
git -C ../hal_xhsc checkout --detach "$rev"
test "$(git -C ../hal_xhsc rev-parse HEAD)" = "$rev"
)
```

![Git 只向新目录检出固定 HAL 修订，再核对版本和器件文件](../../assets/p004-fetch-hal.svg)

[复制首次下载命令](../../commands/current/P005_HC32与外部源码模块接入/002-bash.txt)。没有 Git 时，打开[固定提交的源码树](https://github.com/zephyrproject-rtos/hal_xhsc/tree/a84e04900616f68097d80cda2e89eaa8af3afadd)，选择 **Code → Download ZIP**，或使用[同一提交的 ZIP](https://github.com/zephyrproject-rtos/hal_xhsc/archive/a84e04900616f68097d80cda2e89eaa8af3afadd.zip)。解压后可保留长目录名。选择直接包含 `zephyr` 与 `hc32_ddl` 的目录。保留下载 URL、完整提交号与归档摘要，解压目录名不能单独证明版本。

<a id="section-4-3-1"></a>

### 已有目录优先的获取分支

仅当你采用这两种同级目录名之一时使用下面的独立块。它与上面的首次下载命令任选其一，不探测其他位置。工作区已托管 HAL 时，先使用清单给出的路径。

```bash
# Windows UCRT64，在 Zephyr 源码根执行。已有目录先保留，未找到时才下载固定提交。
(
set -eu
test -f scripts/zephyr_module.py
if test -e ../hal_xhsc || test -e ../hal_xhsc-zephyr; then
  echo '发现已有目录，请在下一步核对入口和版本。'
  exit 0
fi
rev=a84e04900616f68097d80cda2e89eaa8af3afadd
git clone --no-checkout https://github.com/zephyrproject-rtos/hal_xhsc ../hal_xhsc
git -C ../hal_xhsc checkout --detach "$rev"
test "$(git -C ../hal_xhsc rev-parse HEAD)" = "$rev"
)
```

[复制条件下载命令](../../commands/current/P005_HC32与外部源码模块接入/005-bash.txt)。

## 选定唯一的模块根，核对所需文件和版本

从 Zephyr 源码根执行。提示时粘贴上面查出的 `abspath` 或自己选择的相对目录，例如 `../hal_xhsc`、`../hal_xhsc-zephyr` 或 `../modules/hal/xhsc`。不要把 `zephyr/module.yml` 文件名也粘进去。

```bash
# Windows UCRT64，Zephyr 源码根。让后续实验沿用同一份已检查的 HAL。
export ZEPHYR_BASE="$(cygpath -am .)"
unset HAL_XHSC_DIR
read -r -p "HAL 根目录（不带引号）> " hal_input
# 转成传给 Windows CMake 的绝对路径，逐项核对入口、设备头、接口和实现。
if test -n "$hal_input" && hal_root="$(cygpath -am "$hal_input")" &&
   test -f "$hal_root/zephyr/module.yml" &&
   test -f "$hal_root/CMakeLists.txt" &&
   test -f "$hal_root/hc32_ddl/hc32f4a0/soc/hc32f4a0.h" &&
   test -f "$hal_root/hc32_ddl/hc32f4a0/drivers/inc/hc32_ll_usart.h" &&
   test -f "$hal_root/hc32_ddl/hc32f4a0/drivers/src/hc32_ll_usart.c"; then
  export HAL_XHSC_DIR="$hal_root"
  cat "$HAL_XHSC_DIR/zephyr/module.yml"
  printf 'HAL_XHSC_DIR=%s\n' "$HAL_XHSC_DIR"
else
  echo '入口或器件文件缺失，请重新选择模块根。' >&2
fi
```

[复制文件检查命令](../../commands/current/P005_HC32与外部源码模块接入/003-bash.txt)。确认输出包含 `name: hal_xhsc` 和 `cmake: .`。同一窗口继续检查版本。

```bash
# Windows UCRT64，已执行文件检查。Git 副本同时核对来源、提交和本地改动。
(
set -eu
cd "${HAL_XHSC_DIR:?请先选定 HAL 根}"
if test -e .git; then
  git remote -v
  git rev-parse HEAD
  git status --short
  test "$(git rev-parse HEAD)" = a84e04900616f68097d80cda2e89eaa8af3afadd ||
    { echo 'HEAD 与示例不同，先判断是否需要独立副本。' >&2; exit 1; }
else
  echo '当前根没有 .git，请按下载 URL、归档摘要和来源记录核对。'
fi
)
```

[复制版本检查命令](../../commands/current/P005_HC32与外部源码模块接入/004-bash.txt)。若 HEAD 不符或 `git status --short` 有输出，先确认差异。不要在已有工作副本上直接改写历史或覆盖文件。没有来源记录的归档只能确认文件布局，不能声称已验证提交。

[返回 4.4 辨认设备头、启动代码与 DDL](../../P005_HC32与外部源码模块接入.md#section-4-4) · [比较模块发现记录](检查模块发现.md)
