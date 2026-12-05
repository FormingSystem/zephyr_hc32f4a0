# SPDX-FileCopyrightText: Copyright The Zephyr Project Contributors
# SPDX-License-Identifier: Apache-2.0

cmake_minimum_required(VERSION 3.28.0)

list(APPEND BOARD_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/../../hc32/hardware")
list(APPEND SOC_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/../../hc32/hardware")
list(APPEND EXTRA_ZEPHYR_MODULES "${CMAKE_CURRENT_LIST_DIR}/../../hc32")
find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})
project(hc32f4a0_bringup)

target_sources(app PRIVATE
  src/main.c
)
