# SPDX-License-Identifier: Apache-2.0
add_library(demo_message STATIC message.c)
target_link_libraries(demo_message PRIVATE zephyr_interface)
target_include_directories(demo_message PUBLIC ${CMAKE_CURRENT_SOURCE_DIR})
target_compile_definitions(demo_message PRIVATE MESSAGE_LIBRARY=1)
