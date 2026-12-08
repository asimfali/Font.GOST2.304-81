#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# Generates the Type B source (stroked .sfd + .fea) from the Type A source.
#
# GOST 2.304-81:
#   Type A: d = h/14, h = 14d, x-height = 10d
#   Type B: d = h/10, h = 10d, x-height = 7d, letter spacing a = 2d
#
# Every glyph keeps the Type A skeleton, but the skeleton is fitted into the
# Type B width class of that glyph (widths are given in d).  The vertical
# mapping turns the Type A 10d x-height into the Type B 7d x-height while the
# cap line (10d) stays in place.  Stroke width is a font property: 100 -> 140.
#
# Usage:
#   fontforge -lang=py -script make-typeb-source-sfd.py \
#       GOST2.304-81TypeA.sfd GOST2.304-81TypeB.sfd GOST2.304-81TypeA.fea GOST2.304-81TypeB.fea

import fontforge
import math
import os
import re
import sys

import itgFontLib

D = 140.0          # Type B stroke / grid step
D_A = 100.0        # Type A stroke / grid step
CAP = 1400.0       # cap height in font units (same for both types)
XHEIGHT_A = 1000.0
XHEIGHT_B = 980.0  # 7d

HALF_A = D_A / 2.0   # 50
HALF_B = D / 2.0     # 70

# Skeleton y (type A) -> skeleton y (type B); the ink extents stay the same
# while the stroke grows from 100 to 140.
Y_UPPER_SCALE = ( ( CAP - HALF_B ) - HALF_B ) / ( ( CAP - HALF_A ) - HALF_A )
Y_LOWER_SCALE = ( ( XHEIGHT_B - HALF_B ) - HALF_B ) / ( ( XHEIGHT_A - HALF_A ) - HALF_A )
Y_ASC_SCALE = ( ( CAP - HALF_B ) - ( XHEIGHT_B - HALF_B ) ) / ( ( CAP - HALF_A ) - ( XHEIGHT_A - HALF_A ) )


def mapY ( y, lower ) :
	if y <= HALF_A :
		return y + ( HALF_B - HALF_A )
	if not lower :
		return HALF_B + ( y - HALF_A ) * Y_UPPER_SCALE
	if y <= XHEIGHT_A - HALF_A :
		return HALF_B + ( y - HALF_A ) * Y_LOWER_SCALE
	return ( XHEIGHT_B - HALF_B ) + ( y - ( XHEIGHT_A - HALF_A ) ) * Y_ASC_SCALE

# --------------------------------------------------------------------------
# width classes (in d) from GOST 2.304-81 drawings 7, 8, 11, 12, 15, 16, 18, 21

CYR_UPPER_7 = set('АДМХЫЮ')
CYR_UPPER_8 = set('ЖФШЩЪ')
LAT_UPPER_7 = set('ADMQVXY')
LAT_UPPER_8 = set('W')
GRK_UPPER_7 = set('ΑΔΛΜΥΦΧΨΩ')

CYR_LOWER = {
	'а': 5, 'б': 5, 'в': 5, 'г': 5, 'д': 5, 'е': 5, 'ё': 5, 'ж': 7,
	'з': 5, 'и': 5, 'й': 5, 'к': 5, 'л': 5, 'м': 7, 'н': 5, 'о': 5,
	'п': 5, 'р': 5, 'с': 5, 'т': 7, 'у': 5, 'ф': 7, 'х': 5, 'ц': 5,
	'ч': 5, 'ш': 7, 'щ': 8, 'ъ': 6, 'ы': 6, 'ь': 5, 'э': 5, 'ю': 6,
	'я': 5,
}
LAT_LOWER = {
	'f': 4, 'i': 1, 'j': 3, 'l': 3, 'm': 7, 't': 4, 'w': 8,
}
GRK_LOWER = {
	'ι': 3, 'π': 6, 'φ': 7, 'ψ': 7, 'ω': 7,
}

UPPER_DEFAULT = 6
LOWER_DEFAULT = 5

# --------------------------------------------------------------------------
# Type B digits, constructed on the GOST 2.304-81 grid (one cell = d).
# The box is 5d x 10d; all coordinates below are in d and describe the
# CENTRE LINE of the d-thick stroke (so the outer contour is d/2 further).
#
#  0  ellipse 2.5d x 5d outside, 1.5d x 4d counter, centre line 2d x 4.5d
#  2  head R=2.5d outside (centre line R=2d), diagonal, bottom shelf
#  3  top/bottom shelves, right side with R=1.5d outside corners, middle bar
#  4  closed triangular counter: right stem, middle shelf, diagonal
#  5  top shelf, left stem, middle shelf, lower-right R=1.5d corner
#  6  bowl R=2.5d outside (centre line R=2d), straight arm tangent to bowl
#  7  short left stem, shelf, diagonal (no crossbar)
#  8  two bowls R=2.5d outside (centre line R=2d), 2d waist bar
#  9  bowl + tangent arm, mirror of 6
#  1  slanted flag, stem, no base; box 3d wide


