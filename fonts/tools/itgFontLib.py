#!/usr/bin/python
# -*- coding: utf-8 -*-

import fontforge

def fontPreProcessing ( font ) :
	if fontforge.version() < '20150827' :
		raise RuntimeError( 'Unsupported fontforge version. Must be 20150827 or later.' )

def isFlippedRef ( ref ) :
	return ( ( ref[1][0] != ref[1][3] ) or ( ref[1][1] != 0 ) or ( ref[1][2] != 0 ) )

def isFlippedOrRotatedRef ( ref ) :
	return ( ( ref[1][0] != ref[1][3] ) or ( ref[1][0] < 0 ) or ( ref[1][1] != 0 ) or ( ref[1][2] != 0 ) )

def removeRefsIf ( font, predicat ) :
	for glyph in font.glyphs() :
		mustBeProcessed = False
		for ref in glyph.references :
			if predicat( ref ) :
				glyph.unlinkRef ( ref[0] )
				mustBeProcessed = True
		if mustBeProcessed :
			glyph.correctDirection ()
			glyph.round ()
			glyph.canonicalStart ()
			glyph.canonicalContours ()

def scaleEM ( font, em ) :
	xheight = font.os2_xheight
	capheight = font.os2_capheight
	scale = em / font.em
	font.em = em
	font.os2_xheight = int(xheight * scale)
	font.os2_capheight = int(capheight * scale)

def resetGlyphNames ( font, names = 'AGL For New Fonts' ) :
	for glyph in font :
		if font[ glyph ].unicode != -1 :
			font[ glyph ].glyphname = fontforge.nameFromUnicode( font[ glyph ].unicode, names )

def setRussianNames ( font ) :
	"""Keep the Russian localized names in sync with the English ones.

	Windows shows the Russian family name first, so an inherited name makes
	Type A and Type B look like the same font (and Type B opens as Type A).
	"""
	english = {}
	for lang, name, value in font.sfnt_names :
		if lang == 'English (US)' :
			english[ name ] = value
	family = english.get( 'Family', font.familyname )
	fullname = english.get( 'Fullname', font.fullname )
	subfamily = english.get( 'SubFamily', font.weight )

	def ru ( value ) :
		return ( value.replace( 'GOST', 'ГОСТ' )
			.replace( 'Type A', 'Тип А' ).replace( 'Type B', 'Тип Б' )
			.replace( 'Bold Italic', 'Полужирный наклонный' )
			.replace( 'Bold', 'Полужирный' )
			.replace( 'Regular', 'Обычный' ).replace( 'Italic', 'Наклонный' ) )

	font.appendSFNTName( 'Russian', 'Family', ru( family ) )
	font.appendSFNTName( 'Russian', 'SubFamily', ru( subfamily ) )
	font.appendSFNTName( 'Russian', 'Fullname', ru( fullname ) )
