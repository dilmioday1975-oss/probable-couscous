#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Responsive portrait layout patch for an apktool-decoded Android app.

Usage: python patch_responsive.py /path/to/decompiled_apk
This patch changes layouts/orientation only. It does not alter login, DEX,
networking, player logic, native libraries, signatures, or channel data.
"""
import os, sys, shutil, xml.etree.ElementTree as ET
A='http://schemas.android.com/apk/res/android'
R='http://schemas.android.com/apk/res-auto'
ET.register_namespace('android',A); ET.register_namespace('app',R)
def q(ns,k): return '{%s}%s'%(ns,k)
def die(s): raise SystemExit('ERROR: '+s)
def parse(path):
    try: return ET.parse(path)
    except Exception as e: die(f'XML غير صالح: {path}: {e}')
def locate(root,name):
    for d in ('layout-port','layout-v22','layout'):
        p=os.path.join(root,'res',d,name+'.xml')
        if os.path.isfile(p): return p
    die('الملف غير موجود: '+name+'.xml')
def find(tree,name,required=True):
    for e in tree.getroot().iter():
        if e.get(q(A,'id'),'').rsplit('/',1)[-1]==name: return e
    if required: die('المعرف غير موجود في XML: '+name)
    return None
def parent(tree,child):
    for p in tree.getroot().iter():
        if child in list(p): return p
    return None
def put(e,**attrs):
    for k,v in attrs.items(): e.set(q(A,k),str(v))
def constraints(e,**attrs):
    for k in list(e.attrib):
        if k.startswith(q(R,'layout_constraint')): del e.attrib[k]
    for k,v in attrs.items(): e.set(q(R,'layout_constraint'+k),v)
def save_as_port(root,source,tree):
    out=os.path.join(root,'res','layout-port',os.path.basename(source))
    os.makedirs(os.path.dirname(out),exist_ok=True)
    tree.write(out,encoding='utf-8',xml_declaration=True)
    print('UPDATED',out)
def patch_home(root):
    src=locate(root,'activity_home_new'); t=parse(src)
    cards=[find(t,f'lnr_{i}',False) for i in range(1,6)]
    cards=[x for x in cards if x is not None]
    if not cards: print('SKIP home: no lnr_1..lnr_5'); return
    p=parent(t,cards[0])
    if p is not None and p.tag.endswith(('LinearLayout','LinearLayoutCompat')):
        put(p,orientation='vertical',paddingStart='12dp',paddingEnd='12dp')
    for i,c in enumerate(cards,1):
        put(c,orientation='horizontal',gravity='center_vertical',layout_width='match_parent',
            layout_height='wrap_content',layout_minHeight='52dp',layout_marginStart='0dp',
            layout_marginEnd='0dp',layout_marginBottom='8dp')
        icon=find(t,f'menu_{i}',False)
        if icon is not None: put(icon,layout_width='42dp',layout_height='42dp',scaleType='fitCenter')
        label=find(t,f'menu_lbl_{i}',False)
        if label is not None: put(label,layout_marginStart='12dp',layout_marginBottom='0dp',layout_gravity='center_vertical')
    # Keep main list inside the available vertical area where known IDs exist.
    rv=find(t,'menuRecyclerview',False); button=find(t,'view_button',False); logo=find(t,'img_app_logo',False)
    if rv is not None and rv.tag.endswith('RecyclerView'):
        put(rv,layout_width='match_parent',layout_height='0dp')
        if logo is not None: constraints(rv,Top_toBottomOf='@id/img_app_logo')
        if button is not None: constraints(rv,Bottom_toTopOf='@id/view_button')
    save_as_port(root,src,t)
def patch_live(root):
    src=locate(root,'activity_live_tv_new'); t=parse(src)
    player=find(t,'view_player',False); top=find(t,'view_top',False)
    epg=find(t,'view_epg_times',False); listing=find(t,'view_recy',False)
    if player is None or listing is None: print('SKIP live: player/list not found'); return
    if top is not None:
        put(top,layout_width='match_parent',layout_height='wrap_content',elevation='6dp')
        constraints(top,Top_toTopOf='parent',Start_toStartOf='parent',End_toEndOf='parent')
        constraints(player,Top_toBottomOf='@id/view_top',Start_toStartOf='parent',End_toEndOf='parent')
    else:
        constraints(player,Top_toTopOf='parent',Start_toStartOf='parent',End_toEndOf='parent')
    put(player,layout_width='0dp',layout_height='0dp')
    player.set(q(R,'layout_constraintDimensionRatio'),'16:9')
    if epg is not None:
        put(epg,layout_width='0dp',layout_height='44dp')
        constraints(epg,Bottom_toBottomOf='parent',Start_toStartOf='parent',End_toEndOf='parent')
        constraints(listing,Top_toBottomOf='@id/view_player',Bottom_toTopOf='@id/view_epg_times',Start_toStartOf='parent',End_toEndOf='parent')
    else:
        constraints(listing,Top_toBottomOf='@id/view_player',Bottom_toBottomOf='parent',Start_toStartOf='parent',End_toEndOf='parent')
    put(listing,layout_width='0dp',layout_height='0dp')
    save_as_port(root,src,t)
def patch_orientation(root):
    p=os.path.join(root,'AndroidManifest.xml'); t=parse(p); count=0
    wide={'VLCPlayActivity','LiveVLCPlayActivity','YTubeActivity','TvGuideActivity'}
    for act in t.getroot().iter('activity'):
        n=act.get(q(A,'name'),'')
        if n.startswith('com.beastmulti.') and n.rsplit('.',1)[-1] not in wide:
            act.set(q(A,'screenOrientation'),'userPortrait'); count+=1
    t.write(p,encoding='utf-8',xml_declaration=True)
    print('Portrait activities:',count)
def main():
    if len(sys.argv)!=2: die('الاستخدام: python patch_responsive.py <مجلد_apktool>')
    root=os.path.abspath(sys.argv[1])
    if not os.path.isfile(os.path.join(root,'AndroidManifest.xml')): die('المجلد ليس APK مفكوكاً بواسطة apktool')
    backup=root+'_backup_responsive'
    if not os.path.exists(backup): shutil.copytree(root,backup); print('Backup:',backup)
    patch_home(root); patch_live(root); patch_orientation(root)
    print('\nتم تطبيق تعديلات التوافق العمودي الأساسية. افحص البناء باستخدام apktool.')
if __name__=='__main__': main()
