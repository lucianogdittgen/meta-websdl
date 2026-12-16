# GLES2 through Mesa on the device from day one

We first planned software rendering to a KMS dumb buffer, with GLES2 as a later option. But SDL3's KMSDRM video driver only presents windows through GBM and EGL, so even its "software" renderer needs a working GL stack. The options were softpipe (too slow on Cortex-A9), patching SDL3 to add dumb-buffer framebuffers (a patch we would carry forever), or bypassing SDL's video layer. We chose Mesa with the device's real GPU driver (etnaviv on i.MX6) and SDL_Renderer's GLES2 backend from the first milestone.

## Consequences

- Kiosk Images pull in Mesa (about 20-30 MB of rootfs) and depend on the BSP's GPU driver working.
- Headless golden-image tests still use SDL's software renderer with the offscreen video driver, so tests need no GPU. Small differences between the GPU output and the reference images are expected and must be tolerated by the image comparison.
