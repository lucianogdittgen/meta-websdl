SUMMARY = "WebSDL: Launcher, Engine and their run-time needs"

inherit packagegroup features_check

# The Launcher needs it (ADR 0003); say so here too, for images that add
# the packagegroup.
REQUIRED_DISTRO_FEATURES = "opengl"

RDEPENDS:${PN} = " \
    websdl-launcher \
    liberation-fonts \
"

