#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# Parametric GOST 2.304-81 Type B glyph skeletons (digits, Cyrillic, Latin)
# constructed strictly on the GOST grid (1 cell = d = 140, cap h = 10d,
# x-height c = 7d, ascenders = 10d, descenders = -3d).
#
# All coordinates are in d units inside the glyph's ink box (0..w_d in X,
# 0..10 in Y) and describe the CENTRE LINE of the d-thick stroke.
# _pt() adds the 1d left sidebearing so every glyph has LSB = RSB = 1d
# (inter-character spacing a = 2d).

import math

D = 140.0
R_UP = 1.75    # unified corner radius for uppercase & digits (outer R = 2.25d)
R_LOW = 1.50   # unified corner radius for lowercase (outer R = 2.00d)


def _pt ( x, y ) :
	return ( ( x + 1.0 ) * D, y * D )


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


def _cubic ( cmds, c1x, c1y, c2x, c2y, x, y ) :
	cmds.append( ( 'c', ( _pt( c1x, c1y ), _pt( c2x, c2y ), _pt( x, y ) ) ) )


def _arc ( cmds, cx, cy, rx, ry, a0, a1 ) :
	for segment in _arcSegments( cx, cy, rx, ry, a0, a1 ) :
		cmds.append( ( 'c', segment ) )


def _poly ( *pts ) :
	cmds = _start( pts[ 0 ][ 0 ], pts[ 0 ][ 1 ] )
	for x, y in pts[ 1: ] :
		_line( cmds, x, y )
	return cmds


def _dot ( x, y ) :
	# Short 0.02d segment so circular stroke expands into a crisp d-diameter dot
	return _poly( ( x, y - 0.01 ), ( x, y + 0.01 ) )


def _roundedRect ( x0, y0, x1, y1, r ) :
	r = min( r, ( x1 - x0 ) / 2.0, ( y1 - y0 ) / 2.0 )
	cmds = _start( x0 + r, y0 )
	if x1 - r > x0 + r + 1e-6 :
		_line( cmds, x1 - r, y0 )
	_arc( cmds, x1 - r, y0 + r, r, r, -90.0, 0.0 )
	if y1 - r > y0 + r + 1e-6 :
		_line( cmds, x1, y1 - r )
	_arc( cmds, x1 - r, y1 - r, r, r, 0.0, 90.0 )
	if x1 - r > x0 + r + 1e-6 :
		_line( cmds, x0 + r, y1 )
	_arc( cmds, x0 + r, y1 - r, r, r, 90.0, 180.0 )
	if y1 - r > y0 + r + 1e-6 :
		_line( cmds, x0, y0 + r )
	_arc( cmds, x0 + r, y0 + r, r, r, 180.0, 270.0 )
	cmds.append( ( 'close', None ) )
	return cmds


def _rightBowl ( x0, y0, x1, y1, r ) :
	r = min( r, x1 - x0, ( y1 - y0 ) / 2.0 )
	cmds = _start( x0, y1 )
	if x1 - r > x0 + 1e-6 :
		_line( cmds, x1 - r, y1 )
	_arc( cmds, x1 - r, y1 - r, r, r, 90.0, 0.0 )
	if y1 - r > y0 + r + 1e-6 :
		_line( cmds, x1, y0 + r )
	_arc( cmds, x1 - r, y0 + r, r, r, 0.0, -90.0 )
	if x1 - r > x0 + 1e-6 :
		_line( cmds, x0, y0 )
	return cmds


def _leftBowl ( x0, y0, x1, y1, r ) :
	r = min( r, x1 - x0, ( y1 - y0 ) / 2.0 )
	cmds = _start( x1, y1 )
	if x0 + r < x1 - 1e-6 :
		_line( cmds, x0 + r, y1 )
	_arc( cmds, x0 + r, y1 - r, r, r, 90.0, 180.0 )
	if y1 - r > y0 + r + 1e-6 :
		_line( cmds, x0, y0 + r )
	_arc( cmds, x0 + r, y0 + r, r, r, 180.0, 270.0 )
	if x0 + r < x1 - 1e-6 :
		_line( cmds, x1, y0 )
	return cmds


# --------------------------------------------------------------------------
# Digits (GOST 2.304-81 Черт. 18)

def digitGlyphs () :
	R = R_UP
	g = {}

	zero_box = _roundedRect( 0.5, 0.5, 4.5, 9.5, R )
	g[ 'zero' ] = ( 5, [ zero_box ] )
	g[ 'zero.slash' ] = ( 5, [ zero_box, _poly( ( 0.75, 1.5 ), ( 4.25, 8.5 ) ) ] )
	g[ 'one' ] = ( 3, [ _poly( ( 0.5, 7.5 ), ( 2.5, 9.5 ), ( 2.5, 0.5 ) ) ] )

	a0 = math.radians( 165.0 )
	p2 = _start( 2.25 + R * math.cos( a0 ), 7.75 + R * math.sin( a0 ) )
	_arc( p2, 2.25, 7.75, R, R, 165.0, 90.0 )
	_line( p2, 2.75, 9.5 )
	_arc( p2, 2.75, 7.75, R, R, 90.0, 0.0 )
	_line( p2, 4.5, 7.25 )
	_arc( p2, 2.75, 7.25, R, R, 0.0, -32.0 )
	_line( p2, 0.5, 0.5 )
	_line( p2, 4.5, 0.5 )
	g[ 'two' ] = ( 5, [ p2 ] )

	p3u = _start( 0.5, 9.5 )
	_line( p3u, 2.75, 9.5 )
	_arc( p3u, 2.75, 7.75, R, R, 90.0, 0.0 )
	_line( p3u, 4.5, 7.25 )
	_arc( p3u, 2.75, 7.25, R, R, 0.0, -90.0 )
	_line( p3u, 1.5, 5.5 )
	p3l = _start( 2.75, 5.5 )
	_arc( p3l, 2.75, 3.75, R, R, 90.0, 0.0 )
	_line( p3l, 4.5, 2.25 )
	_arc( p3l, 2.75, 2.25, R, R, 0.0, -90.0 )
	_line( p3l, 0.5, 0.5 )
	g[ 'three' ] = ( 5, [ p3u, p3l ] )

	p3a = _start( 0.5, 9.5 )
	_line( p3a, 4.5, 9.5 )
	_line( p3a, 2.0, 5.5 )
	_line( p3a, 2.75, 5.5 )
	_arc( p3a, 2.75, 3.75, R, R, 90.0, 0.0 )
	_line( p3a, 4.5, 2.25 )
	_arc( p3a, 2.75, 2.25, R, R, 0.0, -90.0 )
	_line( p3a, 0.5, 0.5 )
	g[ 'three.alt' ] = ( 5, [ p3a ] )

	g[ 'four' ] = ( 6, [
		_poly( ( 2.5, 9.5 ), ( 0.5, 2.5 ), ( 5.35, 2.5 ) ),
		_poly( ( 4.0, 4.5 ), ( 4.0, 0.5 ) ),
	] )

	p5 = _start( 4.5, 9.5 )
	_line( p5, 0.5, 9.5 )
	_line( p5, 0.5, 5.5 )
	_line( p5, 2.75, 5.5 )
	_arc( p5, 2.75, 3.75, R, R, 90.0, 0.0 )
	_line( p5, 4.5, 2.25 )
	_arc( p5, 2.75, 2.25, R, R, 0.0, -90.0 )
	_line( p5, 0.5, 0.5 )
	g[ 'five' ] = ( 5, [ p5 ] )

	arm6 = _start( 0.5, 3.75 )
	_cubic( arm6, 0.5, 6.6, 1.7, 8.6, 3.5, 9.5 )
	g[ 'six' ] = ( 5, [ _roundedRect( 0.5, 0.5, 4.5, 5.5, R ), arm6 ] )

	g[ 'seven' ] = ( 5, [ _poly( ( 0.5, 8.5 ), ( 0.5, 9.5 ), ( 4.5, 9.5 ), ( 2.0, 0.5 ) ) ] )

	g[ 'eight' ] = ( 5, [
		_roundedRect( 0.5, 0.5, 4.5, 5.5, R ),
		_roundedRect( 0.5, 5.5, 4.5, 9.5, R ),
	] )

	arm9 = _start( 4.5, 6.25 )
	_cubic( arm9, 4.5, 3.4, 3.3, 1.4, 1.5, 0.5 )
	g[ 'nine' ] = ( 5, [ _roundedRect( 0.5, 4.5, 4.5, 9.5, R ), arm9 ] )

	return g


# --------------------------------------------------------------------------
# Cyrillic Uppercase (GOST 2.304-81 Черт. 8)

