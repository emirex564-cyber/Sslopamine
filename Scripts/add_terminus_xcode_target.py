#!/usr/bin/env python3
"""Add the Terminus exploit framework target to Dopamine.xcodeproj.

Idempotent: does nothing when the Terminus target is already in the project.
Run from anywhere: python3 Scripts/add_terminus_xcode_target.py
"""
import hashlib
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PBX = os.path.join(ROOT, "Application", "Dopamine.xcodeproj", "project.pbxproj")
EXPLOITS = os.path.join(ROOT, "Application", "Dopamine", "Exploits", "Terminus")

def gid(key):
    return hashlib.md5(("slopamine:" + key).encode()).hexdigest()[:24].upper()

SOURCES = [
    ("Terminus.m", "sourcecode.c.objc"),
    ("terminus/krw/krw.m", "sourcecode.c.objc"),
    ("terminus/krw/krw_api.m", "sourcecode.c.objc"),
    ("terminus/krw/transport.m", "sourcecode.c.objc"),
    ("terminus/krw/hwx_layout.m", "sourcecode.c.objc"),
    ("terminus/krw/target_profile.m", "sourcecode.c.objc"),
    ("terminus/krw/libkrw_conformance.m", "sourcecode.c.objc"),
    ("terminus/krw/sandbox_token.m", "sourcecode.c.objc"),
    ("terminus/third_party/libgrabkernel2/src/appledb.m", "sourcecode.c.objc"),
    ("terminus/third_party/libgrabkernel2/src/grabkernel.m", "sourcecode.c.objc"),
    ("terminus/third_party/libgrabkernel2/src/utils.m", "sourcecode.c.objc"),
    ("terminus/third_party/partial/src/partial.m", "sourcecode.c.objc"),
    ("terminus/kaslr/kaslr_slide.c", "sourcecode.c.c"),
    ("terminus/kaslr/leak.c", "sourcecode.c.c"),
    ("terminus/kpf/kpf.c", "sourcecode.c.c"),
]
RESOURCES = [
    "terminus/resources/read_h12_template.hwx",
    "terminus/resources/read_template.hwx",
    "terminus/resources/write_exact6_template.hwx",
    "terminus/resources/write_max_template.hwx",
    "terminus/resources/zero_h12_template.hwx",
    "terminus/resources/zero_h18_template.hwx",
    "terminus/resources/zero_template.hwx",
]

TARGET = gid("target")
PRODUCT = gid("product")
GROUP = gid("group")
CONFIG_LIST = gid("configlist")
CFG_DEBUG = gid("cfg-debug")
CFG_RELEASE = gid("cfg-release")
PH_SOURCES = gid("phase-sources")
PH_FRAMEWORKS = gid("phase-frameworks")
PH_RESOURCES = gid("phase-resources")
DEP = gid("dependency")
PROXY = gid("proxy")
BF_FW = gid("bf-framework")
BF_EMBED = gid("bf-embed")

def name_of(path):
    return os.path.basename(path)

