#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成第八章神经网络实验报告 Word：复用聚类报告模板封面，按排版规范写入正文。"""
import zipfile, re, os
from lxml import etree

BASE = "."
TEMPLATE = ".数据挖掘/第八次作业_Contributor/作业1_聚类分析实验报告.docx"
TARGET = ".数据挖掘/第十一次作业_Contributor/作业_第九章贝叶斯分类实验报告_Contributor_.docx"
MD = os.path.join(BASE, "report_content.md")
SHOTS = os.path.join(BASE, "screenshots")

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
WP = '{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}'
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
PIC = '{http://schemas.openxmlformats.org/drawingml/2006/picture}'
PKG = '{http://schemas.openxmlformats.org/package/2006/relationships}'
CT = '{http://schemas.openxmlformats.org/package/2006/content-types}'

zin = zipfile.ZipFile(TEMPLATE)
parts = {i.filename: zin.read(i.filename) for i in zin.infolist()}
zin.close()

doc = etree.fromstring(parts['word/document.xml'])
body = doc.find(W + 'body')
children = list(body)
cover = children[:14]
for el in children[14:]:
    if el.tag == W + 'sectPr':
        continue
    body.remove(el)
for p in cover:
    for t in p.iter(W + 't'):
        if t.text and '2026.11.22' in t.text:
            t.text = t.text.replace('2026.11.22', '2026.12.03')


def get_pPr(p):
    pPr = p.find(W + 'pPr')
    if pPr is None:
        pPr = etree.Element(W + 'pPr')
        p.insert(0, pPr)
    return pPr


def set_spacing(pPr, before=0, after=0, line=None, before_lines=None, after_lines=None):
    sp = pPr.find(W + 'spacing')
    if sp is None:
        sp = etree.SubElement(pPr, W + 'spacing')
    for a in list(sp.attrib):
        del sp.attrib[a]
    sp.set(W + 'before', str(before))
    sp.set(W + 'after', str(after))
    if line is not None:
        sp.set(W + 'line', str(line))
        sp.set(W + 'lineRule', 'auto')
    if before_lines is not None:
        sp.set(W + 'beforeLines', str(before_lines))
    if after_lines is not None:
        sp.set(W + 'afterLines', str(after_lines))


def set_indent(pPr, first_chars=0, first=0):
    ind = pPr.find(W + 'ind')
    if ind is None:
        ind = etree.SubElement(pPr, W + 'ind')
    for a in list(ind.attrib):
        del ind.attrib[a]
    ind.set(W + 'firstLineChars', str(first_chars))
    ind.set(W + 'firstLine', str(first))
    ind.set(W + 'left', '0')
    ind.set(W + 'right', '0')


def set_jc(pPr, val):
    jc = pPr.find(W + 'jc')
    if jc is None:
        jc = etree.SubElement(pPr, W + 'jc')
    jc.set(W + 'val', val)


def set_pstyle(pPr, val):
    ps = pPr.find(W + 'pStyle')
    if ps is None:
        ps = etree.Element(W + 'pStyle')
        pPr.insert(0, ps)
    ps.set(W + 'val', val)


def make_run(text, size=24, bold=False, font='song'):
    r = etree.Element(W + 'r')
    rPr = etree.SubElement(r, W + 'rPr')
    rf = etree.SubElement(rPr, W + 'rFonts')
    if font == 'mono':
        for k in ('ascii', 'hAnsi', 'cs'):
            rf.set(W + k, 'Consolas')
        rf.set(W + 'eastAsia', '宋体')
    else:
        for k in ('ascii', 'hAnsi', 'cs'):
            rf.set(W + k, 'Times New Roman')
        rf.set(W + 'eastAsia', '宋体')
        rf.set(W + 'hint', 'eastAsia')
    if bold:
        etree.SubElement(rPr, W + 'b')
        etree.SubElement(rPr, W + 'bCs')
    etree.SubElement(rPr, W + 'color', **{W + 'val': '000000'})
    for tag in ('sz', 'szCs'):
        e = etree.SubElement(rPr, W + tag)
        e.set(W + 'val', str(size))
    t = etree.SubElement(r, W + 't')
    t.text = text
    if text != text.strip():
        t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    return r


