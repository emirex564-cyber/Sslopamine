# Slopamine

Dopamine 3.x (branch `3.x`, upstream `85bbf53`) + Terminus as the kernel exploit and
FilzaJailed27's sandbox escape, renamed to Slopamine. Built for **iPhone 11
(iPhone12,1, A13) on iOS 27.2 beta 2 (24B5089g)**; the whole 27.0 - 27.2.1 run is
in the support list.

No IPSW is downloaded anywhere: not by this repo, not by the GitHub Actions
workflow, and not by the phone.

## Support list

| Component | Type | iOS | Devices | Source |
|---|---|---|---|---|
| **Terminus** | Kernel (ANE krw) | 27.0 - 27.2.1 | A13 (iPhone 11 / 11 Pro / SE 2 ...) | `Application/Dopamine/Exploits/Terminus` (vendored from 34306/FilzaJailed27) |
| **Terminus profile** | exact build | 27.2 beta 2 | iPhone12,1 / 24B5089g | `terminus/krw/target_profile.m` row `iphone12,1-24B5089g` |
| **momentarius** | PPL bypass | 15.0 - 26.0.1 **+ 27.0 - 27.2.1** | A12, A13 | `Exploits/momentarius/Info.plist` (range + 24B5089g added) |
| **Terminus sandbox escape** | after krw | 27.0 - 27.2.1 | A13 | `Terminus.m` -> `krw_sandbox_issue_tokens(@[@"/", @"/private/var"])` + `sandbox_extension_consume` |

The Terminus static row came out of `kpf_derive_file()` over the 24B5089g
kernelcache, and `KRWTargetProfileCompareWithPatchfinder()` reports **0
mismatches** against that same kernelcache. At runtime the app repeats the
comparison from the device's own kernelcache (and prints
`KPF CHECK static row matches the patchfinder`) before the row is used.

## What changed vs. upstream Dopamine

1. **`Application/Dopamine/Exploits/Terminus/`** - new framework target:
   - `Terminus.m` - `exploit_init()`: `krw_init` (twice on `KRWStatusSlideStaged`),
     wires `gPrimitives.kreadbuf` / `kwritebuf` to `krw_kreadbuf` / `krw_kwritebuf`,
     `krwMinSafeReadSize = 0x20`, sets `gSystemInfo.kernelConstant.slide` from
     `krw_info()`, then runs the FilzaJailed27 sandbox escape and keeps the
     consumed sandbox-extension handles for the life of the app.
     `exploit_deinit()` deliberately does **not** call `krw_deinit`: Dopamine
     keeps using kread/kwrite after `cleanUpExploits` (root, trustcache,
     fakelib, launchd hook), so the ANE session must stay up.
   - `Info.plist` - `DPExploitType = Kernel`, priority 1100, A13 only, range
     27.0 - 27.2.1.
   - `terminus/` - the FilzaJailed27 Terminus engine byte for byte (krw, kpf,
     kaslr, libgrabkernel2, partial, the seven `.hwx` carriers, GPL-3.0
     `LICENSE.txt`), plus the `iphone12,1-24B5089g` static row.
2. **`momentarius/Info.plist`** - PPL bypass opened for 27.0 - 27.2.1 and build
   24B5089g (devices stay A12/A13). This is what lets `isSupported` return
   YES on arm64e: Dopamine requires a PPL bypass for every arm64e device.
3. **`DOEnvironmentManager.m`** - support string shows
   `iOS 15.0 - 18.7.1, 26.0 - 26.0.1, 27.0 - 27.2.1 (A12/A13, PPL)`.
4. **Rename** - app product `Slopamine.app`, display name `Slopamine`, bundle id
   `com.slopamine.slopamine`, preference plist `com.slopamine.slopamine.plist`,
   all `Localizable.strings` say Slopamine, `Application/Makefile` emits
   `Slopamine.ipa` / `Slopamine.tipa`. The Xcode scheme is still called
   `Dopamine` (the target kept its name so the project diff stays small).
   The update feed points at `slopamine/slopamine` (edit in
   `DOUIManager.m`); a missing repo just means "no updates".
5. **`.github/workflows/slopamine.yml`** - GitHub Actions build of
   `Slopamine.ipa`; ends with checks that `Terminus.framework` is embedded,
   its plist says `Kernel`, the app is `com.slopamine.slopamine` / Slopamine
   and that no `*.ipsw` exists in the workspace.
6. **`Scripts/add_terminus_xcode_target.py`** - the pbxproj surgery that added
   the Terminus framework target (sources, resources, embed, dependency).