def cyrillicUpperGlyphs () :
	R = R_UP
	g = {}

	g[ 'А' ] = ( 7, [ _poly( ( 0.5, 0.5 ), ( 3.5, 9.5 ), ( 6.5, 0.5 ) ), _poly( ( 1.2, 2.5 ), ( 5.8, 2.5 ) ) ] )
	g[ 'Б' ] = ( 6, [ _poly( ( 5.5, 9.5 ), ( 0.5, 9.5 ), ( 0.5, 0.5 ) ), _rightBowl( 0.5, 0.5, 5.5, 5.5, R ) ] )
	g[ 'В' ] = ( 6, [
		_poly( ( 0.5, 0.5 ), ( 0.5, 9.5 ) ),
		_rightBowl( 0.5, 5.5, 5.0, 9.5, R ),
		_rightBowl( 0.5, 0.5, 5.5, 5.5, R ),
	] )
	g[ 'Г' ] = ( 5, [ _poly( ( 0.5, 0.5 ), ( 0.5, 9.5 ), ( 4.5, 9.5 ) ) ] )
	g[ 'Д' ] = ( 7, [
		_poly( ( 0.5, -1.0 ), ( 0.5, 0.5 ), ( 6.5, 0.5 ), ( 6.5, -1.0 ) ),
		_poly( ( 1.5, 0.5 ), ( 2.5, 9.5 ), ( 5.5, 9.5 ), ( 5.5, 0.5 ) ),
	] )
	g[ 'Е' ] = ( 5, [
		_poly( ( 4.5, 9.5 ), ( 0.5, 9.5 ), ( 0.5, 0.5 ), ( 4.5, 0.5 ) ),
		_poly( ( 0.5, 5.5 ), ( 3.5, 5.5 ) ),
	] )
	g[ 'Ё' ] = ( 5, g[ 'Е' ][ 1 ] + [ _dot( 1.5, 11.5 ), _dot( 3.5, 11.5 ) ] )
	g[ 'Ж' ] = ( 7, [
		_poly( ( 3.5, 0.5 ), ( 3.5, 9.5 ) ),
		_poly( ( 0.5, 9.5 ), ( 2.7, 5.5 ), ( 0.5, 0.5 ) ),
		_poly( ( 6.5, 9.5 ), ( 4.3, 5.5 ), ( 6.5, 0.5 ) ),
		_poly( ( 2.7, 5.5 ), ( 4.3, 5.5 ) ),
	] )

	a_z = math.radians( 145.0 )
	zt = _start( 2.25 + R * math.cos( a_z ), 7.75 + R * math.sin( a_z ) )
	_arc( zt, 2.25, 7.75, R, R, 145.0, 90.0 )
	_line( zt, 3.75, 9.5 )
	_arc( zt, 3.75, 7.75, R, R, 90.0, 0.0 )
	_line( zt, 5.5, 7.25 )
	_arc( zt, 3.75, 7.25, R, R, 0.0, -90.0 )
	_line( zt, 2.0, 5.5 )
	zb = _start( 3.75, 5.5 )
	_arc( zb, 3.75, 3.75, R, R, 90.0, 0.0 )
	_line( zb, 5.5, 2.25 )
	_arc( zb, 3.75, 2.25, R, R, 0.0, -90.0 )
	_line( zb, 2.25, 0.5 )
	_arc( zb, 2.25, 2.25, R, R, -90.0, -145.0 )
	g[ 'З' ] = ( 6, [ zt, zb ] )

	g[ 'И' ] = ( 6, [ _poly( ( 0.5, 9.5 ), ( 0.5, 0.5 ), ( 5.5, 9.5 ), ( 5.5, 0.5 ) ) ] )
	g[ 'Й' ] = ( 6, g[ 'И' ][ 1 ] + [ _poly( ( 2.0, 11.5 ), ( 4.0, 11.5 ) ) ] )
	g[ 'К' ] = ( 6, [
		_poly( ( 0.5, 0.5 ), ( 0.5, 9.5 ) ),
		_poly( ( 0.5, 4.5 ), ( 5.5, 9.5 ) ),
		_poly( ( 2.2, 6.2 ), ( 5.5, 0.5 ) ),
	] )
	g[ 'Л' ] = ( 6, [ _poly( ( 0.5, 0.5 ), ( 3.0, 9.5 ), ( 5.5, 9.5 ), ( 5.5, 0.5 ) ) ] )
	g[ 'М' ] = ( 7, [ _poly( ( 0.5, 0.5 ), ( 0.5, 9.5 ), ( 3.5, 3.5 ), ( 6.5, 9.5 ), ( 6.5, 0.5 ) ) ] )
	g[ 'Н' ] = ( 6, [
		_poly( ( 0.5, 0.5 ), ( 0.5, 9.5 ) ),
		_poly( ( 5.5, 0.5 ), ( 5.5, 9.5 ) ),
		_poly( ( 0.5, 5.5 ), ( 5.5, 5.5 ) ),
	] )
	g[ 'О' ] = ( 6, [ _roundedRect( 0.5, 0.5, 5.5, 9.5, R ) ] )
	g[ 'П' ] = ( 6, [ _poly( ( 0.5, 0.5 ), ( 0.5, 9.5 ), ( 5.5, 9.5 ), ( 5.5, 0.5 ) ) ] )
	g[ 'Р' ] = ( 6, [ _poly( ( 0.5, 0.5 ), ( 0.5, 9.5 ) ), _rightBowl( 0.5, 4.5, 5.5, 9.5, R ) ] )
	g[ 'С' ] = ( 6, [ _leftBowl( 0.5, 0.5, 5.5, 9.5, R ) ] )
	g[ 'Т' ] = ( 6, [ _poly( ( 0.5, 9.5 ), ( 5.5, 9.5 ) ), _poly( ( 3.0, 9.5 ), ( 3.0, 0.5 ) ) ] )

	ul = _start( 0.5, 9.5 )
	_line( ul, 0.5, 6.25 )
	_arc( ul, 2.25, 6.25, R, R, 180.0, 270.0 )
	_line( ul, 5.5, 4.5 )
	ur = _start( 5.5, 9.5 )
	_line( ur, 5.5, 2.25 )
	_arc( ur, 3.75, 2.25, R, R, 0.0, -90.0 )
	_line( ur, 1.5, 0.5 )
	g[ 'У' ] = ( 6, [ ul, ur ] )

	g[ 'Ф' ] = ( 7, [ _poly( ( 3.5, 0.5 ), ( 3.5, 9.5 ) ), _roundedRect( 0.5, 2.5, 6.5, 7.5, R ) ] )
	g[ 'Х' ] = ( 7, [ _poly( ( 0.5, 9.5 ), ( 6.5, 0.5 ) ), _poly( ( 6.5, 9.5 ), ( 0.5, 0.5 ) ) ] )
	g[ 'Ц' ] = ( 7, [
		_poly( ( 0.5, 9.5 ), ( 0.5, 0.5 ), ( 6.5, 0.5 ), ( 6.5, -1.5 ) ),
		_poly( ( 5.5, 9.5 ), ( 5.5, 0.5 ) ),
	] )

	chl = _start( 0.5, 9.5 )
	_line( chl, 0.5, 6.25 )
	_arc( chl, 2.25, 6.25, R, R, 180.0, 270.0 )
	_line( chl, 5.5, 4.5 )
	g[ 'Ч' ] = ( 6, [ chl, _poly( ( 5.5, 9.5 ), ( 5.5, 0.5 ) ) ] )

	g[ 'Ш' ] = ( 7, [
		_poly( ( 0.5, 9.5 ), ( 0.5, 0.5 ), ( 6.5, 0.5 ), ( 6.5, 9.5 ) ),
		_poly( ( 3.5, 9.5 ), ( 3.5, 0.5 ) ),
	] )
	g[ 'Щ' ] = ( 8, [
		_poly( ( 0.5, 9.5 ), ( 0.5, 0.5 ), ( 7.5, 0.5 ), ( 7.5, -1.5 ) ),
		_poly( ( 3.5, 9.5 ), ( 3.5, 0.5 ) ),
		_poly( ( 6.5, 9.5 ), ( 6.5, 0.5 ) ),
	] )
	g[ 'Ъ' ] = ( 7, [ _poly( ( 0.5, 9.5 ), ( 2.5, 9.5 ), ( 2.5, 0.5 ) ), _rightBowl( 2.5, 0.5, 6.5, 5.5, R ) ] )
	g[ 'Ы' ] = ( 7, [
		_poly( ( 0.5, 0.5 ), ( 0.5, 9.5 ) ),
		_rightBowl( 0.5, 0.5, 4.5, 5.5, R ),
		_poly( ( 6.5, 0.5 ), ( 6.5, 9.5 ) ),
	] )
	g[ 'Ь' ] = ( 6, [ _poly( ( 0.5, 0.5 ), ( 0.5, 9.5 ) ), _rightBowl( 0.5, 0.5, 5.5, 5.5, R ) ] )
	g[ 'Э' ] = ( 6, [ _rightBowl( 0.5, 0.5, 5.5, 9.5, R ), _poly( ( 2.0, 5.5 ), ( 5.5, 5.5 ) ) ] )
	g[ 'Ю' ] = ( 7, [
		_poly( ( 0.5, 0.5 ), ( 0.5, 9.5 ) ),
		_poly( ( 0.5, 5.5 ), ( 2.5, 5.5 ) ),
		_roundedRect( 2.5, 0.5, 6.5, 9.5, R ),
	] )
	g[ 'Я' ] = ( 6, [
		_poly( ( 5.5, 0.5 ), ( 5.5, 9.5 ) ),
		_leftBowl( 0.5, 4.5, 5.5, 9.5, R ),
		_poly( ( 2.75, 4.5 ), ( 0.5, 0.5 ) ),
	] )

	return g


# --------------------------------------------------------------------------
# Cyrillic Lowercase (GOST 2.304-81 Черт. 8, x-height = 7d)