def make_para(text, kind='body'):
    p = etree.Element(W + 'p')
    pPr = get_pPr(p)
    if kind == 'h1':
        set_pstyle(pPr, '2')
        set_spacing(pPr, before_lines=50, after_lines=50)
        set_indent(pPr)
        set_jc(pPr, 'left')
        p.append(make_run(text, size=28, bold=True))
    elif kind == 'h2':
        set_pstyle(pPr, '3')
        set_spacing(pPr, before_lines=50, after_lines=50)
        set_indent(pPr)
        set_jc(pPr, 'left')
        p.append(make_run(text, size=24, bold=True))
    elif kind == 'h3':
        set_pstyle(pPr, '1')
        set_spacing(pPr, before_lines=30, after_lines=30, line=360)
        set_indent(pPr)
        set_jc(pPr, 'left')
        p.append(make_run(text, size=24, bold=True))
    elif kind == 'caption':
        set_pstyle(pPr, '1')
        set_spacing(pPr, line=240)
        set_indent(pPr)
        set_jc(pPr, 'center')
        p.append(make_run(text, size=21, bold=True))
    else:
        set_pstyle(pPr, '1')
        set_spacing(pPr, line=360)
        set_indent(pPr, first_chars=200, first=480)
        set_jc(pPr, 'both')
        p.append(make_run(text, size=24, bold=False))
    return p


rels = etree.fromstring(parts['word/_rels/document.xml.rels'])
existing_ids = [int(x.get('Id')[3:]) for x in rels if re.match(r'rId\d+$', x.get('Id', ''))]
next_rid = max(existing_ids) + 1 if existing_ids else 1