## Build (GitHub Actions)

Push this repo (any branch; `slopamine` and `main` are wired) and run
**Actions -> "Slopamine: build Slopamine.ipa (no IPSW, ever)" -> Run workflow**.
The artifact is `Slopamine` with `Application/Slopamine.ipa` (and `.tipa`)
inside. The job is upstream Dopamine's macOS job plus the verify step; the
only downloads are Procursus packages, Theos, libarchive, the trustcache
helper and the two Procursus bootstrap tarballs `download_bootstraps.sh`
fetches (Sileo/Zebra), exactly like upstream.

## Build (local Mac with Xcode)

```sh
git clone --recursive <your fork>
cd <your fork>
brew install make libarchive
# Theos + procursus ldid as in the workflow, then:
gmake -j$(sysctl -n hw.logicalcpu) NIGHTLY=1
# -> Application/Slopamine.ipa
```

## Install / first run

1. Sideload `Slopamine.ipa` (TrollStore is best: then the kernelcache comes
   from the device's own preboot, otherwise the app downloads the kernelcache
   from Apple with libgrabkernel2 into `Documents/kernelcache` - that is the
   only "download", it is a kernelcache, not an IPSW).
2. Open Slopamine -> Jailbreak. The log shows `Exploiting Kernel (Terminus (default))`,
   then `Bypassing PPL (momentarius (default))`.
3. The Terminus sandbox escape runs inside `exploit_init`: it issues rw
   sandbox tokens for `/` and `/private/var`, consumes them, and the app can
   already write outside its container before `elevatePrivileges` finishes.
4. Expect the ANE KASLR step to take a while the first time (it downloads the
   kernelcache on the device, ~20 MB); if a run dies, reboot, wait ~2 min and
   try again.

## Known blocker on 27.2 beta 2: XPF's offset set

`gatherSystemInformation` (DOJailbreaker) runs XPF over the device's
kernelcache *before* any exploit. With XPF at the pinned submodule (9e12b8f)
and the 24B5089g kernelcache, three finders fail (reproduce with
`Tools/xpf-kernelcache-check`, output below):

- `translation` -> `kernelSymbol.cpu_ttep` (the kernel entry now lives in
  `__TEXT_BOOT_EXEC,__bootcode`; `xpf_find_start_first_cpu` reads it from
  `kernelTextSection` and gets 0)
- `trustcache` -> `kernelSymbol.ppl_trust_cache_rt`
- `physmap` -> `kernelSymbol.vm_first_phys`

`sandbox`, `struct`, `physrw` and `IOSurface` still resolve. On the phone
this shows up as `XPF failed with error: Set "translation" failed on
"kernelSymbol.cpu_ttep"` before Terminus runs - so the remaining work is an XPF
patch for 27.2b2 (finder patterns), not a Terminus change. The probe and the
addresses already collected are in `Tools/xpf-kernelcache-check/`.

## Honest status

Verified here, off-device:
- Terminus patchfinder derives the 24B5089g profile on iPhone12,1 and the new
  static row compares with **0 mismatches** (`profile_harness`).
- `project.pbxproj` parses, the Terminus target lists all 15 sources and 7
  `.hwx` resources, and the app links/embeds `Terminus.framework`.
- `Info.plist`s lint; workflow YAML parses.
- All Terminus sources pass clang syntax checks where the macOS SDK matches
  (the remaining errors are iOS-only: `x0` asm register, `os_proc_available_memory`,
  the `vm_statistics64` `_Static_assert` is for the iOS SDK layout).

Not verified here: an actual Xcode archive (this machine has CommandLineTools
only - the GitHub Actions job is the build), and the on-device run (no iPhone
here). A host build of XPF found the offset-set failures listed above, so this
build will stop at "XPF failed" on 27.2b2 until those finders are patched in
XPF. If the PPL step then misbehaves, the place to look is
`Exploits/momentarius` - its support list is extended, its code is untouched.

## License

Dopamine is MIT (see `LICENSE.md`); the vendored Terminus engine is GPL-3.0
(`Application/Dopamine/Exploits/Terminus/terminus/LICENSE.txt`). As a combined
work, builds of Slopamine containing Terminus are GPL-3.0. Credits: opa334
(Dopamine, XPF, kfd, ChOma), the Terminus team / 0xjohnny / ecc521, 34306
(FilzaJailed27), wh1te4ever, khanhduytran0, CrazyMind90, roootdev.