def build_config(name):
    settings = """CODE_SIGN_STYLE = Automatic;
				CLANG_ENABLE_MODULES = YES;
				CLANG_ENABLE_OBJC_ARC = YES;
				CURRENT_PROJECT_VERSION = 1;
				DEFINES_MODULE = YES;
				DEVELOPMENT_TEAM = "";
				DYLIB_COMPATIBILITY_VERSION = 1;
				DYLIB_CURRENT_VERSION = 1;
				DYLIB_INSTALL_NAME_BASE = "@rpath";
				ENABLE_MODULE_VERIFIER = NO;
				ENABLE_USER_SCRIPT_SANDBOXING = NO;
				GCC_PREPROCESSOR_DEFINITIONS = (
					"$(inherited)",
					"grab_kernelcache=terminus_grab_kernelcache",
				);
				GENERATE_INFOPLIST_FILE = YES;
				HEADER_SEARCH_PATHS = (
					"$(SRCROOT)/../BaseBin/.include",
					"$(SRCROOT)/Dopamine/Exploits/Terminus",
					"$(SRCROOT)/Dopamine/Exploits/Terminus/terminus/krw",
					"$(SRCROOT)/Dopamine/Exploits/Terminus/terminus/kaslr",
					"$(SRCROOT)/Dopamine/Exploits/Terminus/terminus/kpf",
					"$(SRCROOT)/Dopamine/Exploits/Terminus/terminus/third_party/libgrabkernel2/include",
					"$(SRCROOT)/Dopamine/Exploits/Terminus/terminus/third_party/partial/include",
				);
				INFOPLIST_FILE = "$(SRCROOT)/Dopamine/Exploits/Terminus/Info.plist";
				INFOPLIST_KEY_CFBundleDisplayName = Terminus;
				INFOPLIST_KEY_NSHumanReadableCopyright = "";
				INSTALL_PATH = "$(LOCAL_LIBRARY_DIR)/Frameworks";
				IPHONEOS_DEPLOYMENT_TARGET = 15.0;
				LD_RUNPATH_SEARCH_PATHS = (
					"$(inherited)",
					"@executable_path/Frameworks",
					"@loader_path/Frameworks",
				);
				MARKETING_VERSION = 1.0;
				MODULE_VERIFIER_SUPPORTED_LANGUAGES = "objective-c objective-c++";
				MODULE_VERIFIER_SUPPORTED_LANGUAGE_STANDARDS = "gnu17 gnu++20";
				OTHER_LDFLAGS = (
					"$(inherited)",
					"-lcompression",
					"-lz",
				);
				PRODUCT_BUNDLE_IDENTIFIER = com.slopamine.terminus;
				PRODUCT_NAME = "$(TARGET_NAME)";
				SKIP_INSTALL = YES;
				STRING_CATALOG_GENERATE_SYMBOLS = YES;
				SWIFT_EMIT_LOC_STRINGS = YES;
				TARGETED_DEVICE_FAMILY = "1,2";
				VERSIONING_SYSTEM = "apple-generic";
				VERSION_INFO_PREFIX = "";"""
    return """		%s /* %s */ = {
			isa = XCBuildConfiguration;
			buildSettings = {
				%s
			};
			name = %s;
		};
""" % (CFG_DEBUG if name == "Debug" else CFG_RELEASE, name, settings, name)

