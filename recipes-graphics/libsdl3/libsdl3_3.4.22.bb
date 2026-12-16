SUMMARY = "Simple DirectMedia Layer, version 3"
DESCRIPTION = "Simple DirectMedia Layer is a cross-platform library \
providing low level access to video, input, audio and 3D hardware. \
This recipe is tuned for full-screen KMS/DRM devices without a display server."
HOMEPAGE = "https://www.libsdl.org"
BUGTRACKER = "https://github.com/libsdl-org/SDL/issues"
SECTION = "libs"

LICENSE = "Zlib & BSD-2-Clause"
LIC_FILES_CHKSUM = "\
    file://LICENSE.txt;md5=036a54229112040a743509a86b30c80c \
    file://src/hidapi/LICENSE.txt;md5=7c3949a631240cb6c31c50f3eb696077 \
    file://src/hidapi/LICENSE-bsd.txt;md5=b5fa085ce0926bb50d0621620a82361f \
    file://src/video/yuv2rgb/LICENSE;md5=79f8f3418d91531e05f0fc94ca67e071 \
"

SRC_URI = " \
    https://github.com/libsdl-org/SDL/releases/download/release-${PV}/SDL3-${PV}.tar.gz \
    file://0001-evdev-don-t-crash-setting-VT-switch-callbacks-when-e.patch \
"
SRC_URI[sha256sum] = "60311d7eb782ba4db8dcf29c01c25e04071973a464a31dd96016dcdbe3ec9427"

S = "${UNPACKDIR}/SDL3-${PV}"

UPSTREAM_CHECK_URI = "https://github.com/libsdl-org/SDL/releases"
UPSTREAM_CHECK_REGEX = "release-(?P<pver>\d+\.(\d*[02468])+(\.\d+)+)"

inherit cmake pkgconfig

CVE_PRODUCT = "simple_directmedia_layer sdl"

# SDL_UNIX_CONSOLE_BUILD acknowledges that a KMS/DRM-only build (no X11,
# no Wayland) is intended.
#
# Link every enabled backend directly instead of dlopen()ing it at run
# time, so the packaging sees the real run-time dependencies.
EXTRA_OECMAKE = " \
    -DSDL_DEPS_SHARED=OFF \
    -DSDL_STATIC=OFF \
    -DSDL_SHARED=ON \
    -DSDL_TESTS=OFF \
    -DSDL_TEST_LIBRARY=OFF \
    -DSDL_EXAMPLES=OFF \
    -DSDL_INSTALL_DOCS=OFF \
    -DSDL_RPATH=OFF \
    -DSDL_PTHREADS=ON \
    -DSDL_OSS=OFF \
    -DSDL_SNDIO=OFF \
    -DSDL_DISKAUDIO=OFF \
    -DSDL_RPI=OFF \
    -DSDL_ROCKCHIP=OFF \
    -DSDL_VIVANTE=OFF \
    -DSDL_OPENVR=OFF \
    -DSDL_LIBURING=OFF \
    -DSDL_IBUS=OFF \
    -DSDL_FRIBIDI=OFF \
    -DSDL_LIBTHAI=OFF \
    -DSDL_HIDAPI_LIBUSB=OFF \
    -DSDL_DUMMYVIDEO=ON \
    -DSDL_OFFSCREEN=ON \
    ${@'' if bb.utils.contains_any('PACKAGECONFIG', 'x11 wayland', True, False, d) else '-DSDL_UNIX_CONSOLE_BUILD=ON'} \
"

# KMS/DRM with GLES2 is what WebSDL needs on a device; every other
# backend is opt-in.
PACKAGECONFIG ??= " \
    kmsdrm \
    ${@bb.utils.contains('DISTRO_FEATURES', 'opengl', 'gles2', '', d)} \
    ${@bb.utils.filter('DISTRO_FEATURES', 'alsa pulseaudio pipewire x11 wayland vulkan', d)} \
    ${@bb.utils.contains('DISTRO_FEATURES', 'systemd', 'udev', '', d)} \
    ${@bb.utils.contains('TUNE_FEATURES', 'neon', 'arm-neon', '', d)} \
"
PACKAGECONFIG:class-native ??= "x11"

PACKAGECONFIG[alsa] = "-DSDL_ALSA=ON -DSDL_ALSA_SHARED=OFF,-DSDL_ALSA=OFF,alsa-lib"
PACKAGECONFIG[arm-neon] = "-DSDL_ARMNEON=ON,-DSDL_ARMNEON=OFF"
PACKAGECONFIG[dbus] = "-DSDL_DBUS=ON,-DSDL_DBUS=OFF,dbus"
PACKAGECONFIG[gles2] = "-DSDL_OPENGLES=ON,-DSDL_OPENGLES=OFF,virtual/egl virtual/libgles2"
PACKAGECONFIG[jack] = "-DSDL_JACK=ON -DSDL_JACK_SHARED=OFF,-DSDL_JACK=OFF,jack"
PACKAGECONFIG[kmsdrm] = "-DSDL_KMSDRM=ON -DSDL_KMSDRM_SHARED=OFF,-DSDL_KMSDRM=OFF,libdrm virtual/libgbm"
PACKAGECONFIG[opengl] = "-DSDL_OPENGL=ON,-DSDL_OPENGL=OFF,virtual/libgl"
PACKAGECONFIG[pipewire] = "-DSDL_PIPEWIRE=ON -DSDL_PIPEWIRE_SHARED=OFF,-DSDL_PIPEWIRE=OFF,pipewire"
PACKAGECONFIG[pulseaudio] = "-DSDL_PULSEAUDIO=ON -DSDL_PULSEAUDIO_SHARED=OFF,-DSDL_PULSEAUDIO=OFF,pulseaudio"
# SDL dlopen()s libudev too, so its run-time dependency is explicit.
PACKAGECONFIG[udev] = "-DSDL_LIBUDEV=ON,-DSDL_LIBUDEV=OFF,udev,libudev"
PACKAGECONFIG[vulkan] = "-DSDL_VULKAN=ON -DSDL_RENDER_VULKAN=ON,-DSDL_VULKAN=OFF -DSDL_RENDER_VULKAN=OFF -DSDL_RENDER_GPU=OFF"
PACKAGECONFIG[wayland] = "-DSDL_WAYLAND=ON -DSDL_WAYLAND_SHARED=OFF -DSDL_WAYLAND_LIBDECOR=OFF,-DSDL_WAYLAND=OFF,wayland-native wayland wayland-protocols libxkbcommon"
PACKAGECONFIG[x11] = "-DSDL_X11=ON -DSDL_X11_SHARED=OFF,-DSDL_X11=OFF,virtual/libx11 libxext libxrandr libxrender libxcursor libxfixes libxi libxscrnsaver"

# SDL dlopen()s libEGL and libGLESv2 instead of linking them, so the
# packaging cannot see that dependency. These are the provider-neutral
# names (Mesa's packages RPROVIDE them and pull in the GPU driver).
RDEPENDS:${PN}:append:class-target = " \
    ${@bb.utils.contains('PACKAGECONFIG', 'gles2', 'libegl libgles2', '', d)} \
"

FILES:${PN} += "${datadir}/licenses/SDL3"

BBCLASSEXTEND = "native nativesdk"
