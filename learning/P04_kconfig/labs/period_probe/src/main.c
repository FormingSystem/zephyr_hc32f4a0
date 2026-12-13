// SPDX-License-Identifier: Apache-2.0
#include <zephyr/sys/printk.h>
#include <zephyr/sys/util.h>

int main(void)
{
	printk("period=%d console=%d\n", CONFIG_READER_PERIOD,
	       IS_ENABLED(CONFIG_READER_HAS_CONSOLE));
	return 0;
}