def _pt ( x, y ) :
	return ( x * D, y * D )


def _arcSegments ( cx, cy, rx, ry, a0, a1 ) :
	count = max( 1, int( math.ceil( abs( a1 - a0 ) / 90.0 ) ) )
	out = []
	for i in range( count ) :
		a = a0 + ( a1 - a0 ) * i / count
		b = a0 + ( a1 - a0 ) * ( i + 1 ) / count
		ar = math.radians( a )
		br = math.radians( b )
		p1x = cx + rx * math.cos( ar )
		p1y = cy + ry * math.sin( ar )
		p2x = cx + rx * math.cos( br )
		p2y = cy + ry * math.sin( br )
		k = 4.0 / 3.0 * math.tan( ( br - ar ) / 4.0 )
		c1x = p1x - k * rx * math.sin( ar )
		c1y = p1y + k * ry * math.cos( ar )
		c2x = p2x + k * rx * math.sin( br )
		c2y = p2y - k * ry * math.cos( br )
		out.append( ( _pt( c1x, c1y ), _pt( c2x, c2y ), _pt( p2x, p2y ) ) )
	return out


def _start ( x, y ) :
	return [ ( 'm', _pt( x, y ) ) ]


def _line ( cmds, x, y ) :
	cmds.append( ( 'l', _pt( x, y ) ) )


def _arc ( cmds, cx, cy, rx, ry, a0, a1 ) :
	for segment in _arcSegments( cx, cy, rx, ry, a0, a1 ) :
		cmds.append( ( 'c', segment ) )


def _ellipse ( cx, cy, rx, ry ) :
	cmds = _start( cx + rx, cy )
	_arc( cmds, cx, cy, rx, ry, 0, 360 )
	cmds.append( ( 'close', None ) )
	return cmds


TANGENT_6 = ( 0.80, 3.56 )   # tangent point of the 6 arm on the bowl
TANGENT_9 = ( 4.20, 6.44 )   # mirror point for 9


def _digitContours () :
	digits = {}

	digits[ 'zero' ] = [ _ellipse( 2.5, 5.0, 2.0, 4.5 ) ]

	digits[ 'eight' ] = [ _ellipse( 2.5, 2.5, 2.0, 2.0 ),
		_ellipse( 2.5, 7.5, 2.0, 2.0 ) ]

	cmds = _start( 0.5, 6.5 )
	_line( cmds, 2.5, 9.5 )
	_line( cmds, 2.5, 0.5 )
	digits[ 'one' ] = [ cmds ]

	# 2: head semicircle, diagonal and bottom shelf
	cmds = _start( 0.5, 7.5 )
	_arc( cmds, 2.5, 7.5, 2.0, 2.0, 180, -30 )
	_line( cmds, 0.5, 0.5 )
	_line( cmds, 4.5, 0.5 )
	digits[ 'two' ] = [ cmds ]

	# 3: top bar, small-radius right side, bottom bar, middle bar
	cmds = _start( 0.5, 9.5 )
	_line( cmds, 2.5, 9.5 )
	_arc( cmds, 2.5, 7.5, 2.0, 2.0, 90, 0 )
	_line( cmds, 4.5, 2.5 )
	_arc( cmds, 2.5, 2.5, 2.0, 2.0, 0, -90 )
	_line( cmds, 2.5, 0.5 )
	_line( cmds, 0.5, 0.5 )
	bar = _start( 2.5, 5.0 )
	_line( bar, 4.5, 5.0 )
	digits[ 'three' ] = [ cmds, bar ]

	# 4: closed triangular counter (stem, diagonal, shelf)
	cmds = _start( 4.5, 0.5 )
	_line( cmds, 4.5, 9.5 )
	_line( cmds, 0.5, 5.0 )
	_line( cmds, 4.5, 5.0 )
	digits[ 'four' ] = [ cmds ]

	# 5: top bar, left stem, middle bar, small-radius lower right, bottom bar
	cmds = _start( 4.5, 9.5 )
	_line( cmds, 0.5, 9.5 )
	_line( cmds, 0.5, 5.0 )
	_line( cmds, 4.5, 5.0 )
	_line( cmds, 4.5, 2.5 )
	_arc( cmds, 2.5, 2.5, 2.0, 2.0, 0, -90 )
	_line( cmds, 2.5, 0.5 )
	_line( cmds, 0.5, 0.5 )
	digits[ 'five' ] = [ cmds ]

	# 6: bowl + arm tangent to the bowl
	bowl = _ellipse( 2.5, 3.0, 2.0, 2.5 )
	cmds = _start( 4.5, 9.5 )
	_line( cmds, 4.5, 9.0 )
	_arc( cmds, 4.5, 5.0, 4.0, 4.0, 90, 180 )
	_line( cmds, 1.0, 4.8 )
	digits[ 'six' ] = [ bowl, cmds ]

	# 7: short left stem, shelf, diagonal
	cmds = _start( 0.5, 8.5 )
	_line( cmds, 0.5, 9.5 )
	_line( cmds, 4.5, 9.5 )
	_line( cmds, 1.5, 0.5 )
	digits[ 'seven' ] = [ cmds ]

	# 9: bowl + tangent arm (mirror of 6)
	bowl = _ellipse( 2.5, 7.0, 2.0, 2.5 )
	cmds = _start( 0.5, 0.5 )
	_line( cmds, 0.5, 1.0 )
	_arc( cmds, 0.5, 5.0, 4.0, 4.0, 270, 360 )
	_line( cmds, 4.0, 5.2 )
	digits[ 'nine' ] = [ bowl, cmds ]

	return digits


