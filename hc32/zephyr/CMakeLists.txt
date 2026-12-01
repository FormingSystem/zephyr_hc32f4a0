# SPDX-License-Identifier: Apache-2.0

zephyr_library()
zephyr_library_sources_ifdef(CONFIG_GPIO_HC32 ../drivers/gpio/gpio_hc32.c)
zephyr_library_sources_ifdef(CONFIG_UART_HC32 ../drivers/serial/uart_hc32.c)
zephyr_library_sources_ifdef(CONFIG_HWINFO_HC32 ../drivers/hwinfo/hwinfo_hc32.c)
if(CONFIG_UDC_DWC2 AND CONFIG_SOC_SERIES_HC32F4A0)
  zephyr_include_directories(../drivers/usb/udc)
endif()
