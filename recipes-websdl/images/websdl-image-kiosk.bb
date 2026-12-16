SUMMARY = "Kiosk Image: a device that shows one Page through the WebSDL Launcher"
LICENSE = "MIT"

IMAGE_INSTALL = " \
    packagegroup-core-boot \
    packagegroup-websdl \
    ${CORE_IMAGE_EXTRA_INSTALL} \
"

IMAGE_LINGUAS = ""

inherit core-image

REQUIRED_DISTRO_FEATURES = "opengl"
inherit features_check
