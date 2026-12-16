SUMMARY = "Fast, spec-compliant HTML and CSS parsing library in C"
DESCRIPTION = "lexbor provides an HTML5 parser, a DOM, a CSS parser and a \
CSS selector engine, all written in plain C with no dependencies."
HOMEPAGE = "https://lexbor.com"
BUGTRACKER = "https://github.com/lexbor/lexbor/issues"
SECTION = "libs"

LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENSE;md5=491f80b0059a717943433c352708bc7a"

SRC_URI = "git://github.com/lexbor/lexbor.git;protocol=https;branch=release/${PV};tag=v${PV}"
SRCREV = "7e278c0188489bfce6b71ced0cc900cbb31e6244"

inherit cmake pkgconfig

EXTRA_OECMAKE = " \
    -DLEXBOR_BUILD_SHARED=ON \
    -DLEXBOR_BUILD_STATIC=OFF \
    -DLEXBOR_BUILD_SEPARATELY=OFF \
    -DLEXBOR_BUILD_EXAMPLES=OFF \
    -DLEXBOR_BUILD_TESTS=OFF \
    -DLEXBOR_BUILD_UTILS=OFF \
    -DLEXBOR_BUILD_BENCHMARKS=OFF \
"

BBCLASSEXTEND = "native nativesdk"
