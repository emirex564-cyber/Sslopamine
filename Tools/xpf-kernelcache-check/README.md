# xpf-kernelcache-check

Runs the same XPF sets Dopamine's `gatherSystemInformation` asks for against
a kernelcache, one set at a time, and prints which symbol finder fails.

## Build (macOS host, Intel Mac workaround included)

```sh
cd BaseBin/XPF
make output/macos/libxpf.dylib CHOMA_PATH=../ChOma \
  CC="clang -include ../../Tools/xpf-kernelcache-check/x86shim.h -Darm_thread_state64_t=__slop_armstate"
# x86shim.h defines the arm_thread_state64_t shim (the file only uses
# threadState->__pc for LC_UNIXTHREAD), so this also compiles on Intel.
clang -O2 -framework Foundation -Ixpf-kernelcache-check/../xpfinc \
  -I../../BaseBin/ChOma/include -L../../BaseBin/XPF/output/macos -lxpf \
  -o xpf_check Tools/xpf-kernelcache-check/xpf_check.c
```

## Run on the 24B5089g kernelcache

```sh
DYLD_LIBRARY_PATH=BaseBin/XPF/output/macos ./xpf_check kernelcache.release.iphone12b
```

Output seen for 24B5089g (iPhone 11, iOS 27.2 beta 2) with XPF 9e12b8f:

```
darwin=27.2.0 kernelBase=0xfffffff007004000 kernelEntry=0xfffffff00ab4c000 fileset=1
set translation  -> FAIL Set "translation" failed on "kernelSymbol.cpu_ttep"
set trustcache   -> FAIL Set "trustcache" failed on "kernelSymbol.ppl_trust_cache_rt" ...
set sandbox      -> OK
set physmap      -> FAIL Set "physmap" failed on "kernelSymbol.vm_first_phys" ...
set struct       -> OK
set physrw       -> OK
set IOSurface    -> OK
```

Findings for the next XPF update:

* The kernel entry (LC_UNIXTHREAD) is now `0xfffffff00ab4c000` in
  `__TEXT_BOOT_EXEC,__bootcode`, not in `__TEXT_EXEC,__text`.
  `xpf_find_start_first_cpu` reads the entry instruction from
  `kernelTextSection` -> returns 0, and `xpf_find_cpu_ttep`'s
  `cbz x21 ; adrp x0, cpu_ttep ; add ; ldr ; msr ttbr1_el1` sequence did not
  show up in the text section's `cbz x21` list. The only
  `msr ttbr1_el1`-style helpers live at 0xa298938 / 0xa29894c.
* `ppl_trust_cache_rt` and `vm_first_phys` (PPL finders in ppl.c) failed on
  their own — those patterns moved between 27.0/27.1 and 27.2b2 as well.
* `sandbox`, `struct`, `physrw` and `IOSurface` sets still resolve.

Dopamine's `gatherSystemInformation` aborts with the error string above
until these three finders are updated for this build.
