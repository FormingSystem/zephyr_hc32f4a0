# SPDX-License-Identifier: Apache-2.0
cmake_minimum_required(VERSION 3.28.0)
find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})
project(library_demo)
target_sources(app PRIVATE src/main.c)
add_subdirectory(message)
target_link_libraries(app PRIVATE demo_message)
