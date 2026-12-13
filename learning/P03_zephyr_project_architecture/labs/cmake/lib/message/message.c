// SPDX-License-Identifier: Apache-2.0
#include "message.h"

#ifndef MESSAGE_LIBRARY
#error "Compile message.c in demo_message"
#endif

const char *message(void)
{
	return "Library registered";
}
