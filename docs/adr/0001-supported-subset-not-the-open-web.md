# The Engine renders a Supported Subset, not the open web

WebSDL replaces WebKit/WPE for kiosk and HMI devices whose Pages are written by the product owner, not for browsing arbitrary websites. We therefore commit to a documented Supported Subset of HTML, CSS and JavaScript/DOM, and anything outside it is ignored with a warning. A general-purpose engine would take many years and need far more CPU and memory than our targets (e.g. 2x Cortex-A9, 1 GB). The trade-off is that existing web apps will usually need adapting to run on WebSDL.

## Consequences

- Compatibility bugs are judged against the Supported Subset document, not against browser behaviour.
- New features are added to the Supported Subset on purpose, with golden-image tests, never "because Chrome does it".