def cyrillicLowerGlyphs () :
	r = R_LOW
	g = {}

	# а (w=5.5): GOST 2.304-81 Type B single-story а (square top-right corner,
	# rounded left bowl curving into right stem, and clear bottom-right tail)
	a_bowl = _start( 2.75, 0.5 )
	_line( a_bowl, 2.0, 0.5 )
	_arc( a_bowl, 2.0, 2.0, r, r, 270.0, 180.0 )
	_line( a_bowl, 0.5, 5.0 )
	_arc( a_bowl, 2.0, 5.0, r, r, 180.0, 90.0 )
	_line( a_bowl, 4.5, 6.5 )
	_line( a_bowl, 4.5, 2.25 )
	_arc( a_bowl, 2.75, 2.25, 1.75, 1.75, 0.0, -90.0 )
	a_tail = _start( 4.5, 2.25 )
	_line( a_tail, 4.5, 1.25 )
	_arc( a_tail, 5.25, 1.25, 0.75, 0.75, 180.0, 270.0 )
	g[ 'а' ] = ( 5.5, [ a_bowl, a_tail ] )

	# б (w=5): lower bowl 0.5..4.5, 0.5..6.5 + top neck curving up-left to (0.5, 9.5)->(4.5, 9.5)
	b_neck = _start( 2.0, 6.5 )
	_cubic( b_neck, 0.5, 7.5, 0.5, 8.8, 0.5, 9.5 )
	_line( b_neck, 4.5, 9.5 )
	g[ 'б' ] = ( 5, [ _roundedRect( 0.5, 0.5, 4.5, 6.5, r ), b_neck ] )

	# в (w=5): tall 10d cursive-rectilinear в
	v_top = _start( 0.5, 5.0 )
	_line( v_top, 0.5, 8.25 )
	_arc( v_top, 1.75, 8.25, 1.25, 1.25, 180.0, 0.0 )
	_line( v_top, 3.0, 7.75 )
	_arc( v_top, 1.75, 7.75, 1.25, 1.25, 0.0, -90.0 )
	g[ 'в' ] = ( 5, [ _roundedRect( 0.5, 0.5, 4.5, 6.5, r ), v_top ] )

	# г (w=5): GOST 2.304-81 Type B lowercase г (smooth top/bottom arches connected
	# by a single diagonal from upper-right to lower-left, per GOST Черт. 15/16)
	g_c = _start( 0.50, 6.00 )
	_cubic( g_c, 1.04, 6.33, 1.70, 6.50, 2.50, 6.50 )
	_cubic( g_c, 3.47, 6.50, 4.50, 6.09, 4.50, 5.33 )
	_cubic( g_c, 4.50, 4.90, 4.34, 4.59, 4.02, 4.39 )
	_line( g_c, 0.96, 2.50 )
	_cubic( g_c, 0.65, 2.31, 0.50, 2.03, 0.50, 1.67 )
	_cubic( g_c, 0.50, 0.83, 1.39, 0.50, 2.50, 0.50 )
	_cubic( g_c, 3.28, 0.50, 3.96, 0.67, 4.50, 1.00 )
	g[ 'г' ] = ( 5, [ g_c ] )

	# д (w=5): tall 10d cursive-rectilinear д
	d_top = _start( 4.5, 5.0 )
	_line( d_top, 4.5, 8.0 )
	_arc( d_top, 3.0, 8.0, r, r, 0.0, 90.0 )
	_line( d_top, 1.5, 9.5 )
	g[ 'д' ] = ( 5, [ _roundedRect( 0.5, 0.5, 4.5, 6.5, r ), d_top ] )

	# е (w=5)
	e_c = _start( 0.5, 3.5 )
	_line( e_c, 4.5, 3.5 )
	_line( e_c, 4.5, 5.0 )
	_arc( e_c, 3.0, 5.0, r, r, 0.0, 90.0 )
	_line( e_c, 2.0, 6.5 )
	_arc( e_c, 2.0, 5.0, r, r, 90.0, 180.0 )
	_line( e_c, 0.5, 2.0 )
	_arc( e_c, 2.0, 2.0, r, r, 180.0, 270.0 )
	_line( e_c, 4.5, 0.5 )
	g[ 'е' ] = ( 5, [ e_c ] )
	g[ 'ё' ] = ( 5, [ e_c, _dot( 1.5, 8.5 ), _dot( 3.5, 8.5 ) ] )

	# ж (w=7)
	g[ 'ж' ] = ( 7, [
		_poly( ( 3.5, 0.5 ), ( 3.5, 6.5 ) ),
		_poly( ( 0.5, 6.5 ), ( 2.7, 3.5 ), ( 0.5, 0.5 ) ),
		_poly( ( 6.5, 6.5 ), ( 4.3, 3.5 ), ( 6.5, 0.5 ) ),
		_poly( ( 2.7, 3.5 ), ( 4.3, 3.5 ) ),
	] )

	# з (w=5)
	z_l = _start( 0.5, 6.5 )
	_line( z_l, 3.0, 6.5 )
	_arc( z_l, 3.0, 5.25, 1.25, 1.25, 90.0, -90.0 )
	_line( z_l, 1.5, 4.0 )
	z_lb = _start( 3.0, 4.0 )
	_arc( z_lb, 3.0, 2.5, r, r, 90.0, 0.0 )
	_line( z_lb, 4.5, 2.0 )
	_arc( z_lb, 3.0, 2.0, r, r, 0.0, -90.0 )
	_line( z_lb, 0.5, 0.5 )
	g[ 'з' ] = ( 5, [ z_l, z_lb ] )

	# и (w=5)
	i_l = _start( 0.5, 6.5 )
	_line( i_l, 0.5, 2.0 )
	_arc( i_l, 2.0, 2.0, r, r, 180.0, 270.0 )
	_line( i_l, 4.5, 0.5 )
	g[ 'и' ] = ( 5, [ i_l, _poly( ( 4.5, 6.5 ), ( 4.5, 0.5 ) ) ] )
	g[ 'й' ] = ( 5, g[ 'и' ][ 1 ] + [ _poly( ( 1.5, 8.5 ), ( 3.5, 8.5 ) ) ] )

	# к (w=5)
	g[ 'к' ] = ( 5, [
		_poly( ( 0.5, 0.5 ), ( 0.5, 6.5 ) ),
		_poly( ( 0.5, 3.0 ), ( 4.5, 6.5 ) ),
		_poly( ( 1.9, 4.2 ), ( 4.5, 0.5 ) ),
	] )

	# л (w=5)
	g[ 'л' ] = ( 5, [ _poly( ( 0.5, 0.5 ), ( 2.5, 6.5 ), ( 4.5, 6.5 ), ( 4.5, 0.5 ) ) ] )

	# м (w=7)
	g[ 'м' ] = ( 7, [ _poly( ( 0.5, 0.5 ), ( 0.5, 6.5 ), ( 3.5, 2.5 ), ( 6.5, 6.5 ), ( 6.5, 0.5 ) ) ] )

	# н (w=5)
	g[ 'н' ] = ( 5, [
		_poly( ( 0.5, 0.5 ), ( 0.5, 6.5 ) ),
		_poly( ( 4.5, 0.5 ), ( 4.5, 6.5 ) ),
		_poly( ( 0.5, 3.5 ), ( 4.5, 3.5 ) ),
	] )

	# о (w=5)
	g[ 'о' ] = ( 5, [ _roundedRect( 0.5, 0.5, 4.5, 6.5, r ) ] )

	# п (w=5)
	p_l = _start( 0.5, 0.5 )
	_line( p_l, 0.5, 6.5 )
	_line( p_l, 3.0, 6.5 )
	_arc( p_l, 3.0, 5.0, r, r, 90.0, 0.0 )
	_line( p_l, 4.5, 0.5 )
	g[ 'п' ] = ( 5, [ p_l ] )

	# р (w=5)
	g[ 'р' ] = ( 5, [ _poly( ( 0.5, -2.5 ), ( 0.5, 6.5 ) ), _rightBowl( 0.5, 0.5, 4.5, 6.5, r ) ] )

	# с (w=4)
	g[ 'с' ] = ( 4, [ _leftBowl( 0.5, 0.5, 3.5, 6.5, r ) ] )

	# т (w=7)
	t_l = _start( 0.5, 0.5 )
	_line( t_l, 0.5, 6.5 )
	_line( t_l, 5.0, 6.5 )
	_arc( t_l, 5.0, 5.0, r, r, 90.0, 0.0 )
	_line( t_l, 6.5, 0.5 )
	g[ 'т' ] = ( 7, [ t_l, _poly( ( 3.5, 6.5 ), ( 3.5, 0.5 ) ) ] )

	# у (w=5)
	u_l = _start( 0.5, 6.5 )
	_line( u_l, 0.5, 2.0 )
	_arc( u_l, 2.0, 2.0, r, r, 180.0, 270.0 )
	_line( u_l, 4.5, 0.5 )
	u_r = _start( 4.5, 6.5 )
	_line( u_r, 4.5, -1.0 )
	_arc( u_r, 3.0, -1.0, r, r, 0.0, -90.0 )
	_line( u_r, 1.5, -2.5 )
	g[ 'у' ] = ( 5, [ u_l, u_r ] )

	# ф (w=7)
	g[ 'ф' ] = ( 7, [ _poly( ( 3.5, -2.5 ), ( 3.5, 8.5 ) ), _roundedRect( 0.5, 0.5, 6.5, 6.5, R_UP ) ] )

	# х (w=5)
	g[ 'х' ] = ( 5, [ _poly( ( 0.5, 6.5 ), ( 4.5, 0.5 ) ), _poly( ( 4.5, 6.5 ), ( 0.5, 0.5 ) ) ] )

	# ц (w=6)
	ts_l = _start( 0.5, 6.5 )
	_line( ts_l, 0.5, 2.0 )
	_arc( ts_l, 2.0, 2.0, r, r, 180.0, 270.0 )
	_line( ts_l, 5.5, 0.5 )
	_line( ts_l, 5.5, -1.5 )
	g[ 'ц' ] = ( 6, [ ts_l, _poly( ( 4.5, 6.5 ), ( 4.5, 0.5 ) ) ] )

	# ч (w=5)
	ch_l = _start( 0.5, 6.5 )
	_line( ch_l, 0.5, 4.5 )
	_arc( ch_l, 2.0, 4.5, r, r, 180.0, 270.0 )
	_line( ch_l, 4.5, 3.0 )
	g[ 'ч' ] = ( 5, [ ch_l, _poly( ( 4.5, 6.5 ), ( 4.5, 0.5 ) ) ] )

	# ш (w=7)
	sh_l = _start( 0.5, 6.5 )
	_line( sh_l, 0.5, 2.0 )
	_arc( sh_l, 2.0, 2.0, r, r, 180.0, 270.0 )
	_line( sh_l, 6.5, 0.5 )
	g[ 'ш' ] = ( 7, [ sh_l, _poly( ( 3.5, 6.5 ), ( 3.5, 0.5 ) ), _poly( ( 6.5, 6.5 ), ( 6.5, 0.5 ) ) ] )

	# щ (w=8)
	shch_l = _start( 0.5, 6.5 )
	_line( shch_l, 0.5, 2.0 )
	_arc( shch_l, 2.0, 2.0, r, r, 180.0, 270.0 )
	_line( shch_l, 7.5, 0.5 )
	_line( shch_l, 7.5, -1.5 )
	g[ 'щ' ] = ( 8, [ shch_l, _poly( ( 3.5, 6.5 ), ( 3.5, 0.5 ) ), _poly( ( 6.5, 6.5 ), ( 6.5, 0.5 ) ) ] )

	# ъ (w=6)
	g[ 'ъ' ] = ( 6, [ _poly( ( 0.5, 6.5 ), ( 2.0, 6.5 ), ( 2.0, 0.5 ) ), _rightBowl( 2.0, 0.5, 5.5, 4.0, r ) ] )

	# ы (w=6)
	g[ 'ы' ] = ( 6, [
		_poly( ( 0.5, 0.5 ), ( 0.5, 6.5 ) ),
		_rightBowl( 0.5, 0.5, 3.75, 4.0, 1.25 ),
		_poly( ( 5.5, 0.5 ), ( 5.5, 6.5 ) ),
	] )

	# ь (w=5)
	g[ 'ь' ] = ( 5, [ _poly( ( 0.5, 0.5 ), ( 0.5, 6.5 ) ), _rightBowl( 0.5, 0.5, 4.5, 4.0, r ) ] )

	# э (w=5)
	g[ 'э' ] = ( 5, [ _rightBowl( 0.5, 0.5, 4.5, 6.5, r ), _poly( ( 1.5, 3.5 ), ( 4.5, 3.5 ) ) ] )

	# ю (w=6)
	g[ 'ю' ] = ( 6, [
		_poly( ( 0.5, 0.5 ), ( 0.5, 6.5 ) ),
		_poly( ( 0.5, 3.5 ), ( 2.0, 3.5 ) ),
		_roundedRect( 2.0, 0.5, 5.5, 6.5, r ),
	] )

	# я (w=5)
	g[ 'я' ] = ( 5, [
		_poly( ( 4.5, 0.5 ), ( 4.5, 6.5 ) ),
		_leftBowl( 0.5, 3.0, 4.5, 6.5, r ),
		_poly( ( 2.25, 3.0 ), ( 0.5, 0.5 ) ),
	] )

	return g


# --------------------------------------------------------------------------
# Latin Uppercase (GOST 2.304-81 Черт. 12)

