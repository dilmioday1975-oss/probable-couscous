#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
تصحيح وتطبيق تعديلات الوضع العمودي الأساسية على مجلد APK مفكوك بواسطة apktool.
الاستخدام:
    python fix_apk_layout.py /path/to/decompiled_apk

ملاحظة: هذا إصدار آمن ومكتمل للجزء الذي وصل من السكربت.
لا يتضمن الأجزاء المفقودة من النص الأصلي (تدوير ملء الشاشة/تعديلات Smali
وروابط التواصل)، لأن نهايتها لم تصل كاملة.
"""
import os
import sys
import shutil
import xml.etree.ElementTree as ET

ANDROID = "http://schemas.android.com/apk/res/android"
APP = "http://schemas.android.com/apk/res-auto"
ET.register_namespace("android", ANDROID)
ET.register_namespace("app", APP)

def die(message):
    raise SystemExit("ERROR: " + message)

def load_layout(root, name):
    # الأولوية للنسخة العمودية إن كانت موجودة، ثم layout-v22 ثم layout.
    candidates = [
        os.path.join(root, "res", "layout-port", name + ".xml"),
        os.path.join(root, "res", "layout-v22", name + ".xml"),
        os.path.join(root, "res", "layout", name + ".xml"),
    ]
    for path in candidates:
        if os.path.isfile(path):
            try:
                return ET.parse(path), path
            except ET.ParseError as exc:
                die(f"XML غير صالح في {path}: {exc}")
    die(f"لم يتم العثور على layout: {name}.xml")

def find(tree, view_id):
    wanted = view_id.split("/")[-1]
    for element in tree.getroot().iter():
        value = element.get(f"{{{ANDROID}}}id", "")
        if value.rsplit("/", 1)[-1] == wanted:
            return element
    die(f"لم يتم العثور على View بالمعرف: {view_id}")

def parent_of(tree, child):
    for parent in tree.getroot().iter():
        if child in list(parent):
            return parent
    die("تعذر العثور على العنصر الأب.")

def put(element, android=None, app=None):
    for key, value in (android or {}).items():
        element.set(f"{{{ANDROID}}}{key}", str(value))
    for key, value in (app or {}).items():
        element.set(f"{{{APP}}}{key}", str(value))

def box(element, width, height, **constraints):
    # إزالة قيود ConstraintLayout القديمة قبل وضع القيود الجديدة.
    for key in list(element.attrib):
        if key.startswith(f"{{{APP}}}layout_constraint"):
            del element.attrib[key]
    attrs = {"layout_width": width, "layout_height": height}
    put(element, attrs, {
        "layout_constraint" + key: value
        for key, value in constraints.items()
    })

FULL = {
    "Start_toStartOf": "parent",
    "End_toEndOf": "parent",
}

def save(tree, path, root):
    out_dir = os.path.join(root, "res", "layout-port")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, os.path.basename(path))
    tree.write(out_path, encoding="utf-8", xml_declaration=True)
    print("OK:", out_path)

def patch_live(root):
    tree, source = load_layout(root, "activity_live_tv_new")
    # عناصر قد تختلف بين إصدارات التطبيق؛ نوقف برسالة واضحة إذا كانت مفقودة.
    player = find(tree, "view_player")
    epg = find(tree, "view_epg_times")
    recycler = find(tree, "view_recy")

    # الشريط العلوي قد يكون موجوداً في بعض نسخ الواجهة.
    top = None
    try:
        top = find(tree, "view_top")
    except SystemExit:
        pass

    if top is not None:
        box(top, "0dp", "wrap_content", Top_toTopOf="parent", **FULL)
        put(top, {"elevation": "6dp", "background": "#66000000"})
        try:
            put(find(tree, "lbl_title"), {"visibility": "invisible"})
        except SystemExit:
            pass
        box(player, "0dp", "0dp", DimensionRatio="16:9",
            Top_toBottomOf="@id/view_top", **FULL)
    else:
        box(player, "0dp", "0dp", DimensionRatio="16:9",
            Top_toTopOf="parent", **FULL)

    box(epg, "0dp", "@dimen/_44sdp",
        Bottom_toBottomOf="parent", **FULL)
    box(recycler, "0dp", "0dp",
        Top_toBottomOf="@id/view_player",
        Bottom_toTopOf="@id/view_epg_times", **FULL)

    save(tree, source, root)

def patch_home(root):
    tree, source = load_layout(root, "activity_home_new")

    # البحث عن البطاقات الخمس. إذا لم تكن جميعها موجودة، نعرض المعرف المفقود.
    cards = [find(tree, f"lnr_{i}") for i in range(1, 6)]
    first_parent = parent_of(tree, cards[0])
    put(first_parent, {
        "orientation": "vertical",
        "paddingStart": "@dimen/_12sdp",
        "paddingEnd": "@dimen/_12sdp",
    })

    for i, card in enumerate(cards, 1):
        put(card, {
            "orientation": "horizontal",
            "gravity": "center_vertical",
            "layout_width": "match_parent",
            "layout_height": "@dimen/_52sdp",
            "layout_marginStart": "0dp",
            "layout_marginEnd": "0dp",
            "layout_marginBottom": "@dimen/_8sdp",
            "layout_gravity": "center",
        })
        put(find(tree, f"menu_{i}"), {
            "layout_width": "@dimen/_44sdp",
            "layout_height": "@dimen/_44sdp",
            "paddingTop": "0dp",
            "scaleType": "fitCenter",
        })
        put(find(tree, f"menu_lbl_{i}"), {
            "layout_marginBottom": "0dp",
            "layout_marginStart": "@dimen/_12sdp",
            "layout_gravity": "center_vertical",
        })

    # توسيع مساحة القائمة إذا كانت البنية متوافقة مع النسخة الأصلية.
    menu_recycler = find(tree, "menuRecyclerview")
    recycler_parent = parent_of(tree, menu_recycler)
    rec = parent_of(tree, recycler_parent)
    box(rec, "0dp", "0dp",
        Top_toBottomOf="@id/img_app_logo",
        Bottom_toTopOf="@id/view_button", **FULL)

    save(tree, source, root)

def patch_manifest(root):
    manifest = os.path.join(root, "AndroidManifest.xml")
    if not os.path.isfile(manifest):
        die("AndroidManifest.xml غير موجود في المجلد المحدد.")
    try:
        tree = ET.parse(manifest)
    except ET.ParseError as exc:
        die(f"AndroidManifest.xml غير صالح: {exc}")

    wide = {"VLCPlayActivity", "LiveVLCPlayActivity", "YTubeActivity", "TvGuideActivity"}
    changed = 0
    for activity in tree.getroot().iter("activity"):
        name = activity.get(f"{{{ANDROID}}}name", "")
        if name.startswith("com.beastmulti.") and name.rsplit(".", 1)[-1] not in wide:
            activity.set(f"{{{ANDROID}}}screenOrientation", "userPortrait")
            changed += 1

    if changed == 0:
        print("WARNING: لم يتم العثور على Activities مطابقة؛ لم يتغير Manifest.")
    tree.write(manifest, encoding="utf-8", xml_declaration=True)
    print(f"OK: portrait activities = {changed}")

def fix_invalid_image_alpha(root):
    # android:imageAlpha ليس attribute صالحاً لعناصر ImageView.
    # android:alpha هو البديل العام لشفافية الـ View.
    count = 0
    for base, _, files in os.walk(os.path.join(root, "res")):
        for filename in files:
            if not filename.endswith(".xml"):
                continue
            path = os.path.join(base, filename)
            try:
                tree = ET.parse(path)
            except ET.ParseError:
                continue
            changed = False
            for element in tree.getroot().iter():
                old = f"{{{ANDROID}}}imageAlpha"
                if old in element.attrib:
                    value = element.attrib.pop(old)
                    element.set(f"{{{ANDROID}}}alpha", value)
                    changed = True
                    count += 1
            if changed:
                tree.write(path, encoding="utf-8", xml_declaration=True)
                print("FIXED:", path)
    print(f"OK: imageAlpha replacements = {count}")

def main():
    if len(sys.argv) != 2:
        die("الاستخدام: python fix_apk_layout.py <مجلد_apktool>")
    root = os.path.abspath(sys.argv[1])
    if not os.path.isdir(root):
        die("المسار ليس مجلداً موجوداً: " + root)
    if not os.path.isfile(os.path.join(root, "AndroidManifest.xml")):
        die("المجلد لا يبدو كمجلد APK مفكوك: AndroidManifest.xml غير موجود.")

    # نسخة احتياطية قبل تعديل الملفات.
    backup = root + "_backup_before_portrait"
    if not os.path.exists(backup):
        shutil.copytree(root, backup)
        print("Backup:", backup)
    else:
        print("Backup موجود مسبقاً:", backup)

    fix_invalid_image_alpha(root)
    patch_live(root)
    patch_home(root)
    patch_manifest(root)
    print("\nانتهت التعديلات الأساسية. أعد البناء باستخدام apktool.")

if __name__ == "__main__":
    main()
