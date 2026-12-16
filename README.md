# meta-websdl

OpenEmbedded / Yocto Project layer for **WebSDL**, a lightweight web engine
for embedded kiosk and HMI displays, written in C on SDL3. It fills the role
meta-webkit fills (engine, cog-like launcher, kiosk image) for Pages written
to run on it, not for browsing the open web.

- Terminology: [GLOSSARY.md](GLOSSARY.md)
- Decisions: [docs/adr/](docs/adr/)
- Engine source: https://github.com/lucianogdittgen/websdl

## Dependencies

- openembedded-core (`wrynose`)

A device needs the `opengl` distro feature and a Mesa GPU driver
(etnaviv on i.MX6 with the mainline BSP). The Launcher, `packagegroup-websdl`
and the Kiosk Image require `opengl`: without it they fail to build with a
message naming the missing distro feature, as does any image that installs
the packagegroup.

## Where the GPU stack comes from

The Engine draws through GLES2 on the device's GPU (ADR 0003). When the
`opengl` distro feature is set, libsdl3 is built with EGL/GLES2 and its
package depends on the provider-neutral `libegl` and `libgles2`. Mesa
provides both and brings in the GPU driver your BSP selects. So the GPU
stack reaches an image through libsdl3's run-time dependencies, not through
`packagegroup-websdl`, and your BSP must provide a Mesa driver for the
device's GPU.

## Contents

| Recipe | What it is |
|---|---|
| `websdl` | libwebsdl, the Engine |
| `websdl-launcher` | Fullscreen Launcher, with systemd unit / init script |
| `packagegroup-websdl` | Launcher and fonts; the Engine and GPU stack come in as dependencies |
| `websdl-image-kiosk` | Kiosk Image |
| `libsdl3`, `sdl3-ttf`, `sdl3-image` | SDL3 and its font/image libraries |
| `lexbor` | HTML/CSS parser, DOM and selectors |
| `quickjs-ng` | JavaScript engine |

## Adding the layer

    bitbake-layers add-layer ../sources/meta-websdl

## Running the Launcher

The service reads its arguments from `/etc/default/websdl-launcher`
(`WEBSDL_LAUNCHER_ARGS`). Run it by hand, with the service stopped, as:

    SDL_VIDEO_DRIVER=kmsdrm websdl-launcher

## Tests

Build-time checks of what the Kiosk Image contains, and that it, the
Launcher and the packagegroup refuse to build without the `opengl` distro
feature, are oe-selftest cases:

    oe-selftest -r websdl

oe-selftest refuses a build directory that inherits buildhistory or sets
`SANITY_TESTED_DISTROS`. If your distro does either, run it from a build
directory whose `local.conf` adds `INHERIT:remove = "buildhistory"` and
`SANITY_TESTED_DISTROS = ""`.

Runtime checks of the Launcher service run with testimage on a board
booted from the Kiosk Image (systemd only), for example in `local.conf`:

    IMAGE_CLASSES += "testimage"
    TEST_TARGET = "simpleremote"
    TEST_TARGET_IP = "<board address>"
    TEST_SERVER_IP = "<build host address>"
    TEST_SUITES = "ping ssh websdl"

and then:

    bitbake websdl-image-kiosk -c testimage

## License

MIT, see [COPYING.MIT](COPYING.MIT).
