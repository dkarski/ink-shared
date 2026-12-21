# Icon studio

Generate an offline editor with Python 3.9+ and open the HTML in a modern browser.
This authoring tool runs from source and does not
belong in an app's installed scripts or runtime.

```sh
python3 tools/icons/build.py one.svg two.svg -o review.html
```

Supply trusted, standalone 81 × 81 SVGs. Use width and height 81 and
viewBox="0 0 81 81". The first child must be the same even-odd frame path in
all projects. The remaining children are the glyph. Use groups with translate,
rotate or uniform scale, and black or unpainted paths with explicit presentation
attributes. Convert text to outlines. Flatten styles, shapes and dependencies
first. Keep guides out of source artwork. The editor supports this subset only.

1. Choose a project or load an editable SVG with **Load SVG**. Compare a
   second image with **Compare SVG**. Reference images never enter the export.
2. Use **Show grid** to compare size and spacing. Move the project by
   selecting another tile. Check the original and the variant at 108 px in
   **Zoom**. Assess the actual target display separately.
3. Scale or move the glyph. The frame stays fixed. The stroke lock compensates
   explicit and inherited strokes, including nested uniform group scales.
   Filled shapes scale with their outlines. Tune type or filled details in the
   source editor. Use **Restore original** to discard edits. Switching projects
   also resets controls, so export wanted changes first.
4. Save the current variant with **Download SVG**. Bounds use an alpha threshold
   of 50% at 8 samples per unit on each axis. Coverage uses summed alpha without
   the frame. A grid or stroke warning is a review prompt. Check the exported
   vector against the project's own standard and inspect small gaps by eye.

For local integration call `studio(paths, pages, frame=...)` from build.py.
Each page is a dict with a title and refs (name and src, relative to the output
HTML). The first eight references other than the active name surround the
project. Use local image paths. Only editable projects are embedded when
pages are supplied. Without pages the projects also serve as references.
Keep generated files and any restricted reference sets in the caller's workspace.

For dedicated geometry controls, `render(data, panel=..., editor=...)`
accepts trusted HTML and JS from the caller. Supply name and pages in data.
Set the fixed, actual and big image sources and save link, call showPage(0)
once, then update menuClock on changes. Use coverage on an isolated glyph with
a measurement callback, or omit the callback for a central crop approximation.
The common preview owns pages, zoom, comparisons, labels and placement.
The panel supplies the guides checkbox and toggles the guides class on .preview.
