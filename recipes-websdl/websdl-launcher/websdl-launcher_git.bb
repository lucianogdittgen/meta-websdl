SUMMARY = "WebSDL Launcher: shows one Page fullscreen on a device"
DESCRIPTION = "websdl-launcher is the WebSDL counterpart of cog: it runs \
the WebSDL Engine fullscreen on KMS/DRM, without a display server."
SECTION = "graphics"

require recipes-websdl/websdl/websdl.inc

DEPENDS = "websdl libsdl3"

SRC_URI += " \
    file://websdl-launcher.service \
    file://websdl-launcher.init \
    file://websdl-launcher.default \
"

inherit systemd update-rc.d useradd features_check

# SDL3's KMSDRM driver presents only through GBM and EGL, so without a GL
# stack the Launcher can't draw (ADR 0003).
REQUIRED_DISTRO_FEATURES = "opengl"

EXTRA_OEMESON = "-Dlibrary=false -Dlauncher=true"

do_install:append() {
    install -d ${D}${sysconfdir}/default
    install -m 0644 ${UNPACKDIR}/websdl-launcher.default ${D}${sysconfdir}/default/websdl-launcher

    if ${@bb.utils.contains('DISTRO_FEATURES', 'systemd', 'true', 'false', d)}; then
        install -d ${D}${systemd_system_unitdir}
        install -m 0644 ${UNPACKDIR}/websdl-launcher.service ${D}${systemd_system_unitdir}
        sed -i -e 's,@BINDIR@,${bindir},g' -e 's,@SYSCONFDIR@,${sysconfdir},g' \
            ${D}${systemd_system_unitdir}/websdl-launcher.service
    fi

    if ${@bb.utils.contains('DISTRO_FEATURES', 'sysvinit', 'true', 'false', d)}; then
        install -d ${D}${sysconfdir}/init.d
        install -m 0755 ${UNPACKDIR}/websdl-launcher.init ${D}${sysconfdir}/init.d/websdl-launcher
        sed -i -e 's,@BINDIR@,${bindir},g' -e 's,@SYSCONFDIR@,${sysconfdir},g' \
            ${D}${sysconfdir}/init.d/websdl-launcher
    fi
}

SYSTEMD_SERVICE:${PN} = "websdl-launcher.service"

INITSCRIPT_NAME = "websdl-launcher"
INITSCRIPT_PARAMS = "defaults 90 10"

# The Launcher runs unprivileged; access to the display and input devices
# comes from the video, render and input groups.
USERADD_PACKAGES = "${PN}"
USERADD_PARAM:${PN} = "--system --no-create-home --home-dir /nonexistent \
    --shell /sbin/nologin --user-group websdl"

CONFFILES:${PN} = "${sysconfdir}/default/websdl-launcher"