def add_image_para(fname, rid_counter):
    global next_rid
    path = os.path.join(SHOTS, fname)
    media_name = 'image_bayes_%d.png' % rid_counter
    parts['word/media/' + media_name] = open(path, 'rb').read()
    rel = etree.SubElement(rels, PKG + 'Relationship')
    rid = 'rId%d' % next_rid
    next_rid += 1
    rel.set('Id', rid)
    rel.set('Type', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/image')
    rel.set('Target', 'media/' + media_name)
    p = etree.Element(W + 'p')
    pPr = get_pPr(p)
    set_spacing(pPr, before=0, after=0)
    set_indent(pPr)
    set_jc(pPr, 'center')
    r = etree.SubElement(p, W + 'r')
    drawing = etree.SubElement(r, W + 'drawing')
    inline = etree.SubElement(drawing, WP + 'inline', distT='0', distB='0', distL='0', distR='0')
    cx, cy = 5400000, 3375000
    etree.SubElement(inline, WP + 'extent', cx=str(cx), cy=str(cy))
    etree.SubElement(inline, WP + 'effectExtent', l='0', t='0', r='0', b='0')
    etree.SubElement(inline, WP + 'docPr', id=str(3000 + rid_counter), name='Picture %d' % rid_counter, descr=fname)
    etree.SubElement(inline, WP + 'cNvGraphicFramePr')
    graphic = etree.SubElement(inline, A + 'graphic')
    gdata = etree.SubElement(graphic, A + 'graphicData', uri='http://schemas.openxmlformats.org/drawingml/2006/picture')
    pic = etree.SubElement(gdata, PIC + 'pic')
    nv = etree.SubElement(pic, PIC + 'nvPicPr')
    etree.SubElement(nv, PIC + 'cNvPr', id=str(4000 + rid_counter), name=fname)
    etree.SubElement(nv, PIC + 'cNvPicPr')
    blip = etree.SubElement(pic, PIC + 'blipFill')
    etree.SubElement(blip, A + 'blip', {R + 'embed': rid})
    etree.SubElement(etree.SubElement(blip, A + 'stretch'), A + 'fillRect')
    spPr = etree.SubElement(pic, PIC + 'spPr')
    xfrm = etree.SubElement(spPr, A + 'xfrm')
    etree.SubElement(xfrm, A + 'off', x='0', y='0')
    etree.SubElement(xfrm, A + 'ext', cx=str(cx), cy=str(cy))
    etree.SubElement(etree.SubElement(spPr, A + 'prstGeom', prst='rect'), A + 'avLst')
    return p


def make_table(rows):
    tbl = etree.Element(W + 'tbl')
    tblPr = etree.SubElement(tbl, W + 'tblPr')
    etree.SubElement(tblPr, W + 'tblW', **{W + 'w': '5000', W + 'type': 'pct'})
    etree.SubElement(tblPr, W + 'jc', **{W + 'val': 'center'})
    borders = etree.SubElement(tblPr, W + 'tblBorders')
    for side, val in [('top', 'single'), ('bottom', 'single'), ('left', 'nil'),
                      ('right', 'nil'), ('insideH', 'nil'), ('insideV', 'nil')]:
        e = etree.SubElement(borders, W + side, **{W + 'val': val})
        if val == 'single':
            e.set(W + 'sz', '8'); e.set(W + 'space', '0'); e.set(W + 'color', '000000')
    etree.SubElement(tblPr, W + 'tblLayout', **{W + 'type': 'autofit'})
    for ri, row in enumerate(rows):
        tr = etree.SubElement(tbl, W + 'tr')
        for cell in row:
            tc = etree.SubElement(tr, W + 'tc')
            tcPr = etree.SubElement(tc, W + 'tcPr')
            etree.SubElement(tcPr, W + 'vAlign', **{W + 'val': 'center'})
            if ri == 0:
                cb = etree.SubElement(tcPr, W + 'tcBorders')
                bt = etree.SubElement(cb, W + 'bottom', **{W + 'val': 'single'})
                bt.set(W + 'sz', '8'); bt.set(W + 'space', '0'); bt.set(W + 'color', '000000')
            p = etree.SubElement(tc, W + 'p')
            pp = get_pPr(p)
            set_spacing(pp, line=240)
            set_indent(pp)
            set_jc(pp, 'center')
            p.append(make_run(cell, size=21, bold=(ri == 0)))
    return tbl


lines = open(MD, encoding='utf-8').read().splitlines()
blocks = []
i = 0
img_no = 0
while i < len(lines):
    line = lines[i].strip()
    if not line:
        i += 1
        continue
    if line.startswith('【IMG:'):
        fname = re.match(r'【IMG:([^】]+)】', line).group(1)
        img_no += 1
        blocks.append(('img', fname))
        i += 1
        continue
    if line.startswith('### '):
        blocks.append(('h3', line[4:].strip()))
        i += 1
        continue
    if line.startswith('## '):
        blocks.append(('h2', line[3:].strip()))
        i += 1
        continue
    if line.startswith('# '):
        blocks.append(('h1', line[2:].strip()))
        i += 1
        continue
    if re.match(r'^(图|表)\d+', line):
        blocks.append(('caption', line))
        i += 1
        continue
    if line.startswith('|') and i + 1 < len(lines) and re.match(r'^\|[\s\-:|]+\|$', lines[i + 1].strip()):
        rows = []
        header = [c.strip() for c in line.strip('|').split('|')]
        rows.append(header)
        i += 2
        while i < len(lines) and lines[i].strip().startswith('|'):
            rows.append([c.strip() for c in lines[i].strip().strip('|').split('|')])
            i += 1
        blocks.append(('table', rows))
        continue
    blocks.append(('body', line))
    i += 1

sectPr = body.find(W + 'sectPr')
insert_at = list(body).index(sectPr) if sectPr is not None else len(body)
write_img_no = 0
for kind, val in blocks:
    if kind == 'img':
        write_img_no += 1
        el = add_image_para(val, write_img_no)
    elif kind == 'table':
        el = make_table(val)
    else:
        el = make_para(val, kind)
    body.insert(insert_at, el)
    insert_at += 1

cts = etree.fromstring(parts['[Content_Types].xml'])
has_png = any(x.get('Extension') == 'png' for x in cts if x.tag == CT + 'Default')
if not has_png:
    etree.SubElement(cts, CT + 'Default', Extension='png', ContentType='image/png')

parts['word/document.xml'] = etree.tostring(doc, xml_declaration=True, encoding='UTF-8', standalone=True)
parts['word/_rels/document.xml.rels'] = etree.tostring(rels, xml_declaration=True, encoding='UTF-8', standalone=True)
parts['[Content_Types].xml'] = etree.tostring(cts, xml_declaration=True, encoding='UTF-8', standalone=True)

os.makedirs(os.path.dirname(TARGET), exist_ok=True)
zout = zipfile.ZipFile(TARGET, 'w', zipfile.ZIP_DEFLATED)
for name, data in parts.items():
    zout.writestr(name, data)
zout.close()

print('已生成:', TARGET)
print('段落块数:', len(blocks), '图片数:', img_no)
