SUMMARY = "Small, embeddable JavaScript engine (QuickJS-ng)"
DESCRIPTION = "QuickJS-ng is an actively maintained fork of Fabrice \
Bellard's QuickJS: a small, embeddable ES2023+ JavaScript engine."
HOMEPAGE = "https://quickjs-ng.github.io/quickjs/"
BUGTRACKER = "https://github.com/quickjs-ng/quickjs/issues"
SECTION = "libs"

LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=7d9f1f9af65f3cca7f8bcc065cc4c4e3"

SRC_URI = "git://github.com/quickjs-ng/quickjs.git;protocol=https;branch=master;tag=v${PV}"
SRCREV = "d7215b0ad3fc2c562e8317fd9bca058fd4863804"

inherit cmake pkgconfig

EXTRA_OECMAKE = " \
    -DBUILD_SHARED_LIBS=ON \
    -DQJS_ENABLE_INSTALL=ON \
    -DQJS_BUILD_EXAMPLES=OFF \
    -DQJS_BUILD_WERROR=OFF \
"

# Upstream ships only a CMake package; add a pkg-config file so that
# Meson and autotools users find the library the usual way.
do_install:append() {
    install -d ${D}${libdir}/pkgconfig
    cat > ${D}${libdir}/pkgconfig/qjs.pc <<PC
prefix=${prefix}
libdir=${libdir}
includedir=${includedir}

Name: qjs
Description: QuickJS-ng JavaScript engine
Version: ${PV}
Libs: -L\${libdir} -lqjs
Libs.private: -lm -lpthread
Cflags: -I\${includedir}
PC
    # Upstream installs its examples as documentation; they are not needed.
    rm -rf ${D}${docdir}/quickjs/examples
}

PACKAGES =+ "${PN}-tools"
FILES:${PN}-tools = "${bindir}/qjs ${bindir}/qjsc"

BBCLASSEXTEND = "native nativesdk"
