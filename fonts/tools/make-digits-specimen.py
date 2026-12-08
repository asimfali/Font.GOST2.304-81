#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# Renders the digit rows of Type A and Type B for shape comparison.
#
# Usage: make-digits-specimen.py GOST2.304-81TypeA-Regular.ttf \
#            GOST2.304-81TypeB-Regular.ttf out.png

import sys
from PIL import Image, ImageDraw, ImageFont

pathA, pathB, outfile = sys.argv[1], sys.argv[2], sys.argv[3]
text = '0123456789'
size = 180
labelFont = ImageFont.truetype( '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 18 )

fontA = ImageFont.truetype( pathA, size )
fontB = ImageFont.truetype( pathB, size )
rowWidth = max( fontA.getlength( text ), fontB.getlength( text ) ) + 40
rowHeight = size + 40
overlayTop = 40 + rowHeight * 2 + 30

# per-digit overlay cell: wide enough for the widest digit of both fonts
cell = max( fontA.getlength( ch ) for ch in text ) * 1.0
cell = max( cell, max( fontB.getlength( ch ) for ch in text ) ) * 1.0
overlayWidth = int( cell * len( text ) ) + 40

width = int( max( rowWidth, overlayWidth ) )
img = Image.new( 'RGB', ( width, overlayTop + size + 60 ), 'white' )
draw = ImageDraw.Draw( img )

def drawRow ( y, font, label ) :
	draw.text( ( 20, y - 10 ), label, font = labelFont, fill = ( 90, 90, 90 ) )
	draw.text( ( 20, y + size - 10 ), text, font = font, fill = ( 0, 0, 0 ), anchor = 'ls' )

drawRow( 50, fontA, 'Тип А  d = h/14' )
drawRow( 50 + rowHeight, fontB, 'Тип Б  d = h/10' )

# Overlay: each digit is centred in its own cell, Type A red, Type B blue.
overlay = Image.new( 'RGB', ( width, size + 50 ), 'white' )
od = ImageDraw.Draw( overlay )
baseline = size + 5
for i, ch in enumerate( text ) :
	cx = 20 + cell * ( i + 0.5 )
	od.text( ( cx, baseline ), ch, font = fontA, fill = ( 220, 40, 40 ), anchor = 'ms' )
	od.text( ( cx, baseline ), ch, font = fontB, fill = ( 30, 80, 220 ), anchor = 'ms' )
img.paste( overlay, ( 0, overlayTop ) )
draw.text( ( 20, overlayTop + size + 25 ),
	'наложение по цифрам: красный — А, синий — Б', font = labelFont, fill = ( 90, 90, 90 ) )

img.save( outfile )
print( outfile, img.size )