def latinUpperGlyphs ( cyr_up ) :
	R = R_UP
	g = {}

	# Shared exact shapes with Cyrillic uppercase
	g[ 'A' ] = cyr_up[ 'А' ]
	g[ 'B' ] = cyr_up[ 'В' ]
	g[ 'C' ] = cyr_up[ 'С' ]
	g[ 'E' ] = cyr_up[ 'Е' ]
	g[ 'H' ] = cyr_up[ 'Н' ]
	g[ 'K' ] = cyr_up[ 'К' ]
	g[ 'M' ] = cyr_up[ 'М' ]
	g[ 'O' ] = cyr_up[ 'О' ]
	g[ 'P' ] = cyr_up[ 'Р' ]
	g[ 'T' ] = cyr_up[ 'Т' ]
	g[ 'X' ] = cyr_up[ 'Х' ]

	g[ 'D' ] = ( 6, [ _poly( ( 0.5, 0.5 ), ( 0.5, 9.5 ) ), _rightBowl( 0.5, 0.5, 5.5, 9.5, R ) ] )
	g[ 'F' ] = ( 5, [ _poly( ( 4.5, 9.5 ), ( 0.5, 9.5 ), ( 0.5, 0.5 ) ), _poly( ( 0.5, 5.5 ), ( 3.5, 5.5 ) ) ] )
	g[ 'G' ] = ( 6, [
		_leftBowl( 0.5, 0.5, 5.5, 9.5, R ),
		_poly( ( 5.5, 0.5 ), ( 5.5, 4.5 ), ( 3.5, 4.5 ) ),
	] )
	g[ 'I' ] = ( 1, [ _poly( ( 0.5, 0.5 ), ( 0.5, 9.5 ) ) ] )

	j_c = _start( 3.5, 9.5 )
	_line( j_c, 3.5, 2.25 )
	_arc( j_c, 1.75, 2.25, R, R, 0.0, -90.0 )
	_line( j_c, 0.5, 0.5 )
	g[ 'J' ] = ( 4, [ j_c ] )

	g[ 'L' ] = ( 5, [ _poly( ( 0.5, 9.5 ), ( 0.5, 0.5 ), ( 4.5, 0.5 ) ) ] )
	g[ 'N' ] = ( 6, [ _poly( ( 0.5, 0.5 ), ( 0.5, 9.5 ), ( 5.5, 0.5 ), ( 5.5, 9.5 ) ) ] )
	g[ 'Q' ] = ( 6, [ _roundedRect( 0.5, 0.5, 5.5, 9.5, R ), _poly( ( 3.5, 2.5 ), ( 5.5, 0.5 ) ) ] )
	g[ 'R' ] = ( 6, [
		_poly( ( 0.5, 0.5 ), ( 0.5, 9.5 ) ),
		_rightBowl( 0.5, 4.5, 5.5, 9.5, R ),
		_poly( ( 3.5, 4.5 ), ( 5.5, 0.5 ) ),
	] )

	# S (w=6): rectilinear with rounded corners R=1.75
	s_c = _start( 5.5, 9.5 )
	_line( s_c, 2.25, 9.5 )
	_arc( s_c, 2.25, 7.75, R, R, 90.0, 180.0 )
	_line( s_c, 0.5, 7.25 )
	_arc( s_c, 2.25, 7.25, R, R, 180.0, 270.0 )
	_line( s_c, 3.75, 5.5 )
	_arc( s_c, 3.75, 3.75, R, R, 90.0, 0.0 )
	_line( s_c, 5.5, 2.25 )
	_arc( s_c, 3.75, 2.25, R, R, 0.0, -90.0 )
	_line( s_c, 0.5, 0.5 )
	g[ 'S' ] = ( 6, [ s_c ] )

	u_c = _start( 0.5, 9.5 )
	_line( u_c, 0.5, 2.25 )
	_arc( u_c, 2.25, 2.25, R, R, 180.0, 270.0 )
	_line( u_c, 3.75, 0.5 )
	_arc( u_c, 3.75, 2.25, R, R, -90.0, 0.0 )
	_line( u_c, 5.5, 9.5 )
	g[ 'U' ] = ( 6, [ u_c ] )

	g[ 'V' ] = ( 7, [ _poly( ( 0.5, 9.5 ), ( 3.5, 0.5 ), ( 6.5, 9.5 ) ) ] )
	g[ 'W' ] = ( 8, [ _poly( ( 0.5, 9.5 ), ( 2.25, 0.5 ), ( 4.0, 6.5 ), ( 5.75, 0.5 ), ( 7.5, 9.5 ) ) ] )
	g[ 'Y' ] = ( 7, [ _poly( ( 0.5, 9.5 ), ( 3.5, 4.5 ), ( 6.5, 9.5 ) ), _poly( ( 3.5, 4.5 ), ( 3.5, 0.5 ) ) ] )
	g[ 'Z' ] = ( 6, [ _poly( ( 0.5, 9.5 ), ( 5.5, 9.5 ), ( 0.5, 0.5 ), ( 5.5, 0.5 ) ) ] )

	return g


# --------------------------------------------------------------------------
# Latin Lowercase (GOST 2.304-81 Черт. 12, x-height = 7d)

def latinLowerGlyphs ( cyr_low ) :
	r = R_LOW
	g = {}

	# Shared exact shapes with Cyrillic lowercase
	g[ 'a' ] = cyr_low[ 'а' ]
	g[ 'c' ] = cyr_low[ 'с' ]
	g[ 'e' ] = cyr_low[ 'е' ]
	g[ 'm' ] = cyr_low[ 'т' ]
	g[ 'n' ] = cyr_low[ 'п' ]
	g[ 'o' ] = cyr_low[ 'о' ]
	g[ 'p' ] = cyr_low[ 'р' ]
	g[ 'u' ] = cyr_low[ 'и' ]
	g[ 'x' ] = cyr_low[ 'х' ]
	g[ 'y' ] = cyr_low[ 'у' ]

	g[ 'b' ] = ( 5, [ _poly( ( 0.5, 0.5 ), ( 0.5, 9.5 ) ), _rightBowl( 0.5, 0.5, 4.5, 6.5, r ) ] )
	g[ 'd' ] = ( 5, [ _poly( ( 4.5, 0.5 ), ( 4.5, 9.5 ) ), _leftBowl( 0.5, 0.5, 4.5, 6.5, r ) ] )

	f_c = _start( 1.5, 0.5 )
	_line( f_c, 1.5, 8.0 )
	_arc( f_c, 3.0, 8.0, r, r, 180.0, 90.0 )
	_line( f_c, 3.5, 9.5 )
	g[ 'f' ] = ( 4, [ f_c, _poly( ( 0.5, 6.5 ), ( 3.5, 6.5 ) ) ] )

	g_tail = _start( 4.5, 6.5 )
	_line( g_tail, 4.5, -1.0 )
	_arc( g_tail, 3.0, -1.0, r, r, 0.0, -90.0 )
	_line( g_tail, 1.5, -2.5 )
	g[ 'g' ] = ( 5, [ _leftBowl( 0.5, 0.5, 4.5, 6.5, r ), g_tail ] )

	h_c = _start( 0.5, 6.5 )
	_line( h_c, 3.0, 6.5 )
	_arc( h_c, 3.0, 5.0, r, r, 90.0, 0.0 )
	_line( h_c, 4.5, 0.5 )
	g[ 'h' ] = ( 5, [ _poly( ( 0.5, 0.5 ), ( 0.5, 9.5 ) ), h_c ] )

	g[ 'i' ] = ( 1, [ _poly( ( 0.5, 0.5 ), ( 0.5, 6.5 ) ), _dot( 0.5, 8.5 ) ] )

	j_c = _start( 2.5, 6.5 )
	_line( j_c, 2.5, -1.0 )
	_arc( j_c, 1.0, -1.0, r, r, 0.0, -90.0 )
	_line( j_c, 0.5, -2.5 )
	g[ 'j' ] = ( 3, [ j_c, _dot( 2.5, 8.5 ) ] )

	g[ 'k' ] = ( 5, [
		_poly( ( 0.5, 0.5 ), ( 0.5, 9.5 ) ),
		_poly( ( 0.5, 3.0 ), ( 4.5, 6.5 ) ),
		_poly( ( 1.9, 4.2 ), ( 4.5, 0.5 ) ),
	] )

	l_c = _start( 0.5, 9.5 )
	_line( l_c, 0.5, 2.0 )
	_arc( l_c, 2.0, 2.0, r, r, 180.0, 270.0 )
	_line( l_c, 2.5, 0.5 )
	g[ 'l' ] = ( 3, [ l_c ] )

	g[ 'q' ] = ( 5, [ _poly( ( 4.5, -2.5 ), ( 4.5, 6.5 ) ), _leftBowl( 0.5, 0.5, 4.5, 6.5, r ) ] )

	r_c = _start( 0.5, 0.5 )
	_line( r_c, 0.5, 6.5 )
	_line( r_c, 2.0, 6.5 )
	_arc( r_c, 2.0, 5.0, r, r, 90.0, 0.0 )
	g[ 'r' ] = ( 4, [ r_c ] )

	# s (w=5): rectilinear with rounded corners
	sr = 1.25
	s_c = _start( 4.5, 6.5 )
	_line( s_c, 1.75, 6.5 )
	_arc( s_c, 1.75, 5.25, sr, sr, 90.0, 180.0 )
	_line( s_c, 0.5, 4.75 )
	_arc( s_c, 1.75, 4.75, sr, sr, 180.0, 270.0 )
	_line( s_c, 3.25, 3.5 )
	_arc( s_c, 3.25, 2.25, sr, sr, 90.0, 0.0 )
	_line( s_c, 4.5, 1.75 )
	_arc( s_c, 3.25, 1.75, sr, sr, 0.0, -90.0 )
	_line( s_c, 0.5, 0.5 )
	g[ 's' ] = ( 5, [ s_c ] )

	t_c = _start( 1.5, 9.5 )
	_line( t_c, 1.5, 2.0 )
	_arc( t_c, 3.0, 2.0, r, r, 180.0, 270.0 )
	_line( t_c, 3.5, 0.5 )
	g[ 't' ] = ( 4, [ t_c, _poly( ( 0.5, 6.5 ), ( 3.5, 6.5 ) ) ] )

	g[ 'v' ] = ( 5, [ _poly( ( 0.5, 6.5 ), ( 2.5, 0.5 ), ( 4.5, 6.5 ) ) ] )
	g[ 'w' ] = ( 7, [ _poly( ( 0.5, 6.5 ), ( 2.0, 0.5 ), ( 3.5, 4.5 ), ( 5.0, 0.5 ), ( 6.5, 6.5 ) ) ] )
	g[ 'z' ] = ( 5, [ _poly( ( 0.5, 6.5 ), ( 4.5, 6.5 ), ( 0.5, 0.5 ), ( 4.5, 0.5 ) ) ] )

	return g


def _circle ( cx, cy, r ) :
	cmds = _start( cx + r, cy )
	_arc( cmds, cx, cy, r, r, 0.0, 360.0 )
	cmds.append( ( 'close', None ) )
	return cmds


def _arrowHead ( x, y, dx, dy, length = 2.0, half_w = 0.75 ) :
	# Returns two strokes forming a crisp ESKD arrowhead pointing in (dx, dy) ending at (x, y)
	norm = math.hypot( dx, dy )
	ux, uy = dx / norm, dy / norm
	px, py = -uy, ux
	bx, by = x - ux * length, y - uy * length
	return _poly( ( bx + px * half_w, by + py * half_w ), ( x, y ), ( bx - px * half_w, by - py * half_w ) )


def _circledLetter ( letter_cmds, cx = 4.5, cy = 5.0, r_circ = 4.0, scale = 0.52, lw = 5.0 ) :
	# Scales a 0..lw x 0..10 uppercase letter into a crisp circle of radius r_circ
	ox = cx - ( lw * scale ) / 2.0
	oy = cy - ( 10.0 * scale ) / 2.0
	scaled = []
	for cmds in letter_cmds :
		nc = []
		for cmd, val in cmds :
			if cmd in ( 'm', 'l' ) :
				x = ( val[ 0 ] / D - 1.0 ) * scale + ox
				y = ( val[ 1 ] / D ) * scale + oy
				nc.append( ( cmd, _pt( x, y ) ) )
			elif cmd == 'c' :
				p1, p2, p3 = val
				nc.append( ( 'c', tuple(
					_pt( ( p[ 0 ] / D - 1.0 ) * scale + ox, ( p[ 1 ] / D ) * scale + oy )
					for p in ( p1, p2, p3 )
				) ) )
			else :
				nc.append( ( cmd, val ) )
		scaled.append( nc )
	return [ _circle( cx, cy, r_circ ) ] + scaled


# --------------------------------------------------------------------------
# Greek Uppercase & Lowercase (GOST 2.304-81 Черт. 15-16)

