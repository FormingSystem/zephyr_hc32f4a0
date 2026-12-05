# SPDX-License-Identifier: Apache-2.0

zephyr_library()
zephyr_library_sources_ifdef(CONFIG_GPIO_HC32 ../drivers/gpio/gpio_hc32.c)
zephyr_library_sources_ifdef(CONFIG_UART_HC32 ../drivers/serial/uart_hc32.c)
zephyr_library_sources_ifdef(CONFIG_HWINFO_HC32 ../drivers/hwinfo/hwinfo_hc32.c)
if(CONFIG_UDC_DWC2 AND CONFIG_SOC_SERIES_HC32F4A0)
  # The pinned DWC2 driver dispatches quirks through a private, per-instance table.
  # Add the HC32 table only to that translation unit, leaving upstream read-only.
  set(udc_dir ${ZEPHYR_BASE}/drivers/usb/udc)
  set(hc32_udc_dir ${CMAKE_CURRENT_LIST_DIR}/../drivers/usb/udc)
  set_property(SOURCE ${udc_dir}/udc_dwc2.c DIRECTORY ${udc_dir}
    APPEND PROPERTY INCLUDE_DIRECTORIES ${udc_dir} ${hc32_udc_dir})
  set_property(SOURCE ${udc_dir}/udc_dwc2.c DIRECTORY ${udc_dir}
    APPEND PROPERTY COMPILE_OPTIONS -include ${hc32_udc_dir}/hc32_usbfs_hooks.h)
endif()
