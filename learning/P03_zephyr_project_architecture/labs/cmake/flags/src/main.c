// SPDX-License-Identifier: Apache-2.0
#include <zephyr/sys/printk.h>

int main(void)
{
	printk("level=%d\n", DEMO_LEVEL);
	return 0;
}