def greekUpperGlyphs ( cyr_up, lat_up ) :
	R = R_UP
	g = {}

	# Shared exact shapes with Cyrillic/Latin uppercase
	g[ 'Α' ] = cyr_up[ 'А' ]
	g[ 'Β' ] = cyr_up[ 'В' ]
	g[ 'Γ' ] = cyr_up[ 'Г' ]
	g[ 'Ε' ] = cyr_up[ 'Е' ]
	g[ 'Ζ' ] = lat_up[ 'Z' ]
	g[ 'Η' ] = cyr_up[ 'Н' ]
	g[ 'Ι' ] = lat_up[ 'I' ]
	g[ 'Κ' ] = cyr_up[ 'К' ]
	g[ 'Μ' ] = cyr_up[ 'М' ]
	g[ 'Ν' ] = lat_up[ 'N' ]
	g[ 'Ο' ] = cyr_up[ 'О' ]
	g[ 'Π' ] = cyr_up[ 'П' ]
	g[ 'Ρ' ] = cyr_up[ 'Р' ]
	g[ 'Τ' ] = cyr_up[ 'Т' ]
	g[ 'Υ' ] = lat_up[ 'Y' ]
	g[ 'Φ' ] = cyr_up[ 'Ф' ]
	g[ 'Χ' ] = cyr_up[ 'Х' ]

	# Δ (w=7)
	g[ 'Δ' ] = ( 7, [ _poly( ( 0.5, 0.5 ), ( 3.5, 9.5 ), ( 6.5, 0.5 ), ( 0.5, 0.5 ) ) ] )
	# Θ (w=6)
	g[ 'Θ' ] = ( 6, [ _roundedRect( 0.5, 0.5, 5.5, 9.5, R ), _poly( ( 1.75, 5.0 ), ( 4.25, 5.0 ) ) ] )
	# Λ (w=7)
	g[ 'Λ' ] = ( 7, [ _poly( ( 0.5, 0.5 ), ( 3.5, 9.5 ), ( 6.5, 0.5 ) ) ] )
	# Ξ (w=6)
	g[ 'Ξ' ] = ( 6, [
		_poly( ( 0.5, 9.5 ), ( 5.5, 9.5 ) ),
		_poly( ( 1.25, 5.5 ), ( 4.75, 5.5 ) ),
		_poly( ( 0.5, 0.5 ), ( 5.5, 0.5 ) ),
	] )
	# Σ (w=6)
	g[ 'Σ' ] = ( 6, [ _poly( ( 5.5, 9.5 ), ( 0.5, 9.5 ), ( 3.5, 5.0 ), ( 0.5, 0.5 ), ( 5.5, 0.5 ) ) ] )
	# Ψ (w=7)
	psi_cup = _start( 0.5, 9.5 )
	_line( psi_cup, 0.5, 5.25 )
	_arc( psi_cup, 2.25, 5.25, R, R, 180.0, 270.0 )
	_line( psi_cup, 4.75, 3.5 )
	_arc( psi_cup, 4.75, 5.25, R, R, -90.0, 0.0 )
	_line( psi_cup, 6.5, 9.5 )
	g[ 'Ψ' ] = ( 7, [ _poly( ( 3.5, 0.5 ), ( 3.5, 9.5 ) ), psi_cup ] )
	# Ω (w=7) and Ω (U+2126)
	om = _start( 0.5, 0.5 )
	_line( om, 2.25, 0.5 )
	_line( om, 0.5, 3.5 )
	_line( om, 0.5, 7.75 )
	_arc( om, 2.25, 7.75, R, R, 180.0, 90.0 )
	_line( om, 4.75, 9.5 )
	_arc( om, 4.75, 7.75, R, R, 90.0, 0.0 )
	_line( om, 6.5, 3.5 )
	_line( om, 4.75, 0.5 )
	_line( om, 6.5, 0.5 )
	g[ 'Ω' ] = ( 7, [ om ] )
	g[ '\u2126' ] = g[ 'Ω' ]

	return g


def greekLowerGlyphs ( cyr_low ) :
	r = R_LOW
	g = {}

	# α (w=6): rectilinear rounded loop + crossing right legs
	al = _start( 5.5, 6.5 )
	_line( al, 4.0, 1.5 )
	_arc( al, 2.5, 2.0, r, r, -30.0, -90.0 )
	_line( al, 2.0, 0.5 )
	_arc( al, 2.0, 2.0, r, r, 270.0, 180.0 )
	_line( al, 0.5, 5.0 )
	_arc( al, 2.0, 5.0, r, r, 180.0, 90.0 )
	_line( al, 2.5, 6.5 )
	_arc( al, 2.5, 5.0, r, r, 90.0, 30.0 )
	_line( al, 5.5, 0.5 )
	g[ 'α' ] = ( 6, [ al ] )

	# β (w=5): tall 10d + descender -2.5d
	g[ 'β' ] = ( 5, [
		_poly( ( 0.5, -2.5 ), ( 0.5, 9.5 ) ),
		_rightBowl( 0.5, 5.5, 4.0, 9.5, r ),
		_rightBowl( 0.5, 0.5, 4.5, 5.5, r ),
	] )

	# γ (w=5)
	g[ 'γ' ] = ( 5, [ _poly( ( 0.5, 6.5 ), ( 2.5, 0.5 ) ), _poly( ( 4.5, 6.5 ), ( 1.5, -2.5 ) ) ] )

	# δ (w=5): lower bowl + curved upper hood
	dh = _start( 2.25, 6.5 )
	_cubic( dh, 0.5, 7.3, 0.5, 9.5, 2.25, 9.5 )
	_line( dh, 4.25, 9.5 )
	g[ 'δ' ] = ( 5, [ _roundedRect( 0.5, 0.5, 4.5, 6.5, r ), dh ] )

	# ε (w=5): left-facing double bowl
	g[ 'ε' ] = ( 5, [
		_leftBowl( 0.5, 3.5, 4.5, 6.5, 1.25 ),
		_leftBowl( 0.5, 0.5, 4.5, 3.5, 1.25 ),
	] )

	# ζ (w=5)
	zt = _start( 1.0, 9.5 )
	_line( zt, 4.5, 9.5 )
	_line( zt, 0.5, 4.5 )
	_line( zt, 0.5, 2.0 )
	_arc( zt, 2.0, 2.0, r, r, 180.0, 270.0 )
	_line( zt, 3.25, 0.5 )
	_arc( zt, 3.25, -0.75, 1.25, 1.25, 90.0, -90.0 )
	_line( zt, 2.0, -2.0 )
	g[ 'ζ' ] = ( 5, [ zt ] )

	# η (w=5): like п with right descender
	et = _start( 0.5, 0.5 )
	_line( et, 0.5, 6.5 )
	_line( et, 3.0, 6.5 )
	_arc( et, 3.0, 5.0, r, r, 90.0, 0.0 )
	_line( et, 4.5, -2.5 )
	g[ 'η' ] = ( 5, [ et ] )

	# θ (w=5): tall 10d oval with crossbar
	g[ 'θ' ] = ( 5, [ _roundedRect( 0.5, 0.5, 4.5, 9.5, r ), _poly( ( 0.5, 5.0 ), ( 4.5, 5.0 ) ) ] )

	# ι (w=3)
	io = _start( 0.5, 6.5 )
	_line( io, 0.5, 2.0 )
	_arc( io, 2.0, 2.0, r, r, 180.0, 270.0 )
	_line( io, 2.5, 0.5 )
	g[ 'ι' ] = ( 3, [ io ] )

	# κ (w=5)
	g[ 'κ' ] = cyr_low[ 'к' ]

	# λ (w=5)
	g[ 'λ' ] = ( 5, [
		_poly( ( 0.5, 9.5 ), ( 1.5, 9.5 ), ( 4.5, 0.5 ) ),
		_poly( ( 2.8, 5.6 ), ( 0.5, 0.5 ) ),
	] )

	# μ (w=5) and µ (U+00B5)
	mu_l = _start( 0.5, 6.5 )
	_line( mu_l, 0.5, 2.0 )
	_arc( mu_l, 2.0, 2.0, r, r, 180.0, 270.0 )
	_line( mu_l, 4.5, 0.5 )
	g[ 'μ' ] = ( 5, [ _poly( ( 0.5, -2.5 ), ( 0.5, 6.5 ) ), mu_l, _poly( ( 4.5, 6.5 ), ( 4.5, 0.5 ) ) ] )
	g[ '\u00B5' ] = g[ 'μ' ]

	# ν (w=5)
	g[ 'ν' ] = ( 5, [ _poly( ( 0.5, 6.5 ), ( 2.0, 0.5 ), ( 4.5, 6.5 ) ) ] )

	# ξ (w=5)
	xi = _start( 1.0, 9.5 )
	_line( xi, 4.5, 9.5 )
	xi_m = _leftBowl( 0.5, 4.0, 4.0, 7.0, 1.25 )
	xi_b = _start( 3.5, 4.0 )
	_line( xi_b, 2.0, 4.0 )
	_arc( xi_b, 2.0, 2.5, r, r, 90.0, 180.0 )
	_line( xi_b, 0.5, 2.0 )
	_arc( xi_b, 2.0, 2.0, r, r, 180.0, 270.0 )
	_line( xi_b, 3.25, 0.5 )
	_arc( xi_b, 3.25, -0.75, 1.25, 1.25, 90.0, -90.0 )
	_line( xi_b, 2.0, -2.0 )
	g[ 'ξ' ] = ( 5, [ xi, xi_m, xi_b ] )

	# ο (w=5)
	g[ 'ο' ] = cyr_low[ 'о' ]

	# π (w=6)
	g[ 'π' ] = ( 6, [
		_poly( ( 0.5, 6.5 ), ( 5.5, 6.5 ) ),
		_poly( ( 1.5, 6.5 ), ( 1.5, 0.5 ) ),
		_poly( ( 4.5, 6.5 ), ( 4.5, 0.5 ) ),
	] )

	# ρ (w=5)
	g[ 'ρ' ] = cyr_low[ 'р' ]

	# σ (w=5)
	g[ 'σ' ] = ( 5, [ _roundedRect( 0.5, 0.5, 4.5, 6.5, r ), _poly( ( 2.5, 6.5 ), ( 5.0, 6.5 ) ) ] )

	# ς (w=5): final sigma
	sf = _start( 4.5, 6.5 )
	_line( sf, 2.0, 6.5 )
	_arc( sf, 2.0, 5.0, r, r, 90.0, 180.0 )
	_line( sf, 0.5, 2.0 )
	_arc( sf, 2.0, 2.0, r, r, 180.0, 270.0 )
	_line( sf, 3.25, 0.5 )
	_arc( sf, 3.25, -0.75, 1.25, 1.25, 90.0, -90.0 )
	_line( sf, 2.0, -2.0 )
	g[ 'ς' ] = ( 5, [ sf ] )

	# τ (w=5)
	g[ 'τ' ] = ( 5, [ _poly( ( 0.5, 6.5 ), ( 4.5, 6.5 ) ), _poly( ( 2.5, 6.5 ), ( 2.5, 0.5 ) ) ] )

	# υ (w=5)
	up = _start( 0.5, 6.5 )
	_line( up, 0.5, 2.0 )
	_arc( up, 2.0, 2.0, r, r, 180.0, 270.0 )
	_line( up, 3.0, 0.5 )
	_arc( up, 3.0, 2.0, r, r, -90.0, 0.0 )
	_line( up, 4.5, 6.5 )
	g[ 'υ' ] = ( 5, [ up ] )

	# φ (w=7)
	g[ 'φ' ] = cyr_low[ 'ф' ]

	# χ (w=5): descends to -2.5 per Черт. 16
	g[ 'χ' ] = ( 5, [ _poly( ( 0.5, 6.5 ), ( 4.5, -2.5 ) ), _poly( ( 4.5, 6.5 ), ( 0.5, -2.5 ) ) ] )

	# ψ (w=7)
	ps_c = _start( 0.5, 6.5 )
	_line( ps_c, 0.5, 2.0 )
	_arc( ps_c, 2.0, 2.0, r, r, 180.0, 270.0 )
	_line( ps_c, 5.0, 0.5 )
	_arc( ps_c, 5.0, 2.0, r, r, -90.0, 0.0 )
	_line( ps_c, 6.5, 6.5 )
	g[ 'ψ' ] = ( 7, [ _poly( ( 3.5, -2.5 ), ( 3.5, 6.5 ) ), ps_c ] )

	# ω (w=7)
	w_l = _start( 0.5, 6.5 )
	_line( w_l, 0.5, 2.0 )
	_arc( w_l, 2.0, 2.0, r, r, 180.0, 360.0 )
	_line( w_l, 3.5, 4.5 )
	w_r = _start( 3.5, 2.0 )
	_arc( w_r, 5.0, 2.0, r, r, 180.0, 360.0 )
	_line( w_r, 6.5, 6.5 )
	g[ 'ω' ] = ( 7, [ w_l, w_r ] )

	return g


