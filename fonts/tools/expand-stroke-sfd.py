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

for glyph in font.glyphs():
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
