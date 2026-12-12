# SPDX-License-Identifier: Apache-2.0
if(CONFIG_ACME_SCALE)
  zephyr_library_named(acme_scale)
  zephyr_library_sources(${ZEPHYR_CURRENT_MODULE_DIR}/src/acme_scale.c)
  zephyr_include_directories(${ZEPHYR_CURRENT_MODULE_DIR}/include)
endif()
