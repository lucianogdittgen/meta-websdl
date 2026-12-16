SUMMARY = "Image loading library for SDL3"
HOMEPAGE = "https://github.com/libsdl-org/SDL_image"
SECTION = "libs"

LICENSE = "Zlib"
LIC_FILES_CHKSUM = "file://LICENSE.txt;md5=df8f4d887d3997f6e9cf81bb7f43dbf7"

DEPENDS = "libsdl3"

SRC_URI = "https://github.com/libsdl-org/SDL_image/releases/download/release-${PV}/SDL3_image-${PV}.tar.gz"
SRC_URI[sha256sum] = "081f583c499b34e0b573d84b7e13cdb6f74328eb35510e1a38504f22a20f7ebb"

S = "${UNPACKDIR}/SDL3_image-${PV}"

UPSTREAM_CHECK_URI = "https://github.com/libsdl-org/SDL_image/releases"
UPSTREAM_CHECK_REGEX = "release-(?P<pver>\d+\.(\d*[02468])+(\.\d+)+)"

inherit cmake pkgconfig

# Decode through the system libpng and libjpeg-turbo, not the bundled stb
# decoders, and link them directly instead of dlopen()ing them.
EXTRA_OECMAKE = " \
    -DSDLIMAGE_VENDORED=OFF \
    -DSDLIMAGE_DEPS_SHARED=OFF \
    -DSDLIMAGE_BACKEND_STB=OFF \
    -DSDLIMAGE_SAMPLES=OFF \
    -DSDLIMAGE_TESTS=OFF \
    -DSDLIMAGE_INSTALL_MAN=OFF \
    -DSDLIMAGE_AVIF=OFF \
    -DSDLIMAGE_JXL=OFF \
    -DSDLIMAGE_SVG=OFF \
    -DSDLIMAGE_ANI=OFF \
    -DSDLIMAGE_GIF=OFF \
    -DSDLIMAGE_LBM=OFF \
    -DSDLIMAGE_PCX=OFF \
    -DSDLIMAGE_PNM=OFF \
    -DSDLIMAGE_QOI=OFF \
    -DSDLIMAGE_TGA=OFF \
    -DSDLIMAGE_XCF=OFF \
    -DSDLIMAGE_XPM=OFF \
    -DSDLIMAGE_XV=OFF \
"

PACKAGECONFIG ??= "png jpeg"
PACKAGECONFIG[png] = "-DSDLIMAGE_PNG=ON -DSDLIMAGE_PNG_LIBPNG=ON -DSDLIMAGE_PNG_SHARED=OFF,-DSDLIMAGE_PNG=OFF,libpng"
PACKAGECONFIG[jpeg] = "-DSDLIMAGE_JPG=ON -DSDLIMAGE_JPG_SHARED=OFF,-DSDLIMAGE_JPG=OFF,jpeg"
PACKAGECONFIG[tiff] = "-DSDLIMAGE_TIF=ON -DSDLIMAGE_TIF_SHARED=OFF,-DSDLIMAGE_TIF=OFF,tiff"
PACKAGECONFIG[webp] = "-DSDLIMAGE_WEBP=ON -DSDLIMAGE_WEBP_SHARED=OFF,-DSDLIMAGE_WEBP=OFF,libwebp"

FILES:${PN} += "${datadir}/licenses/SDL3_image"

BBCLASSEXTEND = "native nativesdk"
