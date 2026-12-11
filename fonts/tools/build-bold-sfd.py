#!/usr/bin/python
# -*- coding: utf-8 -*-

import fontforge
import sys
import itgFontLib

sourcefile = sys.argv[1]
destfile = sys.argv[2]
strokeWidth = float( sys.argv[3] ) if len( sys.argv ) > 3 else 200.0

font = fontforge.open( sourcefile )
itgFontLib.fontPreProcessing( font )

isItalic = ( font.macstyle >= 0 and bool( font.macstyle & 2 ) ) or ( font.italicangle != 0 )

font.strokewidth = strokeWidth
font.uniqueid += 2
font.weight = 'Bold'
font.os2_weight = 700

if isItalic :
	font.macstyle = 3
	if font.fontname.endswith( '-Italic' ) :
		font.fontname = font.fontname[ :-len( '-Italic' ) ] + '-BoldItalic'
	else :
		font.fontname += '-BoldItalic'
	if font.fullname.endswith( ' Italic' ) :
		font.fullname = font.fullname[ :-len( ' Italic' ) ] + ' Bold Italic'
	else :
		font.fullname += ' Bold Italic'
	font.appendSFNTName( 'English (US)', 'SubFamily', 'Bold Italic' )
else :
	font.macstyle = 1
	font.fontname += '-Bold'
	font.fullname += ' Bold'
	font.appendSFNTName( 'English (US)', 'SubFamily', 'Bold' )

itgFontLib.setRussianNames( font )

font.save( destfile )
