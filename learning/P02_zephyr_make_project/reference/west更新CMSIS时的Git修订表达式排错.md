<!-- SPDX-License-Identifier: Apache-2.0 -->

# west 更新 CMSIS 时的 Git 修订表达式排错

在 Windows UCRT64 终端里，west 会借助 Git 把 CMSIS 仓库检出到清单指定的提交。本页复盘一次提交已下载、更新仍失败的历史实验。沿着错误中的 `^commit`，可以依次核查修订表达式、Python 实际启动的 Git 及重试结果。

本案例来自本次提供的执行记录：Zephyr 主源码、官方清单和 CMSIS 目标提交保持不变，Git 从 `/usr/bin/git` 换为 `/ucrt64/bin/git` 后，`west update cmsis_6` 成功。这个对照把主要故障范围缩小到 **Windows Python 与 MSYS2 Git 混用的调用兼容性**。没有进程跟踪证据时，不能断言花括号具体在 Windows 参数传递、MSYS2 运行时还是 Git 解析的哪一层消失。

## 1. 报错中最有价值的是花括号

以下是本案例的原始错误，属于输出，不是命令：

```text
fatal: 1c1840af7a7e757d6e2fec3ddb0e5ce0dfcc93c8^commit: not a valid SHA1
```

预期表达式是 `1c1840af7a7e757d6e2fec3ddb0e5ce0dfcc93c8^{commit}`。Git 的 `^{commit}` 要求将对象解析为 commit 类型，花括号属于修订表达式，`^commit` 与它并不等价。规则见 [Git 修订语法](https://git-scm.com/docs/gitrevisions)。仅看到 `not a valid SHA1` 就认定对象缺失，会漏掉这里最关键的字符差异。

## 2. 直接 Git 成功为何不能证明 west 全流程成功

| 操作与调用链 | 记录中的结果 | 能说明什么 |
| --- | --- | --- |
| Bash 直接调用 MSYS2 Git，执行 `cat-file -t` / `rev-parse` | 成功，类型为 commit | 该测试下对象存在、可解析 |
| Windows Python / west 调用 `/usr/bin/git` | 更新失败，错误含 `^commit` | 调用路径与完整更新步骤仍有差异 |
| Windows Python / west 调用 `/ucrt64/bin/git` | 同一清单与目标提交更新成功 | 更换 Git 实现足以解除本次阻断 |

`cat-file -t` 不执行引用更新；即使直接运行 `rev-parse` 成功，也没有复现 Python 启动 Git 的方式和 `update-ref` 参数组合。west 还需要移动 `refs/heads/manifest-rev`，记录清单要求的提交。下面是 **内部调用示意，仅供阅读，不要手动移动 west 管理的引用**：

```text
git update-ref \
  -m 'west update: moving to 1c1840af7a7e757d6e2fec3ddb0e5ce0dfcc93c8^{commit}' \
  refs/heads/manifest-rev \
  '1c1840af7a7e757d6e2fec3ddb0e5ce0dfcc93c8^{commit}'
```

实现依据是 [west 1.5.0 的 project.py](https://github.com/zephyrproject-rtos/west/blob/v1.5.0/src/west/app/project.py) 中 `Update` 的更新流程与 `_update_manifest_rev()`；本机安装副本在 `.venv/Lib/site-packages/west/app/project.py`，用于只读核对，不修改已安装包。[Zephyr 讨论 #48837](https://github.com/zephyrproject-rtos/zephyr/discussions/48837) 的历史日志同样是对象检查成功后 `update-ref` 失败，参与者通过调整 PATH 使用 Windows 原生 Git 解决。这是同类案例支持，不等于已经对本机做过进程跟踪。

若需要缩小故障范围，可在模块对象已经下载后使用下面的只读检查，让当前 Windows Python 直接调用 Git。它仍不复现 `update-ref`，不能用它的成功替代完整更新结果；失败时保留退出码和错误输出，先核对路径与对象。

完整操作：[打开 TXT](../commands/P004_Windows/diagnose-west-git.txt)。

```bash
# P004 4.4：只读复现 Windows Python 调用 Git 的解析检查
# 按正文前提选择本操作，不批量执行整个目录。
# Windows UCRT64；模块对象已下载时的只读检查；.venv 已激活。
cd /g/zephyr_practice/zephyr-main
source .venv/Scripts/activate
python - <<'PY'
import subprocess
from west.manifest import Manifest
project = Manifest.from_file().get_projects(['cmsis_6'])[0]
print(project.abspath, project.revision)
for args in (['cat-file', '-t', project.revision],
             ['rev-parse', '--verify', project.revision + '^{commit}']):
    result = subprocess.run(['git', '-C', project.abspath, *args], check=False)
    print('exit:', result.returncode)
PY
```

## 3. 恢复与成功判断

回到 [4.2](CMSIS来源与历史排错.md#section-4-2)，核对 `sys.executable` 与 `shutil.which('git')`，选 `/ucrt64/bin/git` 或已有 Git for Windows。保留 Zephyr 修订、CMSIS revision 与 `.west`，在正确工作区重试。若模块已有自己的未保存修改，先保存，再允许 west 更新检出状态。

完整操作：[打开 TXT](../commands/P004_Windows/verify-cmsis-revision.txt)。

```bash
# P004 4.3：核对已下载 CMSIS 的 HEAD 与 manifest-rev
# 按正文前提选择本操作，不批量执行整个目录。
# Windows UCRT64；源码根；模块已经由 west 下载，Windows 原生 Git 已选对。
cd /g/zephyr_practice/zephyr-main
git -C ../modules/hal/cmsis_6 rev-parse HEAD
git -C ../modules/hal/cmsis_6 rev-parse manifest-rev
```

成功时 `west` 退出码为 0，清单 revision、`HEAD` 与 `manifest-rev` 对应同一提交。本例三者均为 `1c1840af7a7e757d6e2fec3ddb0e5ce0dfcc93c8`，再按 4.3 核对模块入口和 `core_cm4.h`。若换 Git 后仍失败，保存 `west -v` 中实际失败的 Git 子命令，按新错误继续定位。

本次恢复没有升级 Zephyr、改写 Manifest、替换 CMSIS 目标提交或调整代理，因此这些改动都不是本次成功的必要条件。这个证据不能推广成“所有 SHA1 错误都与网络和对象无关”。经验是先看完整修订表达式，再区分对象查询、引用更新与进程调用边界；SDK 重新安装不会修复 Git 参数兼容问题。

## 4. 网络失败和离线材料另行判断

`west update cmsis_6` 网络失败时，先核对报错中的 URL、网络代理及当前工作区，再重试同一命令；它会复用已有仓库。不要因为网络失败改取默认分支最新 ZIP，也不要关闭证书验证。`west list` 提示找不到项目时先核对 `manifest.path`、`manifest.file` 和当前源码的真实项目名。

手动下载只作为无法使用 Git/west、离线转运等特殊情况的补充：在清单指定的仓库网页进入指定提交，再选择 **Code → Download ZIP**，取得完整模块并保留许可证、`zephyr/module.yml`。它不会自动获得 west 项目的 Git 元数据，不能将 ZIP 解压到 west 管理的模块目录后当作已完成 `west update`。需要无 west 的独立构建时再使用 `ZEPHYR_MODULES` 指明完整模块根，并独立核验版本。该路线不是本期与 P012 主线的前提，也不要求已用 west 成功下载的读者再做一遍。

[返回 CMSIS 下载与版本核验](CMSIS来源与历史排错.md#section-4-3) · [返回当前源码依赖准备](../P005_源码依赖与离线准备.md)