# --------------------------------------------------------------------------
# Engineering & GD&T Symbols (GOST 2.304-81 Черт. 21-22 & ГОСТ 2.308-2011)

def symbolGlyphs ( lat_up ) :
	g = {}

	# Diameter: ⌀ (U+2300, Черт. 22 #36) — true circle Ø7d centered at y=5d + 60-deg slash
	# Centreline radius = 3.0d (outer diameter = 7.0d, y=1.5..8.5)
	g[ '\u2300' ] = ( 7, [
		_circle( 3.5, 5.0, 3.0 ),
		_poly( ( 1.25, 0.5 ), ( 5.75, 9.5 ) ),
	] )
	# Empty set ∅ (U+2205) — same crisp geometry
	g[ '\u2205' ] = g[ '\u2300' ]
	# Latin Ø (U+00D8) — Type B O (6d) + diagonal slash (engineers often type Ø for diameter)
	g[ '\u00D8' ] = ( 6, lat_up[ 'O' ][ 1 ] + [ _poly( ( 0.5, 0.5 ), ( 5.5, 9.5 ) ) ] )

	# Degree ° (U+00B0, Черт. 22 #26) — true circle outer Ø3.5d (r=1.25d) at top
	g[ '\u00B0' ] = ( 3.5, [ _circle( 1.75, 8.25, 1.25 ) ] )
	# Minute ′ (U+2032, #27) and Second ″ (U+2033, #28)
	g[ '\u2032' ] = ( 1.5, [ _poly( ( 0.75, 9.5 ), ( 0.5, 6.5 ) ) ] )
	g[ '\u2033' ] = ( 3.5, [
		_poly( ( 0.75, 9.5 ), ( 0.5, 6.5 ) ),
		_poly( ( 2.75, 9.5 ), ( 2.5, 6.5 ) ),
	] )

	# Arithmetic & tolerances: + - − ± ∓ × ÷ = ≠ ≡ ≈ ∼ ≐ ≞
	g[ '+' ] = ( 5, [ _poly( ( 0.5, 5.0 ), ( 4.5, 5.0 ) ), _poly( ( 2.5, 3.0 ), ( 2.5, 7.0 ) ) ] )
	g[ '\u2212' ] = ( 5, [ _poly( ( 0.5, 5.0 ), ( 4.5, 5.0 ) ) ] )
	g[ '-' ] = ( 4, [ _poly( ( 0.5, 5.0 ), ( 3.5, 5.0 ) ) ] )
	g[ '\u00B1' ] = ( 5, [
		_poly( ( 0.5, 5.5 ), ( 4.5, 5.5 ) ),
		_poly( ( 2.5, 3.5 ), ( 2.5, 7.5 ) ),
		_poly( ( 0.5, 1.5 ), ( 4.5, 1.5 ) ),
	] )
	g[ '\u2213' ] = ( 5, [
		_poly( ( 0.5, 7.5 ), ( 4.5, 7.5 ) ),
		_poly( ( 0.5, 3.5 ), ( 4.5, 3.5 ) ),
		_poly( ( 2.5, 1.5 ), ( 2.5, 5.5 ) ),
	] )
	g[ '\u00D7' ] = ( 5, [
		_poly( ( 0.75, 3.25 ), ( 4.25, 6.75 ) ),
		_poly( ( 4.25, 3.25 ), ( 0.75, 6.75 ) ),
	] )
	g[ '\u00F7' ] = ( 5, [
		_poly( ( 0.5, 5.0 ), ( 4.5, 5.0 ) ),
		_dot( 2.5, 7.25 ),
		_dot( 2.5, 2.75 ),
	] )
	g[ '=' ] = ( 5, [ _poly( ( 0.5, 3.5 ), ( 4.5, 3.5 ) ), _poly( ( 0.5, 6.5 ), ( 4.5, 6.5 ) ) ] )
	g[ '\u2260' ] = ( 5, [
		_poly( ( 0.5, 3.5 ), ( 4.5, 3.5 ) ),
		_poly( ( 0.5, 6.5 ), ( 4.5, 6.5 ) ),
		_poly( ( 1.0, 1.5 ), ( 4.0, 8.5 ) ),
	] )
	g[ '\u2261' ] = ( 5, [
		_poly( ( 0.5, 2.5 ), ( 4.5, 2.5 ) ),
		_poly( ( 0.5, 5.0 ), ( 4.5, 5.0 ) ),
		_poly( ( 0.5, 7.5 ), ( 4.5, 7.5 ) ),
	] )
	g[ '\u2250' ] = ( 5, [
		_poly( ( 0.5, 3.5 ), ( 4.5, 3.5 ) ),
		_poly( ( 0.5, 6.0 ), ( 4.5, 6.0 ) ),
		_dot( 2.5, 8.25 ),
	] )
	g[ '\u225E' ] = ( 5, [
		_poly( ( 0.5, 2.5 ), ( 4.5, 2.5 ) ),
		_poly( ( 0.5, 5.0 ), ( 4.5, 5.0 ) ),
		_poly( ( 1.0, 7.0 ), ( 2.5, 9.0 ), ( 4.0, 7.0 ) ),
	] )

	# Comparison: < > ≤ ≥ ⩽ ⩾
	g[ '<' ] = ( 5, [ _poly( ( 4.5, 7.5 ), ( 0.5, 5.0 ), ( 4.5, 2.5 ) ) ] )
	g[ '>' ] = ( 5, [ _poly( ( 0.5, 7.5 ), ( 4.5, 5.0 ), ( 0.5, 2.5 ) ) ] )
	g[ '\u2264' ] = ( 5, [
		_poly( ( 4.5, 8.5 ), ( 0.5, 6.25 ), ( 4.5, 4.0 ) ),
		_poly( ( 0.5, 2.0 ), ( 4.5, 2.0 ) ),
	] )
	g[ '\u2265' ] = ( 5, [
		_poly( ( 0.5, 8.5 ), ( 4.5, 6.25 ), ( 0.5, 4.0 ) ),
		_poly( ( 0.5, 2.0 ), ( 4.5, 2.0 ) ),
	] )
	g[ '\u2A7D' ] = ( 5, [
		_poly( ( 4.5, 8.5 ), ( 0.5, 6.25 ), ( 4.5, 4.0 ) ),
		_poly( ( 0.5, 3.75 ), ( 4.5, 1.5 ) ),
	] )
	g[ '\u2A7E' ] = ( 5, [
		_poly( ( 0.5, 8.5 ), ( 4.5, 6.25 ), ( 0.5, 4.0 ) ),
		_poly( ( 4.5, 3.75 ), ( 0.5, 1.5 ) ),
	] )

	# Percent % (Черт. 22 #25) and Permille ‰ — true circles!
	g[ '%' ] = ( 8, [
		_circle( 1.75, 8.0, 1.25 ),
		_poly( ( 1.5, 0.5 ), ( 6.5, 9.5 ) ),
		_circle( 6.25, 2.0, 1.25 ),
	] )
	g[ '\u2030' ] = ( 11, [
		_circle( 1.75, 8.0, 1.25 ),
		_poly( ( 1.5, 0.5 ), ( 6.5, 9.5 ) ),
		_circle( 5.75, 2.0, 1.25 ),
		_circle( 9.5, 2.0, 1.25 ),
	] )

	# Numero № (U+2116, Черт. 22 #43) — Type B N (6d) + crisp circle o + underline
	g[ '\u2116' ] = ( 10, lat_up[ 'N' ][ 1 ] + [
		_circle( 8.25, 7.5, 1.25 ),
		_poly( ( 7.0, 4.5 ), ( 9.5, 4.5 ) ),
	] )

	# Geometry / ESKD: ∥ ⊥ ⟂ ∠ ∡ ⌲ □ (Черт. 22 #29-34)
	g[ '\u2225' ] = ( 3, [ _poly( ( 0.5, 0.5 ), ( 0.5, 9.5 ) ), _poly( ( 2.5, 0.5 ), ( 2.5, 9.5 ) ) ] )
	perp = ( 6, [ _poly( ( 0.5, 0.5 ), ( 5.5, 0.5 ) ), _poly( ( 3.0, 0.5 ), ( 3.0, 7.5 ) ) ] )
	g[ '\u22A5' ] = perp
	g[ '\u27C2' ] = perp
	# Angle ∠ (U+2220)
	g[ '\u2220' ] = ( 6, [ _poly( ( 5.5, 6.5 ), ( 0.5, 2.5 ), ( 5.5, 2.5 ) ) ] )
	# Measured angle ∡ (U+2221, Черт. 22 #31)
	ang_arc = _start( 3.5, 2.5 )
	_arc( ang_arc, 0.5, 2.5, 3.0, 3.0, 0.0, 39.0 )
	g[ '\u2221' ] = ( 6, [ _poly( ( 5.5, 6.5 ), ( 0.5, 2.5 ), ( 5.5, 2.5 ) ), ang_arc ] )
	# ГОСТ 2.307-2011, figs. 53–54: digit height (10d), width 1.6 times the height.
	# Taper is centred vertically and has a vertical base.
	g[ '\u2332' ] = ( 16, [ _poly( ( 0.5, 9.5 ), ( 15.5, 5.0 ), ( 0.5, 0.5 ), ( 0.5, 9.5 ) ) ] )
	g[ '\uE031' ] = ( 16, [ _poly( ( 15.5, 9.5 ), ( 0.5, 5.0 ), ( 15.5, 0.5 ), ( 15.5, 9.5 ) ) ] )
	# The slope's horizontal stroke sits on the digit baseline.
	g[ '\u2333' ] = ( 16, [ _poly( ( 0.5, 9.5 ), ( 15.5, 0.5 ), ( 0.5, 0.5 ) ) ] )
	g[ '\uE030' ] = ( 16, [ _poly( ( 15.5, 9.5 ), ( 0.5, 0.5 ), ( 15.5, 0.5 ) ) ] )
	# Square □ (U+25A1, Черт. 22 #34) — exact 5d x 5d square (4d x 4d centreline)
	g[ '\u25A1' ] = ( 5, [ _poly( ( 0.5, 2.5 ), ( 4.5, 2.5 ), ( 4.5, 6.5 ), ( 0.5, 6.5 ), ( 0.5, 2.5 ) ) ] )

	# GD&T Form & Position Tolerances — true circles & clean geometry!
	# Straightness ⏤ (U+23E4)
	g[ '\u23E4' ] = ( 7, [ _poly( ( 0.5, 5.0 ), ( 6.5, 5.0 ) ) ] )
	# Flatness ⏥ (U+23E5)
	g[ '\u23E5' ] = ( 9, [ _poly( ( 0.5, 2.0 ), ( 6.5, 2.0 ), ( 8.5, 8.0 ), ( 2.5, 8.0 ), ( 0.5, 2.0 ) ) ] )
	# Circularity ○ (U+25CB) — true circle Ø7d
	g[ '\u25CB' ] = ( 7, [ _circle( 3.5, 5.0, 3.0 ) ] )
	# Cylindricity ⌭ (U+232D) — true circle Ø6d + two exact 60-deg tangent lines
	g[ '\u232D' ] = ( 10, [
		_circle( 5.0, 5.0, 2.5 ),
		_poly( ( 0.6, 0.5 ), ( 3.7, 9.5 ) ),
		_poly( ( 6.3, 0.5 ), ( 9.4, 9.5 ) ),
	] )
	# Position ⌖ (U+2316) — true circle Ø6d + full crosshair
	g[ '\u2316' ] = ( 9, [
		_circle( 4.5, 5.0, 2.5 ),
		_poly( ( 0.5, 5.0 ), ( 8.5, 5.0 ) ),
		_poly( ( 4.5, 1.0 ), ( 4.5, 9.0 ) ),
	] )
	# Concentricity ◎ (U+25CE) — two true concentric circles Ø8d and Ø4.5d
	g[ '\u25CE' ] = ( 8, [
		_circle( 4.0, 5.0, 3.5 ),
		_circle( 4.0, 5.0, 1.75 ),
	] )
	# Symmetry ⌯ (U+232F)
	g[ '\u232F' ] = ( 7, [
		_poly( ( 0.5, 5.0 ), ( 6.5, 5.0 ) ),
		_poly( ( 1.75, 7.25 ), ( 5.25, 7.25 ) ),
		_poly( ( 1.75, 2.75 ), ( 5.25, 2.75 ) ),
	] )
	# Profile of a line ⌒ (U+2312, ГОСТ 2.308-2011) — semicircle R=3.5d
	arc_line = _start( 0.5, 3.0 )
	_arc( arc_line, 4.0, 3.0, 3.5, 3.5, 180.0, 0.0 )
	g[ '\u2312' ] = ( 8, [ arc_line ] )
	# Profile of a surface ⌓ (U+2313, ГОСТ 2.308-2011) — closed D-semicircle R=3.5d
	arc_surf = _start( 0.5, 3.0 )
	_arc( arc_surf, 4.0, 3.0, 3.5, 3.5, 180.0, 0.0 )
	_line( arc_surf, 0.5, 3.0 )
	g[ '\u2313' ] = ( 8, [ arc_surf ] )
	# Parallelism (60-deg slanted) ⫽ (U+2AFD, ГОСТ 2.308-2011)
	g[ '\u2AFD' ] = ( 7, [
		_poly( ( 0.5, 1.0 ), ( 4.0, 9.0 ) ),
		_poly( ( 3.0, 1.0 ), ( 6.5, 9.0 ) ),
	] )
	# Cardinal drafting arrows ← ↑ → ↓ (U+2190..U+2193, ГОСТ 2.307-2011)
	# Expressive filled triangular arrowhead (~25 deg, L/W ~ 2.25) + 0.85d shaft:
	# - Horizontal ←/→: full length 15d (2100 = 1.5h), head L=7.0d (980), W=3.1d (434), shaft visible 8.0d (1120)
	# - Vertical ↑/↓: full height 1500 (y=-50..1450), head L=800 (5.714d), W=364 (2.6d), shaft visible 700 (5.0d)
	# Closed triangle contour is kept filled & sharp by expand-stroke-sfd.py.
	def _gostArrowHead ( tip_x, tip_y, dx, dy, length, half_w ) :
		norm = math.hypot( dx, dy )
		ux, uy = dx / norm, dy / norm
		px, py = -uy, ux
		bx, by = tip_x - ux * length, tip_y - uy * length
		cmds = _start( tip_x, tip_y )
		_line( cmds, bx + px * half_w, by + py * half_w )
		_line( cmds, bx - px * half_w, by - py * half_w )
		cmds.append( ( 'close', None ) )
		return cmds

	y_bot = -50.0 / D
	y_top = 1450.0 / D
	v_head_len = 800.0 / D
	v_head_hw = 182.0 / D
	shaft_r = 0.425  # half of 0.85d shaft

	g[ '\u2190' ] = ( 15, [
		_poly( ( 15.0 - shaft_r, 5.0 ), ( 5.5, 5.0 ) ),
		_gostArrowHead( 0.0, 5.0, -1.0, 0.0, 7.0, 1.55 ),
	] )
	g[ '\u2191' ] = ( 4.5, [
		_poly( ( 2.25, y_bot + shaft_r ), ( 2.25, y_top - v_head_len + 1.2 ) ),
		_gostArrowHead( 2.25, y_top, 0.0, 1.0, v_head_len, v_head_hw ),
	] )
	g[ '\u2192' ] = ( 15, [
		_poly( ( shaft_r, 5.0 ), ( 9.5, 5.0 ) ),
		_gostArrowHead( 15.0, 5.0, 1.0, 0.0, 7.0, 1.55 ),
	] )
	g[ '\u2193' ] = ( 4.5, [
		_poly( ( 2.25, y_top - shaft_r ), ( 2.25, y_bot + v_head_len - 1.2 ) ),
		_gostArrowHead( 2.25, y_bot, 0.0, -1.0, v_head_len, v_head_hw ),
	] )
	# Circular runout ↗ (U+2197, ГОСТ 2.308-2011 — биение)
	g[ '\u2197' ] = ( 6, [
		_poly( ( 0.5, 1.0 ), ( 5.0, 9.0 ) ),
		_arrowHead( 5.0, 9.0, 4.5, 8.0, 2.2, 0.85 ),
	] )
	# Total runout ⌰ (U+2330, ГОСТ 2.308-2011 — полное биение)
	g[ '\u2330' ] = ( 9, [
		_poly( ( 0.5, 1.0 ), ( 4.5, 9.0 ) ),
		_arrowHead( 4.5, 9.0, 4.0, 8.0, 2.2, 0.85 ),
		_poly( ( 4.0, 1.0 ), ( 8.0, 9.0 ) ),
		_arrowHead( 8.0, 9.0, 4.0, 8.0, 2.2, 0.85 ),
		_poly( ( 0.5, 1.0 ), ( 4.0, 1.0 ) ),
	] )
	# ГОСТ 2.308-2011 Material condition & zone modifiers: Ⓜ Ⓛ Ⓟ Ⓕ Ⓔ
	g[ '\u24C2' ] = ( 9, _circledLetter( lat_up[ 'M' ][ 1 ], lw = 7.0, scale = 0.48 ) )
	g[ '\u24C1' ] = ( 9, _circledLetter( lat_up[ 'L' ][ 1 ], lw = 5.0, scale = 0.52 ) )
	g[ '\u24C5' ] = ( 9, _circledLetter( lat_up[ 'P' ][ 1 ], lw = 6.0, scale = 0.50 ) )
	g[ '\u24BB' ] = ( 9, _circledLetter( lat_up[ 'F' ][ 1 ], lw = 5.0, scale = 0.52 ) )
	g[ '\u24BA' ] = ( 9, _circledLetter( lat_up[ 'E' ][ 1 ], lw = 5.0, scale = 0.52 ) )
	# CAD hole symbols: Counterbore ⌴ (U+2334), Countersink ⌵ (U+2335), Depth ↧ (U+21A7)
	g[ '\u2334' ] = ( 7, [ _poly( ( 0.5, 8.0 ), ( 0.5, 2.0 ), ( 6.5, 2.0 ), ( 6.5, 8.0 ) ) ] )
	g[ '\u2335' ] = ( 7, [ _poly( ( 0.5, 8.0 ), ( 3.5, 2.0 ), ( 6.5, 8.0 ) ) ] )
	g[ '\u21A7' ] = ( 6, [
		_poly( ( 0.5, 9.0 ), ( 5.5, 9.0 ) ),
		_poly( ( 3.0, 9.0 ), ( 3.0, 1.0 ) ),
		_arrowHead( 3.0, 1.0, 0.0, -1.0, 2.2, 0.9 ),
	] )

	# ГОСТ 2.305-2008 / 2.316-2008: Развёрнуто (Unfolded) and Повёрнуто (Rotated)
	# Развёрнуто (U+E001): circle + bottom horizontal tangent arrow pointing right
	unfolded = ( 10, [
		_circle( 3.75, 5.25, 3.25 ),
		_poly( ( 3.75, 2.0 ), ( 9.5, 2.0 ) ),
		_arrowHead( 9.5, 2.0, 1.0, 0.0, 1.8, 1.5 ),
	] )
	g[ '\uE001' ] = unfolded

	# Повёрнуто (↺ U+21BA, ⟲ U+27F2, U+E002): circle + downward CCW arrow on the left
	rotated_ccw = ( 10.75, [
		_circle( 6.25, 5.0, 4.0 ),
		_poly( ( 0.5, 6.6 ), ( 2.25, 5.0 ), ( 4.0, 6.6 ) ),
	] )
	g[ '\u21BA' ] = rotated_ccw
	g[ '\u27F2' ] = rotated_ccw
	g[ '\uE002' ] = rotated_ccw

	# Повёрнуто по часовой (↻ U+21BB, ⟳ U+27F3): circle + downward CW arrow on the right
	rotated_cw = ( 10.75, [
		_circle( 4.5, 5.0, 4.0 ),
		_poly( ( 6.75, 6.6 ), ( 8.5, 5.0 ), ( 10.25, 6.6 ) ),
	] )
	g[ '\u21BB' ] = rotated_cw
	g[ '\u27F3' ] = rotated_cw

	# ГОСТ 2.312-72 / ISO 2553: Welding fillet leg symbols (все виды катетов сварки)
	# Primary GOST 2.312-72 fillet leg (right angle bottom-left): ◺ (U+25FA)
	weld_bl = _poly( ( 0.5, 7.0 ), ( 0.5, 1.0 ), ( 6.5, 1.0 ), ( 0.5, 7.0 ) )
	g[ '\u25FA' ] = ( 7, [ weld_bl ] )

	# Mirrored fillet leg (right angle bottom-right): ◿ (U+25FF) and ⊿ (U+22BF)
	weld_br = _poly( ( 6.5, 7.0 ), ( 6.5, 1.0 ), ( 0.5, 1.0 ), ( 6.5, 7.0 ) )
	g[ '\u25FF' ] = ( 7, [ weld_br ] )
	g[ '\u22BF' ] = ( 7, [ weld_br ] )

	# Under-reference-line fillet legs (right angle top-left ◸ U+25F8, top-right ◹ U+25F9)
	weld_tl = _poly( ( 0.5, 1.0 ), ( 0.5, 7.0 ), ( 6.5, 7.0 ), ( 0.5, 1.0 ) )
	g[ '\u25F8' ] = ( 7, [ weld_tl ] )

	weld_tr = _poly( ( 6.5, 1.0 ), ( 6.5, 7.0 ), ( 0.5, 7.0 ), ( 6.5, 1.0 ) )
	g[ '\u25F9' ] = ( 7, [ weld_tr ] )

	# Flat / flush fillet weld (U+E010): ◺ + parallel flat-finish bar along hypotenuse
	g[ '\uE010' ] = ( 8.5, [
		weld_bl,
		_poly( ( 1.8, 8.3 ), ( 7.8, 2.3 ) ),
	] )

	# Convex fillet weld (U+E011): ◺ + convex arc over hypotenuse
	w_conv = _start( 1.4, 7.9 )
	_cubic( w_conv, 3.8, 7.3, 6.8, 4.3, 7.4, 1.9 )
	g[ '\uE011' ] = ( 8.5, [ weld_bl, w_conv ] )

	# Concave fillet weld (U+E012): ◺ + concave arc over hypotenuse
	w_conc = _start( 2.2, 8.7 )
	_cubic( w_conc, 3.4, 5.7, 5.2, 3.9, 8.2, 2.7 )
	g[ '\uE012' ] = ( 9, [ weld_bl, w_conc ] )

	# Double-sided symmetric fillet weld (U+E013): upper + lower leg on shared baseline
	weld_dbl_up = _poly( ( 0.5, 9.0 ), ( 0.5, 5.0 ), ( 4.5, 5.0 ), ( 0.5, 9.0 ) )
	weld_dbl_dn = _poly( ( 0.5, 1.0 ), ( 0.5, 5.0 ), ( 4.5, 5.0 ), ( 0.5, 1.0 ) )
	g[ '\uE013' ] = ( 5.5, [ weld_dbl_up, weld_dbl_dn ] )

	# Field / site weld flag (U+E014, ГОСТ 2.312-72 — монтажный шов)
	g[ '\uE014' ] = ( 6, [
		_poly( ( 0.5, 0.5 ), ( 0.5, 9.5 ) ),
		_poly( ( 0.5, 9.5 ), ( 5.5, 7.5 ), ( 0.5, 5.5 ) ),
	] )

	# Open-contour weld (U+E015, ГОСТ 2.312-72 — шов по незамкнутой линии)
	w_open = _start( 5.0, 7.6 )
	_arc( w_open, 3.5, 5.0, 3.0, 3.0, 60.0, 300.0 )
	g[ '\uE015' ] = ( 6.5, [ w_open ] )

	# Unequal-leg fillet welds (неравнокатетные швы): tall (U+E016) and wide (U+E017)
	weld_tall = _poly( ( 0.5, 8.5 ), ( 0.5, 1.0 ), ( 5.0, 1.0 ), ( 0.5, 8.5 ) )
	g[ '\uE016' ] = ( 5.5, [ weld_tall ] )

	weld_wide = _poly( ( 0.5, 5.5 ), ( 0.5, 1.0 ), ( 8.0, 1.0 ), ( 0.5, 5.5 ) )
	g[ '\uE017' ] = ( 8.5, [ weld_wide ] )

	# ГОСТ 2.309-73: Surface roughness symbols (шероховатость поверхности)
	# Exact 60-deg angle between legs (60 deg from horizontal); h = 5d, H = 9d (H/h = 1.8)
	r_h = 5.0
	r_H = 9.0
	r_dx_l = r_h / math.sqrt( 3.0 )
	r_dx_r = r_H / math.sqrt( 3.0 )
	r_xv = 0.5 + r_dx_l
	r_xr = r_xv + r_dx_r
	r_v = _poly( ( 0.5, 0.5 + r_h ), ( r_xv, 0.5 ), ( r_xr, 0.5 + r_H ) )
	r_bar = _poly( ( 0.5, 0.5 + r_h ), ( r_xv + r_dx_l, 0.5 + r_h ) )
	r_circ = _circle( r_xv, 0.5 + 2.0 * r_h / 3.0, r_h / 3.0 )
	r_shelf = _poly( ( r_xr, 0.5 + r_H ), ( r_xr + 4.5, 0.5 + r_H ) )

	# а) базовый знак (вид обработки не установлен): U+E020
	g[ '\uE020' ] = ( 9.0, [ r_v ] )
	# б) с удалением слоя материала: U+E021
	g[ '\uE021' ] = ( 9.0, [ r_v, r_bar ] )
	# в) без удаления слоя материала: U+E022
	g[ '\uE022' ] = ( 9.0, [ r_v, r_circ ] )
	# Варианты с полкой: U+E023..U+E025
	g[ '\uE023' ] = ( 13.5, [ r_v, r_shelf ] )
	g[ '\uE024' ] = ( 13.5, [ r_v, r_bar, r_shelf ] )
	g[ '\uE025' ] = ( 13.5, [ r_v, r_circ, r_shelf ] )

	# Slash / (Черт. 22 #42), Brackets [ ] (#40), Parens ( ) (#41), Radical √ (#37)
	g[ '/' ] = ( 5, [ _poly( ( 0.5, 0.5 ), ( 4.5, 9.5 ) ) ] )
	g[ '[' ] = ( 3, [ _poly( ( 2.5, 9.5 ), ( 0.5, 9.5 ), ( 0.5, 0.5 ), ( 2.5, 0.5 ) ) ] )
	g[ ']' ] = ( 3, [ _poly( ( 0.5, 9.5 ), ( 2.5, 9.5 ), ( 2.5, 0.5 ), ( 0.5, 0.5 ) ) ] )

	pl = _start( 2.5, 9.5 )
	_cubic( pl, 0.5, 7.0, 0.5, 3.0, 2.5, 0.5 )
	g[ '(' ] = ( 3, [ pl ] )
	pr = _start( 0.5, 9.5 )
	_cubic( pr, 2.5, 7.0, 2.5, 3.0, 0.5, 0.5 )
	g[ ')' ] = ( 3, [ pr ] )

	g[ '\u221A' ] = ( 8, [ _poly( ( 0.5, 5.0 ), ( 1.5, 5.0 ), ( 2.5, 0.5 ), ( 5.0, 9.5 ), ( 7.5, 9.5 ) ) ] )

	# Punctuation: . : , ; ! ?
	g[ '.' ] = ( 1, [ _dot( 0.5, 0.5 ) ] )
	g[ ':' ] = ( 1, [ _dot( 0.5, 0.5 ), _dot( 0.5, 5.5 ) ] )
	g[ ',' ] = ( 1.5, [ _poly( ( 1.0, 0.5 ), ( 0.5, -1.5 ) ) ] )
	g[ ';' ] = ( 1.5, [ _dot( 1.0, 5.5 ), _poly( ( 1.0, 0.5 ), ( 0.5, -1.5 ) ) ] )
	g[ '!' ] = ( 1, [ _poly( ( 0.5, 9.5 ), ( 0.5, 3.0 ) ), _dot( 0.5, 0.5 ) ] )

	q_c = _start( 0.5, 7.75 )
	_arc( q_c, 2.25, 7.75, 1.75, 1.75, 180.0, 90.0 )
	_line( q_c, 2.75, 9.5 )
	_arc( q_c, 2.75, 7.75, 1.75, 1.75, 90.0, 0.0 )
	_line( q_c, 4.5, 7.25 )
	_arc( q_c, 2.75, 7.25, 1.75, 1.75, 0.0, -90.0 )
	_line( q_c, 2.5, 5.5 )
	_line( q_c, 2.5, 3.0 )
	g[ '?' ] = ( 5, [ q_c, _dot( 2.5, 0.5 ) ] )

	return g


