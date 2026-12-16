SUMMARY = "WebSDL Engine: a lightweight web engine for kiosk and HMI displays"
DESCRIPTION = "libwebsdl loads, lays out, scripts and draws Pages written \
in a documented subset of HTML, CSS and JavaScript, using SDL3."
SECTION = "libs"

require websdl.inc

DEPENDS = "libsdl3"

EXTRA_OEMESON = "-Dlibrary=true -Dlauncher=false"
