.PHONY: all clean build_clean

all: Slopamine.ipa

Slopamine.ipa: build/Build/Products/Debug-iphoneos/Slopamine.app
	@echo Ad-Hoc signing Slopamine
	xattr -rc build/Build/Products/Debug-iphoneos/Slopamine.app
	ldid -SDopamine/Dopamine.entitlements build/Build/Products/Debug-iphoneos/Slopamine.app/Slopamine
	ldid -s build/Build/Products/Debug-iphoneos/Slopamine.app
	rm -rf Payload Slopamine.ipa
	mkdir Payload
	cp -r build/Build/Products/Debug-iphoneos/Slopamine.app Payload/Slopamine.app
	zip -Ar Slopamine.ipa Payload
	rm -rf Payload
	rm -rf Slopamine.tipa
	cp Slopamine.ipa Slopamine.tipa

ifeq ($(NIGHTLY), 1)
build/Build/Products/Debug-iphoneos/Slopamine.app: FORCE
	xcodebuild -scheme Dopamine -derivedDataPath build -destination 'generic/platform=iOS' CODE_SIGN_IDENTITY="" CODE_SIGNING_REQUIRED=NO GCC_PREPROCESSOR_DEFINITIONS='NIGHTLY=1 COMMIT_HASH=\"$(COMMIT_HASH)\"'
else
build/Build/Products/Debug-iphoneos/Slopamine.app: FORCE
	xcodebuild -scheme Dopamine -derivedDataPath build -destination 'generic/platform=iOS' CODE_SIGN_IDENTITY="" CODE_SIGNING_REQUIRED=NO
endif

clean:
	rm -rf build Payload Slopamine.ipa Slopamine.tipa

build_clean:
	rm -rf Payload build

FORCE: ;
