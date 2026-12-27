// xpf_check.c - runs Dopamine's XPF offset sets one by one against a
// kernelcache and prints which symbol finder fails. Build it against a host
// libxpf.dylib (see README.md); it does not need a device.
#include <stdio.h>
#include <xpf/xpf.h>
#include <xpc/xpc.h>

int main(int argc, char **argv) {
    if (argc < 2) return 2;
    if (xpf_start_with_kernel_path(argv[1], NULL, NULL) != 0) {
        printf("xpf_start failed: %s\n", xpf_get_error());
        return 1;
    }
    printf("darwin=%s kernelBase=0x%llx kernelEntry=0x%llx fileset=%d\n",
        gXPF.darwinVersion, gXPF.kernelBase, gXPF.kernelEntry,
        gXPF.kernelIsFileset);
    const char *sets[] = {"translation", "trustcache", "sandbox", "physmap",
        "struct", "physrw", "IOSurface", NULL};
    for (int s = 0; sets[s]; s++) {
        const char *one[2] = { sets[s], NULL };
        xpc_object_t dict = xpf_construct_offset_dictionary(one);
        printf("set %-12s -> %s%s\n", sets[s], dict ? "OK " : "FAIL ",
            dict ? "" : xpf_get_error());
        if (dict) xpc_release(dict);
    }
    xpf_stop();
    return 0;
}
