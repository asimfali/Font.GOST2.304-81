#!/usr/bin/python
# -*- coding: utf-8 -*-

import fontforge
import sys
import psMat, math
import itgFontLib

sourcefile = sys.argv[1]
destfile = sys.argv[2]

font = fontforge.open (sourcefile)
itgFontLib.fontPreProcessing( font )

font.uniqueid += 1

itgFontLib.removeRefsIf( font, itgFontLib.isFlippedOrRotatedRef )

slantAngle = 75-90

transformation = psMat.skew ( math.radians (-slantAngle) )

font.italicangle = slantAngle
font.macstyle = 2

font.selection.none ()
# Keep engineering/ESKD/GD&T/welding/roughness/diameter/unfolded/rotated symbols upright
font.selection.select (['more', 'unicode', 'singletons'], 0x00D8, 0x2031, 0x20DD, 0x26AC, 0x030A, 0x2190, 0x2191, 0x2192, 0x2193, 0x2197, 0x21A7, 0x21BA, 0x21BB, 0x2205, 0x2218, 0x2219, 0x2220, 0x2221, 0x2225, 0x22A5, 0x22BF, 0x2300, 0x2312, 0x2313, 0x2316, 0x232D, 0x232F, 0x2330, 0x2332, 0x2333, 0x2334, 0x2335, 0x23E4, 0x23E5, 0x24BA, 0x24BB, 0x24C1, 0x24C2, 0x24C5, 0x27C2, 0x27F2, 0x27F3, 0x2AFD)
font.selection.select (['more', 'singletons'], 'percent', 'perthousand', 'slash', 'degree', 'copyright', 'registered', 'perpendicular')
font.selection.select (['more', 'unicode', 'ranges'], 0x2500, 0x25FF)
font.selection.select (['more', 'unicode', 'ranges'], 0xE000, 0xE0FF)
for glyph in font.selection.byGlyphs:
	glyph.horizontalComponentItalicCorrection = 0
	glyph.italicCorrection = 0
	bounds = glyph.boundingBox()
	dx = round( fontforge.point(0, bounds[3]+50).transform(transformation).x )
	glyph.transform ( psMat.translate( dx, 0 ), ['partialRefs', None] )
	glyph.round ()
font.selection.select (['more', 'singletons'], '.notdef', '.null', 'nonmarkingreturn')
font.selection.select (['more', 'ranges'],	0x0, 0x1F)

font.selection.invert ()
for glyph in font.selection.byGlyphs:
	glyph.correctDirection ()
	glyph.transform ( transformation, ['partialRefs', None]  )
	glyph.round ()
	glyph.canonicalStart()

font.fullname += " Italic"
# The PostScript name must differ from the Regular's: same names make programs keep one font.
font.fontname += "-Italic"
font.appendSFNTName ('English (US)', 'SubFamily', 'Italic')
font.appendSFNTName (0x419, 'SubFamily', 'Наклонный')

itgFontLib.setRussianNames( font )

font.save (destfile)
