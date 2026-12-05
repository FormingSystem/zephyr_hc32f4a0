/* SPDX-License-Identifier: Apache-2.0 */

#ifndef HC32_USBFS_HOOKS_H_
#define HC32_USBFS_HOOKS_H_

#define DT_DRV_COMPAT snps_dwc2
#include "udc_common.h"

#if DT_HAS_COMPAT_STATUS_OKAY(xhsc_hc32f4a0_fsotg)
/* The upstream inline dispatchers reference these tables before our definitions. */
#define HC32_USBFS_DECLARE(n) extern const struct dwc2_vendor_quirks dwc2_vendor_quirks_##n;
DT_INST_FOREACH_STATUS_OKAY(HC32_USBFS_DECLARE)

#include "udc_dwc2.h"
#include "udc_dwc2_hc32f4a0.h"
#endif

#endif /* HC32_USBFS_HOOKS_H_ */
