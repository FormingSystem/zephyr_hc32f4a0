<!-- SPDX-License-Identifier: Apache-2.0 -->

# 同一份构建目录会记住上次的参数吗？

在 [P008 的 UCRT64 环境](../P008_选择应用与硬件目标并构建.md#85_windows-ucrt64-明确工具和路径边界)中完成 `hello_world` 的首次构建后，可以用它的配置日志做一次小实验。保持应用、板和输出目录相同，只改变 CMake 自己的日志级别。完成第 3 步就可以回到 [P012 的 SDK 实例](../P012_CMake缓存与构建排错.md#input-lifetime)。

<a id="cmake-cache-practice"></a>
<a id="cmake-cache-types"></a>
<a id="section-12-1-1-2"></a>

## 1\_认出构建目录，记下原值

```bash
# Windows UCRT64；源码根；前提：8.5 的 first-ucrt-zip 配置成功。
cd /g/zephyr_practice/zephyr-main
# 只读缓存；不存在时停止并返回 P008 8.5，不创建空文件。
test -f build/learning-tools/first-ucrt-zip/CMakeCache.txt && \
cmake -N -LAH build/learning-tools/first-ucrt-zip
# -LAH 不显示全部 INTERNAL 项，以下直接读取原生成文件。
grep -E '^(CMAKE_HOME_DIRECTORY|CMAKE_GENERATOR|BOARD|BOARD_QUALIFIERS|Zephyr_DIR):' \
  build/learning-tools/first-ucrt-zip/CMakeCache.txt
```

`-N` 表示只查看。打开同一份 `CMakeCache.txt`，确认 `CMAKE_HOME_DIRECTORY` 以 `samples/hello_world` 结尾、`BOARD` 对应 `mps2/an386`。若没有这两项，先完成 P008 的应用配置。搜索 `CMAKE_MESSAGE_LOG_LEVEL:`，记下整行；若没有，记作“未设置”。后面要恢复到这个状态。

<a id="cache-step-3"></a>

## 2\_设置一次，再省略参数重配

```bash
# Windows UCRT64；源码根；前提：first-ucrt-zip 已配置成功。
cd /g/zephyr_practice/zephyr-main
source .venv/Scripts/activate
# CMake 原生日志输入：保存为缓存项并重新配置，未执行固件编译。
cmake -S samples/hello_world -B build/learning-tools/first-ucrt-zip \
  -DCMAKE_MESSAGE_LOG_LEVEL:STRING=VERBOSE
# 应看到 CMAKE_MESSAGE_LOG_LEVEL:STRING=VERBOSE。
cmake -N -LAH build/learning-tools/first-ucrt-zip | grep CMAKE_MESSAGE_LOG_LEVEL
```

查看命令应输出 `CMAKE_MESSAGE_LOG_LEVEL:STRING=VERBOSE`。`STRING` 表示字符串，`VERBOSE` 是 CMake 配置期间采用的日志级别。下面这次配置仍使用原来的 `-B`。先根据刚才看到的缓存条目，预测最后一行会查到什么。

```bash
# Windows UCRT64；源码根；前提：缓存实验第 2 步已把日志缓存项设为 VERBOSE。
cd /g/zephyr_practice/zephyr-main
source .venv/Scripts/activate
# 特意省略 -D，仍配置同一目录。
cmake -S samples/hello_world -B build/learning-tools/first-ucrt-zip
# 应仍看到 VERBOSE，说明省略输入不会撤销缓存。
cmake -N -LAH build/learning-tools/first-ucrt-zip | grep CMAKE_MESSAGE_LOG_LEVEL
```

如果仍查到 `VERBOSE`，说明省略命令行参数后，<span style="color:var(--typora-code-color-18794e, #18794e)">原值依然保存在这个目录里</span>。配置脚本有没有输出更多消息，取决于它有没有调用相应级别的 `message()`。

<a id="cache-step-4"></a>

## 3\_恢复实验前的设置

第 1 步如果已有自定义值，就用第 2 步的配置命令把 `VERBOSE` 换回记录的原值。只有原先未设置时才执行下列命令：

```bash
# Windows UCRT64；源码根；前提：缓存实验第 2 步已设置日志缓存项。
cd /g/zephyr_practice/zephyr-main
source .venv/Scripts/activate
# 仅撤销本例的一项显式输入，再按默认规则配置。
cmake -S samples/hello_world -B build/learning-tools/first-ucrt-zip \
  -U CMAKE_MESSAGE_LOG_LEVEL
# 无其他来源重建该项时，无输出且返回 1 是本检查的预期结果。
grep '^CMAKE_MESSAGE_LOG_LEVEL:' build/learning-tools/first-ucrt-zip/CMakeCache.txt
```

最后的查询没有匹配行，表示这个目录里已没有该项。如果它重新出现，检查本次预设或项目脚本是否再次写入了它。

<a id="section-12-1-1-5"></a>
<a id="cmake-session-state"></a>

## 选读\_重编译与更换构建目录

| 当前任务 | 合适的操作 | 对已有配置的影响 |
| --- | --- | --- |
| 修改了一个 C 文件 | `cmake --build` 加原构建目录 | 复用缓存和规则，重做受影响的任务 |
| 用原配置重编所有目标 | `--target clean` 后构建，或构建时给 `--clean-first` | 清理后端管理的产物，保留缓存 |
| 重新运行配置探测 | CMake 3.24 起可用 `--fresh` 配置 | 重建缓存和 CMakeFiles，目录里仍可能有其他产物 |
| 换板、生成器或 SDK | 为新组合选择另一个 `-B` | 两次结果可以并排比较 |
| 用 west 从空构建目录重新开始 | `west build -p always` | 清理指定构建目录后重新配置和构建 |

若要观察 clean 的影响，下面的命令会清理本例已经编出的目标、检查留下的文件，然后重新构建：

```bash
# Windows UCRT64；源码根；前提：first-ucrt-zip 已成功构建。
cd /g/zephyr_practice/zephyr-main
source .venv/Scripts/activate
# 本操作清理本节构建产物；不对源码目录执行。
cmake --build build/learning-tools/first-ucrt-zip --target clean
# 缓存与规则仍在。clean 不会撤销原来的板和工具链选择。
ls build/learning-tools/first-ucrt-zip/CMakeCache.txt
ls build/learning-tools/first-ucrt-zip/build.ninja
# 复用原配置重新编译。
cmake --build build/learning-tools/first-ucrt-zip --parallel 4
```

<a id="cache-step-6"></a>

## 选读\_把常用输入保存成预设

在 `samples/hello_world` 里创建 `CMakeUserPresets.json`，使用[配套预设](../labs/cmake_presets/CMakeUserPresets.json)。若已经有个人预设，只合并示例中的配置和构建条目，保留其他设置。打开示例，沿三个字段就能看出它怎样复用前面的命令：

- **`binaryDir`** 选这组参数自己的输出目录，对应命令行的 `-B`。
- **`cacheVariables`** 提供板、Zephyr 包入口和 Python 的初始输入，对应配置命令里的 `-D`。SDK 与模块仍须能按 P008 的方式找到。
- **`buildPresets` 中的 `configurePreset`** 指向前面名为 `learning-mps2` 的配置，构建时据此找到输出目录。

```bash
# Windows UCRT64；源码根；已按本节创建或合并 learning-mps2 预设。
cd /g/zephyr_practice/zephyr-main
source .venv/Scripts/activate
# 在预设所属的官方应用目录调用；不改写它的 CMakeLists.txt。
cd samples/hello_world
cmake --list-presets
# 确认列表包含 learning-mps2 后，配置成功才构建。
cmake --preset learning-mps2 && cmake --build --preset learning-mps2
```

<span style="color:var(--typora-code-color-175cd3, #175cd3)">预设由读者维护，缓存由 CMake 在配置时写出</span>。修改 JSON 后重新配置，新的输入才会生效。关闭终端或退出 Python 虚拟环境时，这两个文件都仍然留在磁盘上。
