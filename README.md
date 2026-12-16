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
(etnaviv on i.MX6 with the mainline BSP).

## Contents

| Recipe | What it is |
|---|---|
| `websdl` | libwebsdl, the Engine |
| `websdl-launcher` | Fullscreen Launcher, with systemd unit / init script |
| `packagegroup-websdl` | Launcher, fonts and GPU driver |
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

## License

MIT, see [COPYING.MIT](COPYING.MIT).
