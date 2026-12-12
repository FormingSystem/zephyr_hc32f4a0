/* SPDX-License-Identifier: Apache-2.0 */
#include <zephyr/sys/printk.h>
#include <acme_scale.h>

int main(void)
{
	printk("scaled = %d\n", acme_scale(21));
	return 0;
}