def buildDigits ( font ) :
	for name, contours in _digitContours().items() :
		glyph = font[ name ]
		pen = glyph.glyphPen( replace = True )
		for cmds in contours :
			for command, value in cmds :
				if command == 'm' :
					pen.moveTo( value )
				elif command == 'l' :
					pen.lineTo( value )
				elif command == 'c' :
					pen.curveTo( *value )
			if cmds and cmds[ -1 ][ 0 ] == 'close' :
				pen.closePath()
			else :
				pen.endPath()
		pen = None
		glyph.width = int( 5 * D if name == 'one' else 7 * D )

def is_cyrillic_upper ( ch ) :
	return ( 0x400 <= ord(ch) <= 0x52F )


def is_cyrillic_lower ( ch ) :
	return ( 0x430 <= ord(ch) <= 0x45F ) or ( 0x450 <= ord(ch) <= 0x45F )


def is_greek_upper ( ch ) :
	return ( 0x391 <= ord(ch) <= 0x3A9 )


def is_greek_lower ( ch ) :
	return ( 0x3B1 <= ord(ch) <= 0x3C9 )


def is_latin_upper ( ch ) :
	cp = ord(ch)
	return ( 0x41 <= cp <= 0x5A ) or ( ( 0xC0 <= cp <= 0xDE ) and cp not in ( 0xD7, 0xF7 ) )


def is_lower_case ( cp, ch ) :
	if ch is None :
		return False
	if 0x61 <= cp <= 0x7A :
		return True
	if cp in ( 0xD7, 0xF7 ) :
		return False
	if 0xE0 <= cp <= 0xFF :
		return True
	if 0x100 <= cp <= 0x17F :
		# Latin Extended-A: odd code points are lowercase (safe for the glyphs in the source)
		return cp % 2 == 1
	if 0x180 <= cp <= 0x24F :
		return cp % 2 == 1
	if is_greek_lower ( ch ) :
		return True
	if is_cyrillic_lower ( ch ) :
		return True
	return cp in ( 0x131, 0x237 )  # dotlessi, dotlessj


def target_width_d ( cp, ch ) :
	"""Returns the GOST Type B ink width in d, or None for a symbol."""
	if ch is None :
		return None
	if 0x30 <= cp <= 0x39 :
		return 3 if ch == '1' else 5
	if is_lower_case( cp, ch ) :
		if is_cyrillic_lower( ch ) :
			return CYR_LOWER.get( ch, LOWER_DEFAULT )
		if is_greek_lower( ch ) :
			return GRK_LOWER.get( ch, LOWER_DEFAULT )
		if 0x100 <= cp <= 0x24F :
			return LOWER_DEFAULT
		return LAT_LOWER.get( ch, LOWER_DEFAULT )
	if is_cyrillic_upper( ch ) :
		if ch in CYR_UPPER_7 :
			return 7
		if ch in CYR_UPPER_8 :
			return 8
		return UPPER_DEFAULT
	if is_greek_upper( ch ) :
		if ch in ( 'Ι', ) :
			return 1
		return 7 if ch in GRK_UPPER_7 else UPPER_DEFAULT
	if is_latin_upper( ch ) :
		if ch == 'I' :
			return 1
		if ch == 'J' :
			return 5
		if ch in LAT_UPPER_7 :
			return 7
		if ch in LAT_UPPER_8 :
			return 8
		return UPPER_DEFAULT
	return None


