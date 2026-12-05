#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# Run from the Zephyr source root in Windows UCRT64. An optional argument sets the lab directory.
set -eu

if [ ! -f samples/hello_world/CMakeLists.txt ] || [ ! -f .venv/Scripts/activate ]; then
    printf '%s\n' '请从已按 P02 准备好 .venv 的 Zephyr 源码根运行。' >&2
    exit 1
fi

source .venv/Scripts/activate
export ZEPHYR_BASE="$(cygpath -am "$PWD")"
export ZEPHYR_SDK_INSTALL_DIR="$(cygpath -am "${ZEPHYR_SDK_INSTALL_DIR:-../zephyr-sdk-1.0.1}")"
lab_dir="$(cygpath -au "${1:-build/learning-tools/p03-console}")"
mkdir -p "$lab_dir"
overlay="$lab_dir/console-uart1.overlay"
if [ ! -e "$overlay" ]; then
    printf '%s\n' '/ { chosen { zephyr,console = &uart1; }; };' > "$overlay"
fi
printf '本次叠加的文件 %s\n' "$overlay"
cat "$overlay"

west build -b mps2/an386 -d "$(cygpath -am "$lab_dir/default")" samples/hello_world -- \
    -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
west build -b mps2/an386 -d "$(cygpath -am "$lab_dir/uart1")" samples/hello_world -- \
    -DCMAKE_EXPORT_COMPILE_COMMANDS=ON "-DEXTRA_DTC_OVERLAY_FILE=$(cygpath -am "$overlay")"

for output in "$lab_dir/default" "$lab_dir/uart1"; do
    test -s "$output/zephyr/zephyr.elf"
    printf '\n%s\n' "$output"
    grep -F 'zephyr,console = ' "$output/zephyr/zephyr.dts"
    grep -w DT_CHOSEN_zephyr_console "$output/zephyr/include/generated/zephyr/devicetree_generated.h"
    grep -x 'CONFIG_UART_CMSDK_APB=y' "$output/zephyr/.config"
done
