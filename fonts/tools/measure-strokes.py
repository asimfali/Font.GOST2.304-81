#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# Checks GOST 2.304-81 font metrics and stroke thickness.
#
# * ink widths are compared with the width classes of the corresponding type;
# * vertical stems are measured on a 400 px render with horizontal scan lines.
#
# Usage: measure-strokes.py <font.ttf> [pixel-size]

import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen

fontfile = sys.argv[1]
size = int(sys.argv[2]) if len(sys.argv) > 2 else 400

tt = TTFont(fontfile)
upem = tt['head'].unitsPerEm
cmap = tt.getBestCmap()
glyphSet = tt.getGlyphSet()
hmtx = tt['hmtx']
family = tt['name'].getDebugName(1) or ''
subfamily = tt['name'].getDebugName(2) or ''
typeB = 'Type B' in family
italic = bool( tt['head'].macStyle & 2 ) or ( 'Italic' in subfamily )
slant = abs( tt['post'].italicAngle )
runFactor = 1.0 / np.cos( np.radians( slant ) ) if italic else 1.0

# Stroke d = h/10 (type B) or h/14 (type A), h = 1400 units of the 2200-unit em.
strokeUnits = ( 140.0 if typeB else 100.0 ) * upem / 2200.0
dUnits = strokeUnits
expectedPx = strokeUnits / upem * size
expectedRunPx = expectedPx * runFactor

# width classes in units of d: GOST 2.304-81, drawings 7, 8, 11, 12, 15, 16, 18, 21
WIDTHS = {
	'А': 7, 'Б': 6, 'В': 6, 'Г': 6, 'Д': 7, 'Е': 6, 'Ж': 8, 'З': 6, 'И': 6,
	'Й': 6, 'К': 6, 'Л': 6, 'М': 7, 'Н': 6, 'О': 6, 'П': 6, 'Р': 6, 'С': 6,
	'Т': 6, 'У': 6, 'Ф': 8, 'Х': 7, 'Ц': 6, 'Ч': 6, 'Ш': 8, 'Щ': 8, 'Ъ': 8,
	'Ы': 7, 'Ь': 6, 'Э': 6, 'Ю': 7, 'Я': 6,
	'а': 5, 'б': 5, 'в': 5, 'г': 5, 'д': 5, 'е': 5, 'ж': 7, 'з': 5, 'и': 5,
	'й': 5, 'к': 5, 'л': 5, 'м': 7, 'н': 5, 'о': 5, 'п': 5, 'р': 5, 'с': 5,
	'т': 7, 'у': 5, 'ф': 7, 'х': 5, 'ц': 5, 'ч': 5, 'ш': 7, 'щ': 8, 'ъ': 6,
	'ы': 6, 'ь': 5, 'э': 5, 'ю': 6, 'я': 5,
	'A': 7, 'B': 6, 'C': 6, 'D': 7, 'E': 6, 'F': 6, 'G': 6, 'H': 6, 'I': 1,
	'J': 5, 'K': 6, 'L': 6, 'M': 7, 'N': 6, 'O': 6, 'P': 6, 'Q': 7, 'R': 6,
	'S': 6, 'T': 6, 'U': 6, 'V': 7, 'W': 8, 'X': 7, 'Y': 7, 'Z': 6,
	'a': 5, 'b': 5, 'c': 5, 'd': 5, 'e': 5, 'f': 4, 'g': 5, 'h': 5, 'i': 1,
	'j': 3, 'k': 5, 'l': 3, 'm': 7, 'n': 5, 'o': 5, 'p': 5, 'q': 5, 'r': 5,
	's': 5, 't': 4, 'u': 5, 'v': 5, 'w': 8, 'x': 5, 'y': 5, 'z': 5,
	'1': 2, '0': 5, '2': 5, '3': 5, '4': 5, '5': 5, '6': 5, '7': 5, '8': 5, '9': 5,
}


def inkBox ( ch ) :
	gn = cmap.get( ord( ch ) )
	if gn is None :
		return None
	pen = BoundsPen( glyphSet )
	glyphSet[ gn ].draw( pen )
	return pen.bounds, hmtx[ gn ][ 0 ]