def main():
    s = open(PBX).read()
    if ("/* Terminus */ = {\n\t\t\tisa = PBXNativeTarget" in s):
        print("Terminus target already present; nothing to do")
        return 0
    missing = [p for p, _ in SOURCES] + RESOURCES
    missing = [p for p in missing if not os.path.exists(os.path.join(EXPLOITS, p))]
    if missing:
        print("missing files:\n  " + "\n  ".join(missing))
        return 1

    # --- PBXBuildFile lines -------------------------------------------------
    bf_lines = []
    for path, _ in SOURCES:
        bf_lines.append("\t\t%s /* %s in Sources */ = {isa = PBXBuildFile; fileRef = %s /* %s */; };\n" % (
            gid("bf-" + path), name_of(path), gid("fr-" + path), name_of(path)))
    for path in RESOURCES:
        bf_lines.append("\t\t%s /* %s in Resources */ = {isa = PBXBuildFile; fileRef = %s /* %s */; };\n" % (
            gid("bf-" + path), name_of(path), gid("fr-" + path), name_of(path)))
    bf_lines.append("\t\t%s /* Terminus.framework in Frameworks */ = {isa = PBXBuildFile; fileRef = %s /* Terminus.framework */; };\n" % (BF_FW, PRODUCT))
    bf_lines.append("\t\t%s /* Terminus.framework in Embed Frameworks */ = {isa = PBXBuildFile; fileRef = %s /* Terminus.framework */; settings = {ATTRIBUTES = (CodeSignOnCopy, RemoveHeadersOnCopy, ); }; };\n" % (BF_EMBED, PRODUCT))

    # --- PBXFileReference lines ---------------------------------------------
    fr_lines = []
    for path, ftype in SOURCES:
        fr_lines.append("\t\t%s /* %s */ = {isa = PBXFileReference; lastKnownFileType = %s; path = \"%s\"; sourceTree = \"<group>\"; };\n" % (
            gid("fr-" + path), name_of(path), ftype, path))
    for path in RESOURCES:
        fr_lines.append("\t\t%s /* %s */ = {isa = PBXFileReference; lastKnownFileType = file; path = \"%s\"; sourceTree = \"<group>\"; };\n" % (
            gid("fr-" + path), name_of(path), path))
    fr_lines.append("\t\t%s /* Terminus.framework */ = {isa = PBXFileReference; explicitFileType = wrapper.framework; includeInIndex = 0; path = Terminus.framework; sourceTree = BUILT_PRODUCTS_DIR; };\n" % PRODUCT)

    # --- Terminus group ------------------------------------------------------
    children = "".join("\t\t\t\t%s /* %s */,\n" % (gid("fr-" + p), name_of(p)) for p, _ in SOURCES)
    children += "".join("\t\t\t\t%s /* %s */,\n" % (gid("fr-" + p), name_of(p)) for p in RESOURCES)
    group_block = """		%s /* Terminus */ = {
			isa = PBXGroup;
			children = (
%s			);
			path = Terminus;
			sourceTree = "<group>";
		};
""" % (GROUP, children)

    target_block = """		%s /* Terminus */ = {
			isa = PBXNativeTarget;
			buildConfigurationList = %s /* Build configuration list for PBXNativeTarget "Terminus" */;
			buildPhases = (
				%s /* Sources */,
				%s /* Frameworks */,
				%s /* Resources */,
			);
			buildRules = (
			);
			dependencies = (
			);
			name = Terminus;
			productName = Terminus;
			productReference = %s /* Terminus.framework */;
			productType = "com.apple.product-type.framework";
		};
""" % (TARGET, CONFIG_LIST, PH_SOURCES, PH_FRAMEWORKS, PH_RESOURCES, PRODUCT)

    phases = """		%s /* Sources */ = {
			isa = PBXSourcesBuildPhase;
			buildActionMask = 2147483647;
			files = (
%s			);
			runOnlyForDeploymentPostprocessing = 0;
		};
		%s /* Frameworks */ = {
			isa = PBXFrameworksBuildPhase;
			buildActionMask = 2147483647;
			files = (
			);
			runOnlyForDeploymentPostprocessing = 0;
		};
		%s /* Resources */ = {
			isa = PBXResourcesBuildPhase;
			buildActionMask = 2147483647;
			files = (
%s			);
			runOnlyForDeploymentPostprocessing = 0;
		};
""" % (PH_SOURCES,
       "".join("\t\t\t\t%s /* %s in Sources */,\n" % (gid("bf-" + p), name_of(p)) for p, _ in SOURCES),
       PH_FRAMEWORKS,
       PH_RESOURCES,
       "".join("\t\t\t\t%s /* %s in Resources */,\n" % (gid("bf-" + p), name_of(p)) for p in RESOURCES))

    proxy_dep = """		%s /* PBXContainerItemProxy */ = {
			isa = PBXContainerItemProxy;
			containerPortal = 8C71980D2ABF0E82003C6658 /* Project object */;
			proxyType = 1;
			remoteGlobalIDString = %s;
			remoteInfo = Terminus;
		};
		%s /* PBXTargetDependency */ = {
			isa = PBXTargetDependency;
			target = %s /* Terminus */;
			targetProxy = %s /* PBXContainerItemProxy */;
		};
""" % (PROXY, TARGET, DEP, TARGET, PROXY)

    cfg_list = """		%s /* Build configuration list for PBXNativeTarget "Terminus" */ = {
			isa = XCConfigurationList;
			buildConfigurations = (
				%s /* Debug */,
				%s /* Release */,
			);
			defaultConfigurationIsVisible = 0;
			defaultConfigurationName = Release;
		};
""" % (CONFIG_LIST, CFG_DEBUG, CFG_RELEASE)

    def insert_after(anchor, text):
        nonlocal s
        assert s.count(anchor) == 1, ("anchor not unique", anchor, s.count(anchor))
        s = s.replace(anchor, anchor + text)

    insert_after("/* Begin PBXBuildFile section */\n", "".join(bf_lines))
    insert_after("/* Begin PBXFileReference section */\n", "".join(fr_lines))
    insert_after("/* Begin PBXContainerItemProxy section */\n", proxy_dep.split("\t\t%s /* PBXTargetDependency */" % DEP)[0])
    insert_after("/* Begin PBXTargetDependency section */\n", "\t\t%s /* PBXTargetDependency */ = {\n\t\t\tisa = PBXTargetDependency;\n\t\t\ttarget = %s /* Terminus */;\n\t\t\ttargetProxy = %s /* PBXContainerItemProxy */;\n\t\t};\n" % (DEP, TARGET, PROXY))
    insert_after("/* Begin PBXGroup section */\n", group_block)
    insert_after("/* Begin PBXNativeTarget section */\n", target_block)
    insert_after("/* Begin PBXResourcesBuildPhase section */\n", phases.split("\t\t%s /* Sources */" % PH_SOURCES)[0] if False else "")
    # phase blocks go into three different sections
    src_block = phases.split("		%s /* Frameworks */" % PH_FRAMEWORKS)[0]
    res_block = "		%s /* Resources */ = {\n			isa = PBXResourcesBuildPhase;\n			buildActionMask = 2147483647;\n			files = (\n%s			);\n			runOnlyForDeploymentPostprocessing = 0;\n		};\n" % (
        PH_RESOURCES, "".join("\t\t\t\t%s /* %s in Resources */,\n" % (gid("bf-" + p), name_of(p)) for p in RESOURCES))
    fw_block = "		%s /* Frameworks */ = {\n			isa = PBXFrameworksBuildPhase;\n			buildActionMask = 2147483647;\n			files = (\n			);\n			runOnlyForDeploymentPostprocessing = 0;\n		};\n" % PH_FRAMEWORKS
    insert_after("/* Begin PBXSourcesBuildPhase section */\n", src_block)
    insert_after("/* Begin PBXFrameworksBuildPhase section */\n", fw_block)
    insert_after("/* Begin PBXResourcesBuildPhase section */\n", res_block)
    insert_after("/* Begin XCBuildConfiguration section */\n", build_config("Debug") + build_config("Release"))
    insert_after("/* Begin XCConfigurationList section */\n", cfg_list)

    # --- wire into the app target / project --------------------------------
    # Exploits group child
    anchor = "\t\t8C7198322ABF130A003C6658 /* Exploits */ = {\n\t\t\tisa = PBXGroup;\n\t\t\tchildren = (\n"
    insert_after(anchor, "\t\t\t\t%s /* Terminus */,\n" % GROUP)
    # Products group child
    anchor = "\t\t\t\t3165CFCF3020A516002737DA /* Titan.framework */,\n"
    insert_after(anchor, "\t\t\t\t%s /* Terminus.framework */,\n" % PRODUCT)
    # app target dependencies
    app = s.find("8C7198142ABF0E82003C6658 /* Dopamine */ = {\n\t\t\tisa = PBXNativeTarget;")
    assert app > 0
    dep_anchor = "\t\t\tdependencies = (\n"
    i = s.find(dep_anchor, app)
    s = s[:i + len(dep_anchor)] + "\t\t\t\t%s /* PBXTargetDependency */,\n" % DEP + s[i + len(dep_anchor):]
    # app Frameworks phase
    fw_phase = "8C7198122ABF0E82003C6658 /* Frameworks */ = {\n\t\t\tisa = PBXFrameworksBuildPhase;\n\t\t\tbuildActionMask = 2147483647;\n\t\t\tfiles = (\n"
    insert_after(fw_phase, "\t\t\t\t%s /* Terminus.framework in Frameworks */,\n" % BF_FW)
    # app Embed Frameworks phase
    emb = "8CDD07AE2B4F619000A32B61 /* Embed Frameworks */ = {\n\t\t\tisa = PBXCopyFilesBuildPhase;\n\t\t\tbuildActionMask = 2147483647;\n\t\t\tdstPath = \"\";\n\t\t\tdstSubfolderSpec = 10;\n\t\t\tfiles = (\n"
    insert_after(emb, "\t\t\t\t%s /* Terminus.framework in Embed Frameworks */,\n" % BF_EMBED)
    # project targets list
    anchor = "\t\t\t\t3165CFCE3020A516002737DA /* Titan */,\n\t\t\t);"
    insert_after(anchor.split("\n\t\t\t);")[0] + "\n", "\t\t\t\t%s /* Terminus */,\n" % TARGET)
    # TargetAttributes
    anchor = "\t\t\t\t\t3165CFCE3020A516002737DA = {\n\t\t\t\t\t\tCreatedOnToolsVersion = 26.1;\n\t\t\t\t\t};\n"
    insert_after(anchor, "\t\t\t\t\t%s = {\n\t\t\t\t\t\tCreatedOnToolsVersion = 26.2;\n\t\t\t\t\t};\n" % TARGET)

    open(PBX, "w").write(s)
    print("patched", PBX)
    return 0

if __name__ == "__main__":
    sys.exit(main())
