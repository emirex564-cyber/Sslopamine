#ifndef SLOP_X86_SHIM_H
#define SLOP_X86_SHIM_H
// Lets XPF's host build compile on an Intel Mac: xpf.c only uses
// arm_thread_state64_t to read LC_UNIXTHREAD.__pc from the kernel Mach-O.
#include <stdint.h>
#ifndef ARM_THREAD_STATE64
#define ARM_THREAD_STATE64 6
#endif
typedef struct __slop_armstate {
    uint64_t __x[29];
    uint64_t __fp;
    uint64_t __lr;
    uint64_t __sp;
    uint64_t __pc;
    uint32_t __cpsr;
    uint32_t __pad;
} __slop_armstate;
#endif
