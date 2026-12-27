#!/usr/bin/python
# -*- coding: utf-8 -*-

import fontforge
import sys
import itgFontLib

sourcefile = sys.argv[1]
destfile = sys.argv[2]

font = fontforge.open (sourcefile)
itgFontLib.fontPreProcessing( font )

# Two passes: first every reference unlinked into its own contours (a glyph may reference one
# processed later, and stroke() of a transformed reference doubles the width), then stroked.
for glyph in font.glyphs():
	glyph.unlinkRef ()
	glyph.unlinkRmOvrlpSave = False

# Stroke width is a font property: 100 for type A (h/14), 140 for type B (h/10).
strokeWidth = font.strokewidth
baseStroke = 140.0 if 'TypeB' in font.fontname else 100.0
FILLED_HEAD_ARROWS = { 0x2190, 0x2191, 0x2192, 0x2193 }

for glyph in font.glyphs():
	if glyph.unicode in FILLED_HEAD_ARROWS:
		# Stroke only the open shaft contour(s); keep the closed triangular arrowhead
		# as a sharp filled polygon (GOST 2.307-2011).
		src_layer = glyph.layers[1]
		shaft_layer = fontforge.layer()
		heads = []
		for c in src_layer:
			if c.closed:
				heads.append(c.dup())
			else:
				shaft_layer += c.dup()
		glyph.layers[1] = shaft_layer
		glyph.stroke ('circular', strokeWidth * 0.85, 'round', 'round', [])
		glyph.correctDirection ()
		out_layer = glyph.layers[1]
		head_scale = 1.0 + 0.6 * (strokeWidth / baseStroke - 1.0)
		for h in heads:
			if head_scale > 1.01:
				xs = [p.x for p in h]
				ys = [p.y for p in h]
				cx = (min(xs) + max(xs)) / 2.0
				cy = (min(ys) + max(ys)) / 2.0
				if glyph.unicode in (0x2190, 0x2192):
					for p in h:
						p.y = cy + (p.y - cy) * head_scale
				else:
					for p in h:
						p.x = cx + (p.x - cx) * head_scale
			if not h.isClockwise():
				h.reverseDirection()
			out_layer += h
		glyph.layers[1] = out_layer
		glyph.removeOverlap ()
		glyph.correctDirection ()
		glyph.round ()
		glyph.canonicalStart ()
		glyph.canonicalContours ()
		continue

	glyph.stroke ('circular', strokeWidth, 'round', 'round', [])
	glyph.removeOverlap ()
	glyph.correctDirection ()
	glyph.simplify (0.4, ['smoothcurves', 'removesingletonpoints', 'ignoreextrema'])
	glyph.addExtrema ('all')
	glyph.simplify (3, ['smoothcurves', 'setstarttoextremum'])
	glyph.round ()
	glyph.canonicalStart ()
	glyph.canonicalContours ()

font.strokedfont = False

font.save (destfile)
