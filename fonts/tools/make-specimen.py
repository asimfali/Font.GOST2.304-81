#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# Renders a PNG specimen for a GOST 2.304-81 font.
#
# Usage: make-specimen.py <font.ttf> <out.png> <title>

import sys
from PIL import Image, ImageDraw, ImageFont

fontfile, outfile, title = sys.argv[1], sys.argv[2], sys.argv[3]
params = sys.argv[4] if len(sys.argv) > 4 else 'Параметры по ГОСТ 2.304-81'

lines = [
	(title, 56),
	('АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ Ё', 120),
	('абвгдежзийклмнопрстуфхцчшщъыьэюя ё', 120),
	('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 120),
	('abcdefghijklmnopqrstuvwxyz', 120),
	('0123456789  Ø ± × ° % № ( ) , . : ; - = /', 120),
	('ЧЕРТЁЖ 123  Ø40 ±0,5 ×2  45°  100 %  №5  (А-Б)', 88),
	(params, 48),
]

margin = 40
gap = 28
heights = []
rendered = []
width = 0
for text, size in lines:
	font = ImageFont.truetype(fontfile, size)
	bbox = font.getbbox(text)
	rendered.append((text, font, bbox))
	heights.append(bbox[3] - bbox[1])
	width = max(width, bbox[2] - bbox[0])

width += margin * 2

totalHeight = margin * 2 + sum(heights) + gap * (len(lines) - 1)
img = Image.new('RGB', (width, totalHeight), 'white')
draw = ImageDraw.Draw(img)
y = margin
for (text, font, bbox), h in zip(rendered, heights):
	draw.text((margin, y - bbox[1]), text, font=font, fill=(0, 0, 0))
	y += h + gap

img.save(outfile)
print(outfile, img.size)