def _applyContours ( glyph, width_d, contours ) :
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
	glyph.width = int( round( ( width_d + 2 ) * D ) )


def buildTypeBGlyphs ( font ) :
	# 1. Digits (by glyph name)
	for name, ( width_d, contours ) in digitGlyphs().items() :
		if name in font :
			_applyContours( font[ name ], width_d, contours )

	# 2. Cyrillic + Latin + Engineering Symbols (mapped by glyph.unicode)
	by_unicode = {}
	for glyph in font.glyphs() :
		if glyph.unicode >= 0 :
			by_unicode[ glyph.unicode ] = glyph

	cyr_up = cyrillicUpperGlyphs()
	cyr_low = cyrillicLowerGlyphs()
	lat_up = latinUpperGlyphs( cyr_up )
	lat_low = latinLowerGlyphs( cyr_low )
	grk_up = greekUpperGlyphs( cyr_up, lat_up )
	grk_low = greekLowerGlyphs( cyr_low )
	syms = symbolGlyphs( lat_up )

	# Ensure the engineering symbol codepoints exist in the font
	ensure_cps = (
		0x25A1,  # □ square
		0x2312,  # ⌒ profile of a line
		0x2313,  # ⌓ profile of a surface
		0x2AFD,  # ⫽ parallelism (60-deg)
		0x2190,  # ← left arrow
		0x2191,  # ↑ up arrow
		0x2192,  # → right arrow
		0x2193,  # ↓ down arrow
		0x2197,  # ↗ circular runout
		0x2330,  # ⌰ total runout
		0x24C2,  # Ⓜ MMC
		0x24C1,  # Ⓛ LMC
		0x24C5,  # Ⓟ projected tolerance zone
		0x24BB,  # Ⓕ free state
		0x24BA,  # Ⓔ envelope requirement
		0x2333,  # ⌳ slope
		0x2334,  # ⌴ counterbore
		0x2335,  # ⌵ countersink
		0x21A7,  # ↧ depth
		0x21BA,  # ↺ rotated CCW (Повёрнуто, ГОСТ 2.305)
		0x21BB,  # ↻ rotated CW (Повёрнуто по часовой)
		0x27F2,  # ⟲ rotated CCW alias
		0x27F3,  # ⟳ rotated CW alias
		0x22BF,  # ⊿ right triangle (катет сварки, зеркальный)
		0x25F8,  # ◸ upper-left right triangle (катет под полкой)
		0x25F9,  # ◹ upper-right right triangle (катет под полкой)
		0x25FA,  # ◺ lower-left right triangle (основной катет, ГОСТ 2.312-72)
		0x25FF,  # ◿ lower-right right triangle (катет)
		0xE001,  # Развёрнуто (ГОСТ 2.305 / 2.316)
		0xE002,  # Повёрнуто (PUA alias next to U+E001)
		0xE010,  # Катет плоский / усиление снять (ГОСТ 2.312-72)
		0xE011,  # Катет выпуклый
		0xE012,  # Катет вогнутый
		0xE013,  # Двухсторонний симметричный катет
		0xE014,  # Монтажный шов (флажок, ГОСТ 2.312-72)
		0xE015,  # Шов по незамкнутой линии (ГОСТ 2.312-72)
		0xE016,  # Неравнокатетный шов (высокий)
		0xE017,  # Неравнокатетный шов (широкий)
		0xE020,  # Шероховатость: базовый знак (ГОСТ 2.309-73, а)
		0xE021,  # Шероховатость: с удалением слоя материала (б)
		0xE022,  # Шероховатость: без удаления слоя материала (в)
		0xE023,  # Шероховатость: базовый с полкой
		0xE024,  # Шероховатость: с удалением слоя и полкой
		0xE025,  # Шероховатость: без удаления слоя и полкой
		0xE030,  # Уклон остриём влево
		0xE031,  # Конусность остриём влево
	)
	for cp in ensure_cps :
		if cp not in by_unicode :
			by_unicode[ cp ] = font.createChar( cp, f'uni{cp:04X}' )

	for table in ( cyr_up, cyr_low, lat_up, lat_low, grk_up, grk_low, syms ) :
		for ch, ( width_d, contours ) in table.items() :
			glyph = by_unicode.get( ord( ch ) )
			if glyph is not None :
				_applyContours( glyph, width_d, contours )
