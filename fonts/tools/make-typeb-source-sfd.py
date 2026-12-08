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
# Type B digits are rectilinear: straight sides, small radii from the round
# stroke joins.  They are defined directly in Type B units (d = 140, cap 1400).

DIGIT_RADIUS = 120.0

DIGIT_PATHS = {
	'zero': [ ( [ (210, 70), (770, 70), (770, 1330), (210, 1330) ], True ) ],
	'one': [ ( [ (210, 1120), (490, 1330), (490, 70) ], False ) ],
	'two': [ ( [ (210, 1330), (770, 1330), (770, 780), (210, 70), (770, 70) ], False ) ],
	'three': [ ( [ (210, 1330), (770, 1330), (770, 70), (210, 70) ], False ),
		( [ (420, 700), (770, 700) ], False ) ],
	'four': [ ( [ (770, 70), (770, 1330) ], False ),
		( [ (210, 700), (770, 700) ], False ),
		( [ (210, 700), (520, 1330) ], False ) ],
	'five': [ ( [ (770, 1330), (210, 1330), (210, 700), (770, 700), (770, 70), (210, 70) ], False ) ],
	'six': [ ( [ (770, 1330), (210, 700), (210, 70), (770, 70), (770, 700) ], False ),
		( [ (210, 700), (770, 700) ], False ) ],
	'seven': [ ( [ (210, 1330), (770, 1330), (350, 70) ], False ) ],
	'eight': [ ( [ (210, 70), (770, 70), (770, 1330), (210, 1330) ], True ),
		( [ (210, 700), (770, 700) ], False ) ],
	'nine': [ ( [ (210, 70), (770, 700), (770, 1330), (210, 1330), (210, 700) ], False ),
		( [ (210, 700), (770, 700) ], False ) ],
}


def digitFillet ( previous, vertex, following, radius ) :
	ux = previous[ 0 ] - vertex[ 0 ]
	uy = previous[ 1 ] - vertex[ 1 ]
	vx = following[ 0 ] - vertex[ 0 ]
	vy = following[ 1 ] - vertex[ 1 ]
	lu = math.hypot( ux, uy )
	lv = math.hypot( vx, vy )
	if lu < 1.0 or lv < 1.0 :
		return None
	ux /= lu ; uy /= lu
	vx /= lv ; vy /= lv
	angle = math.acos( max( -1.0, min( 1.0, ux * vx + uy * vy ) ) )
	# Keep diagonal junctions sharp, round square-ish corners and shallow bends.
	if angle < math.radians( 75.0 ) or angle > math.radians( 105.0 ) :
		return None
	t = radius / math.tan( angle / 2.0 )
	t = min( t, 0.45 * lu, 0.45 * lv )
	if t < 1.0 :
		return None
	ax = vertex[ 0 ] + ux * t
	ay = vertex[ 1 ] + uy * t
	bx = vertex[ 0 ] + vx * t
	by = vertex[ 1 ] + vy * t
	k = 0.5523
	c1 = ( ax + ( vertex[ 0 ] - ax ) * k, ay + ( vertex[ 1 ] - ay ) * k )
	c2 = ( bx + ( vertex[ 0 ] - bx ) * k, by + ( vertex[ 1 ] - by ) * k )
	return ( ax, ay ), c1, c2, ( bx, by )


def roundedCommands ( points, radius, closed ) :
	count = len( points )
	fillets = [ None ] * count
	indexes = range( count ) if closed else range( 1, count - 1 )
	for i in indexes :
		fillets[ i ] = digitFillet( points[ ( i - 1 ) % count ], points[ i ],
			points[ ( i + 1 ) % count ], radius )
	commands = []
	if closed :
		start = fillets[ 0 ][ 0 ] if fillets[ 0 ] else points[ 0 ]
		commands.append( ( 'm', start ) )
		for i in range( count ) :
			f = fillets[ i ]
			if f :
				a, c1, c2, b = f
				if i > 0 :
					commands.append( ( 'l', a ) )
				commands.append( ( 'c', ( c1, c2, b ) ) )
			elif i > 0 :
				commands.append( ( 'l', points[ i ] ) )
		commands.append( ( 'l', start ) )
	else :
		commands.append( ( 'm', points[ 0 ] ) )
		for i in range( 1, count - 1 ) :
			f = fillets[ i ]
			if f :
				a, c1, c2, b = f
				commands.append( ( 'l', a ) )
				commands.append( ( 'c', ( c1, c2, b ) ) )
			else :
				commands.append( ( 'l', points[ i ] ) )
		commands.append( ( 'l', points[ -1 ] ) )
	return commands, closed


def buildDigits ( font ) :
	for name, paths in DIGIT_PATHS.items() :
		glyph = font[ name ]
		pen = glyph.glyphPen( replace = True )
		for points, closed in paths :
			commands, closed = roundedCommands( points, DIGIT_RADIUS, closed )
			for command, value in commands :
				if command == 'm' :
					pen.moveTo( value )
				elif command == 'l' :
					pen.lineTo( value )
				elif command == 'c' :
					pen.curveTo( *value )
			if closed :
				pen.closePath()
			else :
				pen.endPath()
		pen = None
		glyph.width = 700 if name == 'one' else 980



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
		return 2 if ch == '1' else 5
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

# Replace the Type A digit skeletons with the rectilinear Type B digits.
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
