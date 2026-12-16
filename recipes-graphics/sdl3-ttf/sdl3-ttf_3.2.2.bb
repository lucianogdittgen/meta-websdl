SUMMARY = "TrueType font rendering library for SDL3"
HOMEPAGE = "https://github.com/libsdl-org/SDL_ttf"
SECTION = "libs"

LICENSE = "Zlib"
LIC_FILES_CHKSUM = "file://LICENSE.txt;md5=fbb0010b2f7cf6e8a13bcac1ef4d2455"

DEPENDS = "libsdl3 freetype"

SRC_URI = "https://github.com/libsdl-org/SDL_ttf/releases/download/release-${PV}/SDL3_ttf-${PV}.tar.gz"
SRC_URI[sha256sum] = "63547d58d0185c833213885b635a2c0548201cc8f301e6587c0be1a67e1e045d"

S = "${UNPACKDIR}/SDL3_ttf-${PV}"

UPSTREAM_CHECK_URI = "https://github.com/libsdl-org/SDL_ttf/releases"
UPSTREAM_CHECK_REGEX = "release-(?P<pver>\d+\.(\d*[02468])+(\.\d+)+)"

inherit cmake pkgconfig

EXTRA_OECMAKE = " \
    -DSDLTTF_VENDORED=OFF \
    -DSDLTTF_SAMPLES=OFF \
    -DSDLTTF_INSTALL_MAN=OFF \
    -DSDLTTF_PLUTOSVG=OFF \
"

PACKAGECONFIG ??= "harfbuzz"
PACKAGECONFIG[harfbuzz] = "-DSDLTTF_HARFBUZZ=ON,-DSDLTTF_HARFBUZZ=OFF,harfbuzz"

FILES:${PN} += "${datadir}/licenses/SDL3_ttf"

BBCLASSEXTEND = "native nativesdk"
