// SPDX-License-Identifier: Apache-2.0
#include <zephyr/sys/printk.h>
#include "message.h"

int main(void)
{
	printk("%s\n", message());
	return 0;
}
