# lexbor provides HTML parsing, the DOM and CSS selectors

The Engine uses lexbor (Apache-2.0, pure C) for HTML5 tree building, the DOM tree, CSS parsing and selector matching. The Engine itself owns the cascade, layout, painting and JavaScript bindings. Spec-compliant HTML/CSS parsing is large and full of edge cases. lexbor is maintained and written in plain C. NetSurf's libhubbub/libdom/libcss were rejected for their heavier build plumbing and tighter coupling to NetSurf, and hand-written parsers were rejected for their cost.

## Consequences

- The Engine's DOM is lexbor's DOM; the JS bindings wrap lexbor nodes, so moving away from lexbor later means rewriting the bindings.
- The Engine is shipped under MIT and links an Apache-2.0 library, so recipe LICENSE fields must say so.
