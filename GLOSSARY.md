# WebSDL

A lightweight web engine for embedded kiosk and HMI displays, built on SDL and C, plus the Yocto layer that ships it. It fills the role meta-webkit fills, for content the product owner controls.

## Language

**Engine**:
The WebSDL library that loads, lays out, scripts and draws a Page.
_Avoid_: browser, renderer, WebKit, libwebsdl (in prose)

**Launcher**:
The program that shows one Page fullscreen on a device, the WebSDL counterpart of cog.
_Avoid_: browser, shell, app

**Page**:
An HTML document, with its stylesheets, scripts and images, written to run on the Engine.
_Avoid_: site, website, app

**Supported Subset**:
The documented set of HTML, CSS and JavaScript/DOM features the Engine promises to handle; anything outside it is not supported.
_Avoid_: profile, compatibility level, web standards

**Kiosk Image**:
A device image whose single visible purpose is a Launcher showing a Page.
_Avoid_: browser image, demo image

**Native Binding**:
A JavaScript function or object supplied by C code on the device that lets a Page talk to the device.
_Avoid_: plugin, bridge, FFI, extension

**On-Screen Keyboard**:
The touch keyboard the Engine draws over a Page while a text input has focus.
_Avoid_: OSK (in prose), virtual keyboard, soft keyboard

**Error Page**:
The built-in screen the Launcher shows in place of a Page that could not be loaded.
_Avoid_: fallback page, crash screen