def point_bbox ( glyph ) :
	xs = []
	ys = []
	for contour in glyph.layers[ 1 ] :
		for point in contour :
			xs.append( point.x )
			ys.append( point.y )
	if not xs :
		return None
	return ( min( xs ), min( ys ), max( xs ), max( ys ) )


sourcefile = sys.argv[1]
destfile = sys.argv[2]
sourceFeaturesFile = sys.argv[3]
destFeaturesFile = sys.argv[4]

font = fontforge.open( sourcefile )

# A glyph may reference a glyph that is processed later.  Unlink everything
# first, so the reference transform (and the stroke width) is not applied twice.
for glyph in font.glyphs() :
	glyph.unlinkRef()

xmaps = {}   # glyphname -> (scale, offset) : x' = scale*x + offset
lower_flags = {}

for glyph in font.glyphs() :
	name = glyph.glyphname
	cp = glyph.unicode
	ch = chr( cp ) if cp >= 0 else None
	lower = is_lower_case( cp, ch )
	lower_flags[ name ] = lower

	if glyph.width == 0 :
		# combining marks: keep as is (they are positioned by anchors)
		continue

	bbox = point_bbox( glyph )
	if bbox is None :
		# spacing glyph without contours (space etc.): only the advance changes
		glyph.width = int( round( glyph.width * D / D_A / 10.0 ) * 10 )
		continue

	xmin, ymin, xmax, ymax = bbox
	skeletonWidth = xmax - xmin

	widthD = target_width_d( cp, ch )
	if widthD is None :
		inkWidth = ( skeletonWidth + D_A ) * D / D_A
		inkWidth = max( D, round( inkWidth / 10.0 ) * 10 )
	else :
		inkWidth = widthD * D

	if skeletonWidth <= 1.0 :
		# single stroke (I, period, ...): keep it straight, centre it in the cell
		targetCentre = D + inkWidth / 2.0
		scale = 1.0
		offset = targetCentre - xmin
		xmax = xmin
	else :
		skeletonTarget = inkWidth - D
		scale = skeletonTarget / skeletonWidth
		offset = ( D + D / 2.0 ) - xmin * scale

	def mapX ( x ) :
		return scale * x + offset

	def mapYGlyph ( y ) :
		return mapY( y, lower )

	layer = glyph.layers[ 1 ]
	for contour in layer :
		for point in contour :
			point.x = mapX( point.x )
			point.y = mapYGlyph( point.y )
	glyph.layers[ 1 ] = layer

	xmaps[ name ] = ( scale, offset )
	glyph.width = int( round( inkWidth + 2.0 * D ) )

# Digits are built from the GOST type B grid, not from the type A skeletons.
buildDigits( font )

font.strokewidth = D
font.fontname = 'GOST2.304-81TypeB'
font.fullname = 'GOST 2.304-81 Type B'
font.familyname = 'GOST 2.304-81 Type B'
font.uniqueid = 4500001
font.os2_xheight = int( XHEIGHT_B )
font.os2_capheight = int( CAP )

itgFontLib.setRussianNames( font )

font.save( destfile )

# --------------------------------------------------------------------------
# The feature file contains absolute mark anchors.  Shift them with the same
# transforms, otherwise accents stay at the Type A positions.

anchorRe = re.compile(
	r'^(\s*)pos base \[([^\]]*)\]\s*<anchor (-?\d+)\s+(-?\d+)>\s*mark\s+(@\w+);\s*$' )

def mapAnchorY ( name, y ) :
	return mapY( y, lower_flags.get( name, False ) )

out = []
with open( sourceFeaturesFile, encoding = 'utf-8' ) as src :
	for line in src :
		m = anchorRe.match( line )
		if m is None :
			out.append( line )
			continue
		indent, names, x, y, markClass = m.groups()
		x = int( x )
		y = int( y )
		for name in names.split() :
			if name in xmaps :
				scale, offset = xmaps[ name ]
				nx = int( round( scale * x + offset ) )
			else :
				nx = x
			ny = int( round( mapAnchorY( name, y ) ) )
			out.append( f'{indent}pos base [{name}] <anchor {nx} {ny}> mark {markClass};\n' )

with open( destFeaturesFile, 'w', encoding = 'utf-8' ) as dst :
	dst.writelines( out )

print( f'written {destfile} and {destFeaturesFile}' )
