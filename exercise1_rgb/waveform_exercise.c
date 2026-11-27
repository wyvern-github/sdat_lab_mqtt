#include "ws2812.h"

// Task 5A: form the transmitted 24-bit word. The loop sends bit 23 first.
// GRB means the green byte is sent before red, then blue.
#define PACK_GRB(g, r, b) (((uint32_t)(g) << 16) | ((uint32_t)(r) << 8) | (uint32_t)(b))

// Task 5B: select the high-pulse duration for a data bit of zero or one.
// zero_cycles and one_cycles are computed from the recorded clock in the helper.
#define HIGH_CYCLES(one) ((one) ? one_cycles : zero_cycles)

#include "sender_body.h"