def raster ( ch ) :
	font = ImageFont.truetype( fontfile, size )
	img = Image.new( 'L', ( 1400, 1000 ), 255 )
	ImageDraw.Draw( img ).text( ( 200, 750 ), ch, font = font, fill = 0, anchor = 'ls' )
	a = np.array( img )
	ys, xs = np.where( a < 128 )
	return a, ( xs.min(), ys.min(), xs.max(), ys.max() )


def runs ( row ) :
	out = []
	start = None
	for i, v in enumerate( row ) :
		if v and start is None :
			start = i
		elif not v and start is not None :
			out.append( ( start, i - start ) )
			start = None
	if start is not None :
		out.append( ( start, len( row ) - start ) )
	return out


print( f'font: {fontfile}' )
print( f'family: {family}; upem: {upem}; d = {strokeUnits:.2f} units; '
       f'expected stroke at {size}px = {expectedPx:.2f}px' )
if italic :
	print( f'italic: slant {slant:.1f} deg; expected horizontal run = {expectedRunPx:.2f}px' )

print( '\n-- ink widths (font units and d) --' )
badWidths = 0
if not typeB :
	print( 'skipped: the width table above is the Type B table' )
for ch, want in ( WIDTHS.items() if typeB else [] ) :
	box = inkBox( ch )
	if box is None :
		print( f'{ch}: missing' )
		badWidths += 1
		continue
	( x0, y0, x1, y1 ), adv = box
	ink = x1 - x0
	if italic :
		# The shear widens the ink box; the advance is unchanged and must keep
		# the Type B spacing: advance = (width + 2)d.
		got = adv / dUnits
		wantTotal = want + 2
		flag = '' if abs( got - wantTotal ) < 0.08 else '  <-- MISMATCH'
		note = f'(advance {wantTotal}d)'
	else :
		got = ink / dUnits
		flag = '' if abs( got - want ) < 0.08 else '  <-- MISMATCH'
		note = f'(want {want}d)'
	side = ( adv - ink ) / 2.0 / dUnits
	if flag :
		badWidths += 1
	print( f'{ch}: ink={ink:7.2f} = {ink/dUnits:4.2f}d, '
	       f'adv={adv:7.2f} = {adv/dUnits:4.2f}d, sidebearing={side:.2f}d '
	       f'{note}{flag}' )

print( '\n-- vertical stems on scan lines --' )
# glyph : number of independent vertical runs in the middle band
STEMS = [ ( 'Н', 2 ), ( 'П', 2 ), ( 'Ш', 3 ), ( 'I', 1 ), ( '0', 2 ), ( 'О', 2 ),
          ( 'а', 2 ), ( 'о', 2 ) ]
allRuns = []
for ch, expectedCount in STEMS :
	a, ( x0, y0, x1, y1 ) = raster( ch )
	height = y1 - y0 + 1
	ws = []
	for frac in ( 0.30, 0.38, 0.46, 0.54, 0.62, 0.70 ) :
		row = runs( a[ int( y0 + frac * height ) ] < 128 )
		if len( row ) == expectedCount :
			ws += [ w for _, w in row ]
			for ( s1, w1 ), ( s2, w2 ) in zip( row, row[ 1: ] ) :
				if s2 - ( s1 + w1 ) <= 2 :
					print( f'  WARNING: {ch}: possible double stroke (gap {s2-(s1+w1)}px)' )
	allRuns += ws
	stems = ', '.join( str( w ) for w in ws )
	print( f'{ch}: bbox={x1-x0+1}x{height}px, runs={stems or "none"}'
	       + ( '' if ws else '  <-- NO STEMS FOUND' ) )

if allRuns :
	mean = float( np.mean( allRuns ) )
	print( f'\nstems: n={len(allRuns)} min={min(allRuns)} max={max(allRuns)} '
	       f'mean={mean:.2f}px expected={expectedRunPx:.2f}px '
	       f'spread={max(allRuns)-min(allRuns)}px' )
	okStems = abs( mean - expectedRunPx ) <= 1.5 and max( allRuns ) <= expectedRunPx * 1.3
else :
	okStems = False

print( f'\nwidth check: {"PASS" if badWidths == 0 else str(badWidths)+" mismatches"}' )
print( f'stroke check: {"PASS" if okStems else "FAIL"}' )
sys.exit( 0 if badWidths == 0 and okStems else 1 )
