/* SPDX-License-Identifier: Apache-2.0 */
#include <zephyr/sys/printk.h>
#include <app_greeting/greeting.h>

int main(void)
{
	printk("%s\n", app_greeting_message());
	return 0;
}
