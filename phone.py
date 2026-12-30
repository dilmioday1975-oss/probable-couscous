"""تصميم عمودي للهاتف: الشاشة الرئيسية وشاشة البث المباشر. يعمل على مجلد apktool المفكوك."""
import sys, os, re, glob, shutil, xml.etree.ElementTree as ET

A = "http://schemas.android.com/apk/res/android"
R = "http://schemas.android.com/apk/res-auto"
ET.register_namespace("android", A)
ET.register_namespace("app", R)
root = sys.argv[1]

def load(name):
    # نسخة v22 هي التي تُستعمل في الهواتف الحديثة إن وجدت
    for d in ("layout-v22", "layout"):
        p = f"{root}/res/{d}/{name}.xml"
        if os.path.exists(p):
            return ET.parse(p)
    sys.exit(f"missing layout: {name}")

def find(tree, vid):
    for el in tree.getroot().iter():
        if el.get(f"{{{A}}}id", "").split("/")[-1] == vid:
            return el
    sys.exit(f"missing view: {vid}")

def put(el, android=None, app=None):
    for k, v in (android or {}).items():
        el.set(f"{{{A}}}{k}", v)
    for k, v in (app or {}).items():
        el.set(f"{{{R}}}{k}", v)

def box(el, width, height, **cons):
    """يمسح القيود القديمة ثم يضع الجديدة."""
    for k in list(el.attrib):
        if k.startswith(f"{{{R}}}layout_constraint"):
            del el.attrib[k]
    put(el, {"layout_width": width, "layout_height": height},
        {f"layout_constraint{k}": v for k, v in cons.items()})

FULL = dict(Start_toStartOf="parent", End_toEndOf="parent")

def save(tree, name):
    os.makedirs(f"{root}/res/layout-port", exist_ok=True)
    tree.write(f"{root}/res/layout-port/{name}.xml", encoding="utf-8", xml_declaration=True)

# ---- البث المباشر: الفيديو فوق، ثم البرنامج الحالي، ثم القنوات ----
t = load("activity_live_tv_new")
box(find(t, "view_player"), "0dp", "0dp", DimensionRatio="16:9",
    Top_toBottomOf="@id/view_top", **FULL)
box(find(t, "view_epg_times"), "0dp", "@dimen/_80sdp",
    Top_toBottomOf="@id/view_player", **FULL)
box(find(t, "view_recy"), "0dp", "0dp", Top_toBottomOf="@id/view_epg_times",
    Bottom_toBottomOf="parent", **FULL)
save(t, "activity_live_tv_new")

# ---- الرئيسية: خمس بطاقات عريضة واحدة تحت الأخرى ----
t = load("activity_home_new")
parents = {c: p for p in t.getroot().iter() for c in p}
cards = [find(t, f"lnr_{i}") for i in range(1, 6)]
put(parents[cards[0]], {"orientation": "vertical", "paddingStart": "@dimen/_12sdp",
                        "paddingEnd": "@dimen/_12sdp"})
for i, card in enumerate(cards, 1):
    put(card, {"orientation": "horizontal", "gravity": "center_vertical",
               "layout_width": "match_parent", "layout_height": "@dimen/_52sdp",
               "layout_marginStart": "0dp", "layout_marginEnd": "0dp",
               "layout_marginBottom": "@dimen/_8sdp", "layout_gravity": "center"})
    put(find(t, f"menu_{i}"), {"layout_width": "@dimen/_44sdp", "layout_height": "@dimen/_44sdp",
                               "paddingTop": "0dp", "scaleType": "fitCenter"})
    put(find(t, f"menu_lbl_{i}"), {"layout_marginBottom": "0dp", "layout_marginStart": "@dimen/_12sdp",
                                   "layout_gravity": "center_vertical"})
rec = parents[parents[find(t, "menuRecyclerview")]]   # RelativeLayout
box(rec, "0dp", "0dp", Top_toBottomOf="@id/img_app_logo",
    Bottom_toTopOf="@id/view_button", **FULL)
save(t, "activity_home_new")

# ---- باقي الشاشات بالوضع العمودي ----
def parent_of(tree, el):
    return next(p for p in tree.getroot().iter() if el in list(p))

# تفاصيل الفيلم: الملصق ثم الأزرار ثم الوصف
t = load("activity_movie_detail")
banner, btns = find(t, "view_banner"), find(t, "view_btn")
info = parent_of(t, find(t, "txt_name"))
box(banner, "@dimen/_165sdp", "@dimen/_230sdp", Top_toTopOf="parent", **FULL)
box(btns, "0dp", "wrap_content", Top_toBottomOf="@id/view_banner", **FULL)
box(info, "0dp", "wrap_content", Top_toBottomOf="@id/view_btn", **FULL)
save(t, "activity_movie_detail")

# المواسم: الملصق فوق والقوائم تحته
t = load("activity_season")
banner = find(t, "view_banner")
side = parent_of(t, find(t, "tablayout"))
box(banner, "@dimen/_100sdp", "@dimen/_140sdp", Top_toTopOf="parent", **FULL)
box(side, "0dp", "0dp", Top_toBottomOf="@id/view_banner", Bottom_toBottomOf="parent", **FULL)
save(t, "activity_season")

# إعادة البث: قائمة بعرض الشاشة
t = load("activity_catchup")
box(find(t, "container"), "0dp", "0dp", Top_toBottomOf="@id/view_top", Bottom_toBottomOf="parent", **FULL)
save(t, "activity_catchup")

t = load("activity_catchup_detail")
box(find(t, "view_player"), "0dp", "0dp", DimensionRatio="16:9", Top_toTopOf="parent", **FULL)
box(find(t, "img_close"), "@dimen/_40sdp", "@dimen/_40sdp",
    Top_toBottomOf="@id/view_player", Start_toStartOf="parent")
box(find(t, "view_info"), "0dp", "wrap_content", Top_toBottomOf="@id/view_player",
    Start_toEndOf="@id/img_close", End_toEndOf="parent")
save(t, "activity_catchup_detail")

# اختيار السيرفر: الشعار فوق والقائمة تحته
t = load("activity_login_mac")
logo_box = find(t, "view_app_info")
listing = parent_of(t, find(t, "recyclerView"))
box(logo_box, "0dp", "wrap_content", Top_toTopOf="parent", **FULL)
box(listing, "0dp", "0dp", Top_toBottomOf="@id/view_app_info", Bottom_toBottomOf="parent", **FULL)
box(find(t, "view2"), "0dp", "0dp", Top_toTopOf="parent", Bottom_toBottomOf="parent", **FULL)
save(t, "activity_login_mac")

# شبكة الأفلام والمسلسلات: نصف عدد الأعمدة في الوضع العمودي
P = "Lcom/beastmulti/legacystb/Phone;"
spans = 0
for cls in ("movie/MoviesActivity", "series/SeriesActivity", "catchup/CatchUpFragment"):
    for f in glob.glob(f"{root}/smali*/com/beastmulti/legacystb/{cls}.smali"):
        code = open(f, encoding="utf-8").read()
        code, c = re.subn(
            r"( +)(invoke-direct \{\w+, \w+, (\w+)\}, Landroidx/recyclerview/widget/GridLayoutManager;"
            r"-><init>\(Landroid/content/Context;I\)V)",
            lambda m: f"{m[1]}invoke-static {{{m[3]}}}, {P}->span(I)I\n\n{m[1]}move-result {m[3]}\n\n{m[1]}{m[2]}",
            code)
        open(f, "w", encoding="utf-8").write(code)
        spans += c
assert spans, "لم يتم العثور على شبكة الأفلام"
home = glob.glob(f"{root}/smali*/com/beastmulti/legacystb/initialization/HomeActivityNew.smali")[0]
os.makedirs(f"{root}/smali_classes3/com/beastmulti/legacystb", exist_ok=True)
with open(f"{root}/smali_classes3/com/beastmulti/legacystb/Phone.smali", "w", encoding="utf-8") as f:
    f.write(f""".class public {P}
.super Ljava/lang/Object;

.method public static span(I)I
    .locals 3
    invoke-static {{}}, Landroid/content/res/Resources;->getSystem()Landroid/content/res/Resources;
    move-result-object v0
    invoke-virtual {{v0}}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;
    move-result-object v0
    iget v1, v0, Landroid/util/DisplayMetrics;->widthPixels:I
    iget v2, v0, Landroid/util/DisplayMetrics;->heightPixels:I
    if-ge v1, v2, :wide
    div-int/lit8 p0, p0, 0x2
    :wide
    return p0
.end method
""")
print(f"grids: {spans}")

# ---- كل الشاشات عمودية، ما عدا المشغلات ودليل البرامج تبقى أفقية ----
WIDE = ("VLCPlayActivity", "LiveVLCPlayActivity", "YTubeActivity", "TvGuideActivity")
mp = f"{root}/AndroidManifest.xml"
m = ET.parse(mp)
done = 0
for act in m.getroot().iter("activity"):
    name = act.get(f"{{{A}}}name", "")
    if name.startswith("com.beastmulti.") and name.split(".")[-1] not in WIDE:
        act.set(f"{{{A}}}screenOrientation", "userPortrait")
        done += 1
assert done >= 2, "activities not found"
m.write(mp, encoding="utf-8", xml_declaration=True)
print(f"portrait screens: {done}")

# ---- الخلفية الجديدة: كاملة في الوضع العمودي، ومقصوصة من الوسط في الأفقي ----
import glob, shutil
here = os.path.dirname(os.path.abspath(__file__))
for f in glob.glob(f"{root}/res/drawable*/app_bg.*"):
    os.remove(f)
for folder, src in (("drawable", "bg_land.jpg"), ("drawable-port", "bg_port.jpg")):
    os.makedirs(f"{root}/res/{folder}", exist_ok=True)
    shutil.copy(f"{here}/{src}", f"{root}/res/{folder}/app_bg.jpg")

# ---- روابط التواصل أسفل الرئيسية في المنتصف ----
H = "Lcom/beastmulti/legacystb/initialization/HomeActivityNew;"
links = [("Facebook", "openFacebook", "https://www.facebook.com/dilmi.oday"),
         ("Instagram", "openInstagram", "https://www.instagram.com/odey_dl")]
t = ET.parse(f"{root}/res/layout-port/activity_home_new.xml")
box(find(t, "view_button"), "match_parent", "wrap_content", Bottom_toBottomOf="parent")
put(find(t, "view_button"), {"layout_marginBottom": "@dimen/_44sdp"})
bar = ET.Element("LinearLayout")
box(bar, "wrap_content", "wrap_content", Bottom_toBottomOf="parent", **FULL)
put(bar, {"orientation": "horizontal", "layout_marginBottom": "@dimen/_8sdp"})
for label, method, _ in links:
    put(ET.SubElement(bar, "TextView"), {
        "layout_width": "wrap_content", "layout_height": "@dimen/_30sdp", "text": label,
        "textColor": "#ffffffff", "textSize": "@dimen/_12ssp", "gravity": "center",
        "background": "@drawable/bg_btn_login", "paddingStart": "@dimen/_16sdp",
        "paddingEnd": "@dimen/_16sdp", "layout_marginStart": "@dimen/_6sdp",
        "layout_marginEnd": "@dimen/_6sdp", "onClick": method, "clickable": "true", "focusable": "true"})
top = t.getroot()
top.insert(len(top) - 1, bar)   # قبل نافذة التحميل
save(t, "activity_home_new")

act = glob.glob(f"{root}/smali*/com/beastmulti/legacystb/initialization/HomeActivityNew.smali")[0]
code = open(act, encoding="utf-8").read()
for _, method, url in links:
    code += f"""
.method public {method}(Landroid/view/View;)V
    .locals 3
    :try_start
    new-instance v0, Landroid/content/Intent;
    const-string v1, "android.intent.action.VIEW"
    const-string v2, "{url}"
    invoke-static {{v2}}, Landroid/net/Uri;->parse(Ljava/lang/String;)Landroid/net/Uri;
    move-result-object v2
    invoke-direct {{v0, v1, v2}}, Landroid/content/Intent;-><init>(Ljava/lang/String;Landroid/net/Uri;)V
    invoke-virtual {{p0, v0}}, {H}->startActivity(Landroid/content/Intent;)V
    :try_end
    .catch Landroid/content/ActivityNotFoundException; {{:try_start .. :try_end}} :done
    :done
    return-void
.end method
"""
open(act, "w", encoding="utf-8").write(code)

# ---- استبدال صور الشعارات القديمة بشعار Odey Tv ----
logo = f"{root}/res/drawable/app_logo.png"
old = [f for n in ("ic_launcher", "banner") for f in glob.glob(f"{root}/res/drawable*/{n}.png")
       + glob.glob(f"{root}/res/mipmap*/{n}.png")]
assert old and os.path.exists(logo), "لم يتم العثور على صور الشعار"
for f in old:
    shutil.copy(logo, f)
print(f"old logos replaced: {len(old)}")

# ---- ستايل زجاجي شفاف (مستوحى من زجاج آيفون) ----
def shape(colors, stroke, width="1dp", radius="22dp"):
    a, b, c = colors
    return (f'<shape android:shape="rectangle">'
            f'<gradient android:angle="270" android:startColor="{a}" android:centerColor="{b}" android:endColor="{c}"/>'
            f'<stroke android:width="{width}" android:color="{stroke}"/>'
            f'<corners android:radius="{radius}"/></shape>')

CLEAR = (("#4dffffff", "#1affffff", "#26ffffff"), "#59ffffff")
ACTIVE = (("#99d7a6ff", "#668b2fe0", "#805b16b0"), "#ccffffff")
SOLID = (("#f23a2458", "#f2241238", "#f21b0d2c"), "#66ffffff")
STYLES = {n: CLEAR for n in (
    "bg_btn", "bg_btn_login", "bg_edt_login", "bg_img_white", "bg_login_panel", "bg_player_btn",
    "bg_search_box", "bg_unselected_menu", "btn_drawable", "dw_bg_home_recycler",
    "dw_bg_livetv_catchup_btn", "dw_bg_livetv_catchup_btn_disable")}
STYLES.update(bg_selected_menu=ACTIVE, bg_setting_alert=SOLID)

glassed = 0
for f in glob.glob(f"{root}/res/drawable*/*.xml"):
    name = os.path.basename(f)[:-4]
    if name not in STYLES:
        continue
    normal = STYLES[name]
    on = SOLID if name == "bg_setting_alert" else ACTIVE
    items = "".join(f'<item android:state_{st}="true">{shape(*on, width="1.5dp")}</item>'
                    for st in ("pressed", "focused", "selected"))
    with open(f, "w", encoding="utf-8") as out:
        out.write(f'<?xml version="1.0" encoding="utf-8"?>\n<selector xmlns:android="{A}">'
                  f'{items}<item>{shape(*normal)}</item></selector>')
    glassed += 1
assert glassed, "لم يتم العثور على ملفات الأزرار"
print(f"glass: {glassed}")

# ---- قائمة الدول: بطاقات زجاجية عصرية (السلوك كما هو) ----
p = f"{root}/res/layout/item_category.xml"
t = ET.parse(p)
card = t.getroot()
put(card, {"layout_marginTop": "8dp", "layout_marginStart": "8dp", "layout_marginEnd": "8dp"},
    {"cardBackgroundColor": "#26ffffff", "cardCornerRadius": "18dp",
     "strokeColor": "#59ffffff", "strokeWidth": "1dp"})
put(card[0], {"padding": "10dp"})   # المحتوى داخل البطاقة
put(find(t, "img_play"), {"visibility": "visible", "layout_width": "36dp", "layout_height": "36dp",
                          "padding": "7dp", "src": "@drawable/ic_tv_icon", "scaleType": "fitCenter"})
put(find(t, "title"), {"layout_marginStart": "12dp", "textSize": "@dimen/_13ssp",
                       "textColor": "#ffffffff", "scaleX": "1.0", "scaleY": "1.0",
                       "fontFamily": "@font/sf_pro_disp_semibold"})
t.write(p, encoding="utf-8", xml_declaration=True)
print("modern list: OK")

# ---- الإعدادات: نافذة أعرض وكل خيار في بطاقة زجاجية ----
def edit(name, fn):
    f = f"{root}/res/layout/{name}.xml"
    t = ET.parse(f)
    fn(t)
    t.write(f, encoding="utf-8", xml_declaration=True)

def widen(t):
    put(t.getroot()[0], {"layout_marginStart": "@dimen/_12sdp", "layout_marginEnd": "@dimen/_12sdp"})

def card(t):
    r = t.getroot()
    put(r, {"background": "@drawable/bg_btn", "padding": "10dp", "layout_marginTop": "4dp",
            "layout_marginBottom": "4dp", "layout_marginStart": "10dp", "layout_marginEnd": "10dp"})
    put(find(t, "title"), {"textColor": "#ffffffff", "textSize": "@dimen/_13ssp"})

def menu_card(t):
    card(t)
    put(find(t, "img_item"), {"layout_marginStart": "4dp"})

for name, fn in (("alert_setting", widen), ("alert_setting_hide", widen),
                 ("item_setting_menu", menu_card), ("item_setting_hide", card)):
    edit(name, fn)

# نص أسود فوق زر شفاف لا يُقرأ: يصبح أبيض
white = 0
for f in glob.glob(f"{root}/res/layout*/*.xml"):
    t = ET.parse(f)
    hit = [el for el in t.getroot().iter()
           if el.get(f"{{{A}}}background", "").split("/")[-1] in STYLES
           and el.get(f"{{{A}}}textColor", "") in ("@color/colorBlack", "#ff000000", "@android:color/black")]
    for el in hit:
        put(el, {"textColor": "#ffffffff"})
    if hit:
        t.write(f, encoding="utf-8", xml_declaration=True)
        white += len(hit)
print(f"settings: OK, white text: {white}")

# ---- ملء الشاشة يدير الهاتف أفقياً ثم يرجعه عمودياً ----
turned = []
for cls in ("livetv/LiveTvActivity", "catchup/CatchupDetail"):
    for f in glob.glob(f"{root}/smali*/com/beastmulti/legacystb/{cls}.smali"):
        C = f"Lcom/beastmulti/legacystb/{cls};"
        code = open(f, encoding="utf-8").read()
        m0 = re.search(r"\.method [^\n]*toggleFullScreen\(\)V", code)
        if not m0:
            continue
        end = code.index(".end method", m0.start())
        body, c = re.subn(
            r"( +)return-void",
            lambda m: f"{m[1]}iget-boolean v0, p0, {C}->isFullScreen:Z\n\n"
                      f"{m[1]}invoke-static {{p0, v0}}, {P}->rotate(Landroid/app/Activity;Z)V\n\n{m[0]}",
            code[m0.start():end])
        if c:
            open(f, "w", encoding="utf-8").write(code[:m0.start()] + body + code[end:])
            turned.append(cls.split("/")[-1])
assert turned, "لم يتم العثور على ملء الشاشة"

with open(f"{root}/smali_classes3/com/beastmulti/legacystb/Phone.smali", "a", encoding="utf-8") as f:
    f.write("""
.method public static rotate(Landroid/app/Activity;Z)V
    .locals 1
    if-eqz p1, :portrait
    const/16 v0, 0xb
    goto :apply
    :portrait
    const/16 v0, 0xc
    :apply
    invoke-virtual {p0, v0}, Landroid/app/Activity;->setRequestedOrientation(I)V
    return-void
.end method
""")

# بدون إعادة تشغيل الشاشة (والفيديو) عند التدوير
mt = ET.parse(mp)
for act in mt.getroot().iter("activity"):
    if act.get(f"{{{A}}}name", "").split(".")[-1] in turned:
        put(act, {"configChanges": "keyboard|keyboardHidden|orientation|screenLayout|screenSize|smallestScreenSize"})
mt.write(mp, encoding="utf-8", xml_declaration=True)
print(f"fullscreen rotation: {turned}")

# ---- تنسيق الصورة: فيديو فوق، أزرار في الزاوية، وصفوف بنفسجية ----
DARK = "#ff0b0912"
open(f"{root}/res/drawable/odey_tile.xml", "w", encoding="utf-8").write(
    f'<shape xmlns:android="{A}"><solid android:color="#ff4a12c8"/><corners android:radius="11dp"/></shape>')

t = ET.parse(f"{root}/res/layout-port/activity_live_tv_new.xml")
bg = find(t, "img_bg")
bg.attrib.pop(f"{{{A}}}src", None)
put(bg, {"background": DARK})
box(find(t, "view_player"), "0dp", "0dp", DimensionRatio="16:9", Top_toTopOf="parent", **FULL)
top = find(t, "view_top")                       # رجوع وبحث وساعة فوق الفيديو
box(top, "0dp", "wrap_content", Top_toTopOf="parent", **FULL)
put(top, {"elevation": "6dp", "background": "#66000000"})
put(find(t, "lbl_title"), {"visibility": "invisible"})
box(find(t, "view_epg_times"), "0dp", "@dimen/_44sdp", Bottom_toBottomOf="parent", **FULL)
box(find(t, "view_recy"), "0dp", "0dp", Top_toBottomOf="@id/view_player",
    Bottom_toTopOf="@id/view_epg_times", **FULL)
save(t, "activity_live_tv_new")

def row(t):
    c = t.getroot()
    put(c, {"layoutDirection": "rtl", "layout_marginTop": "5dp"},
        {"cardBackgroundColor": "#ff171522", "cardCornerRadius": "12dp", "strokeWidth": "0dp"})
    put(c[0], {"padding": "7dp"})
    put(find(t, "img_play"), {"background": "@drawable/odey_tile", "padding": "8dp", "tint": "#ffffffff"})
    put(find(t, "img_play_icon"), {"visibility": "visible", "tint": "#ffffffff"})
edit("item_category", row)

# الزران الرابع والخامس (الإعدادات وو) في الزاوية العلوية للرئيسية
t = ET.parse(f"{root}/res/layout-port/activity_home_new.xml")
corner = ET.Element("LinearLayout")
box(corner, "wrap_content", "wrap_content", Top_toTopOf="parent", End_toEndOf="parent")
put(corner, {"orientation": "horizontal", "elevation": "6dp",
             "layout_marginTop": "@dimen/_8sdp", "layout_marginEnd": "@dimen/_8sdp"})
r = t.getroot()
r.insert(len(r) - 1, corner)
for i in (4, 5):
    item = find(t, f"lnr_{i}")
    parent_of(t, item).remove(item)
    corner.append(item)
    put(item, {"orientation": "vertical", "gravity": "center", "layout_width": "@dimen/_48sdp",
               "layout_height": "wrap_content", "layout_marginBottom": "0dp"})
    put(find(t, f"menu_{i}"), {"layout_width": "@dimen/_28sdp", "layout_height": "@dimen/_28sdp"})
    put(find(t, f"menu_lbl_{i}"), {"layout_marginStart": "0dp", "textSize": "@dimen/_8ssp",
                                   "layout_gravity": "center"})
save(t, "activity_home_new")

# ---- ملء الشاشة حتى منطقة الكاميرا (النوتش) ----
names = {el.get(f"{{{A}}}theme", "").split("/")[-1]
         for el in ET.parse(mp).getroot().iter() if el.get(f"{{{A}}}theme", "").startswith("@style/")}
ITEMS = {"android:windowFullscreen": "true", "android:windowLayoutInDisplayCutoutMode": "shortEdges"}
base = {s.get("name"): s for s in ET.parse(f"{root}/res/values/styles.xml").getroot().findall("style")}
v28 = f"{root}/res/values-v28/styles.xml"
os.makedirs(os.path.dirname(v28), exist_ok=True)
vt = ET.parse(v28) if os.path.exists(v28) else ET.ElementTree(ET.Element("resources"))
have = {s.get("name") for s in vt.getroot().findall("style")}
for n in sorted(names - have):
    if n in base:
        vt.getroot().append(ET.fromstring(ET.tostring(base[n])))
done = 0
for s in vt.getroot().findall("style"):
    if s.get("name") not in names:
        continue
    for k, v in ITEMS.items():
        item = next((i for i in s.findall("item") if i.get("name") == k), None)
        if item is None:
            item = ET.SubElement(s, "item", {"name": k})
        item.text = v
    done += 1
assert done, "لم يتم العثور على ثيم التطبيق"
vt.write(v28, encoding="utf-8", xml_declaration=True)
print(f"cutout: {done}")

# إنزال أزرار الأعلى حتى لا تغطيها الكاميرا
t = ET.parse(f"{root}/res/layout-port/activity_live_tv_new.xml")
put(find(t, "view_top"), {"paddingTop": "@dimen/_24sdp"})
save(t, "activity_live_tv_new")
t = ET.parse(f"{root}/res/layout-port/activity_home_new.xml")
put(parent_of(t, find(t, "lnr_4")), {"layout_marginTop": "@dimen/_28sdp"})
save(t, "activity_home_new")

# ---- زر البحث عن الباك في الرئيسية ----
S = "Lcom/beastmulti/legacystb/PackSearch;"
t = ET.parse(f"{root}/res/layout-port/activity_home_new.xml")
r = t.getroot()
btn = ET.Element("com.beastmulti.legacystb.PackSearch")
box(btn, "wrap_content", "@dimen/_30sdp", Top_toTopOf="parent", Start_toStartOf="parent")
put(btn, {"text": "🔍 بحث", "textColor": "#ffffffff", "textSize": "@dimen/_12ssp", "gravity": "center",
          "background": "@drawable/odey_tile", "paddingStart": "@dimen/_12sdp", "paddingEnd": "@dimen/_12sdp",
          "layout_marginTop": "@dimen/_32sdp", "layout_marginStart": "@dimen/_10sdp", "elevation": "8dp",
          "clickable": "true", "focusable": "true"})
edt = ET.Element("EditText")
box(edt, "0dp", "@dimen/_36sdp", Top_toTopOf="parent", **FULL)
put(edt, {"tag": "odey_search", "visibility": "gone", "hint": "ابحث عن الباك", "singleLine": "true",
          "imeOptions": "actionSearch", "textColor": "#ffffffff", "textColorHint": "#99ffffff",
          "textSize": "@dimen/_13ssp", "background": "#f2171522", "gravity": "center",
          "layout_marginTop": "@dimen/_80sdp", "layout_marginStart": "@dimen/_12sdp",
          "layout_marginEnd": "@dimen/_12sdp", "elevation": "9dp"})
for el in (btn, edt):
    r.insert(len(r) - 1, el)
save(t, "activity_home_new")

def find_id(reg, name):
    return f"""
    const-string v0, "{name}"
    const-string v1, "id"
    invoke-virtual {{v2}}, Landroid/content/Context;->getPackageName()Ljava/lang/String;
    move-result-object v4
    invoke-virtual {{v3, v0, v1, v4}}, Landroid/content/res/Resources;->getIdentifier(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
    move-result {reg}
"""

watcher = f""".class public {S}
.super Landroid/widget/TextView;
.implements Landroid/view/View$OnClickListener;
.implements Landroid/text/TextWatcher;

.field private ready:Z

.method public constructor <init>(Landroid/content/Context;Landroid/util/AttributeSet;)V
    .locals 0
    invoke-direct {{p0, p1, p2}}, Landroid/widget/TextView;-><init>(Landroid/content/Context;Landroid/util/AttributeSet;)V
    invoke-virtual {{p0, p0}}, Landroid/view/View;->setOnClickListener(Landroid/view/View$OnClickListener;)V
    return-void
.end method

.method public onClick(Landroid/view/View;)V
    .locals 4
    invoke-virtual {{p0}}, Landroid/view/View;->getRootView()Landroid/view/View;
    move-result-object v0
    const-string v1, "odey_search"
    invoke-virtual {{v0, v1}}, Landroid/view/View;->findViewWithTag(Ljava/lang/Object;)Landroid/view/View;
    move-result-object v0
    check-cast v0, Landroid/widget/EditText;
    if-eqz v0, :end
    invoke-virtual {{v0}}, Landroid/view/View;->getVisibility()I
    move-result v1
    if-nez v1, :show
    const-string v1, ""
    invoke-virtual {{v0, v1}}, Landroid/widget/EditText;->setText(Ljava/lang/CharSequence;)V
    const/16 v1, 0x8
    invoke-virtual {{v0, v1}}, Landroid/view/View;->setVisibility(I)V
    return-void
    :show
    const/4 v1, 0x0
    invoke-virtual {{v0, v1}}, Landroid/view/View;->setVisibility(I)V
    iget-boolean v1, p0, {S}->ready:Z
    if-nez v1, :focus
    invoke-virtual {{v0, p0}}, Landroid/widget/TextView;->addTextChangedListener(Landroid/text/TextWatcher;)V
    const/4 v1, 0x1
    iput-boolean v1, p0, {S}->ready:Z
    :focus
    invoke-virtual {{v0}}, Landroid/view/View;->requestFocus()Z
    invoke-virtual {{p0}}, Landroid/view/View;->getContext()Landroid/content/Context;
    move-result-object v1
    const-string v2, "input_method"
    invoke-virtual {{v1, v2}}, Landroid/content/Context;->getSystemService(Ljava/lang/String;)Ljava/lang/Object;
    move-result-object v2
    check-cast v2, Landroid/view/inputmethod/InputMethodManager;
    const/4 v3, 0x1
    invoke-virtual {{v2, v0, v3}}, Landroid/view/inputmethod/InputMethodManager;->showSoftInput(Landroid/view/View;I)Z
    :end
    return-void
.end method

.method public beforeTextChanged(Ljava/lang/CharSequence;III)V
    .locals 0
    return-void
.end method

.method public onTextChanged(Ljava/lang/CharSequence;III)V
    .locals 0
    return-void
.end method

.method public afterTextChanged(Landroid/text/Editable;)V
    .locals 12
    invoke-virtual {{p1}}, Ljava/lang/Object;->toString()Ljava/lang/String;
    move-result-object v5
    invoke-virtual {{v5}}, Ljava/lang/String;->trim()Ljava/lang/String;
    move-result-object v5
    invoke-virtual {{v5}}, Ljava/lang/String;->toLowerCase()Ljava/lang/String;
    move-result-object v5
    invoke-virtual {{p0}}, Landroid/view/View;->getContext()Landroid/content/Context;
    move-result-object v2
    invoke-virtual {{v2}}, Landroid/content/Context;->getResources()Landroid/content/res/Resources;
    move-result-object v3
""" + find_id("v6", "menuRecyclerview") + find_id("v7", "title") + """
    invoke-virtual {p0}, Landroid/view/View;->getRootView()Landroid/view/View;
    move-result-object v0
    invoke-virtual {v0, v6}, Landroid/view/View;->findViewById(I)Landroid/view/View;
    move-result-object v6
    check-cast v6, Landroid/view/ViewGroup;
    if-eqz v6, :end
    const/4 v8, 0x0
    :loop
    invoke-virtual {v6}, Landroid/view/ViewGroup;->getChildCount()I
    move-result v0
    if-ge v8, v0, :end
    invoke-virtual {v6, v8}, Landroid/view/ViewGroup;->getChildAt(I)Landroid/view/View;
    move-result-object v9
    invoke-virtual {v9, v7}, Landroid/view/View;->findViewById(I)Landroid/view/View;
    move-result-object v0
    if-eqz v0, :next
    check-cast v0, Landroid/widget/TextView;
    invoke-virtual {v0}, Landroid/widget/TextView;->getText()Ljava/lang/CharSequence;
    move-result-object v0
    invoke-virtual {v0}, Ljava/lang/Object;->toString()Ljava/lang/String;
    move-result-object v0
    invoke-virtual {v0}, Ljava/lang/String;->toLowerCase()Ljava/lang/String;
    move-result-object v0
    invoke-virtual {v0, v5}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z
    move-result v0
    const/4 v1, -0x2
    const/4 v10, 0x0
    if-nez v0, :apply
    const/4 v1, 0x0
    const/16 v10, 0x8
    :apply
    invoke-virtual {v9, v10}, Landroid/view/View;->setVisibility(I)V
    invoke-virtual {v9}, Landroid/view/View;->getLayoutParams()Landroid/view/ViewGroup$LayoutParams;
    move-result-object v11
    check-cast v11, Landroid/view/ViewGroup$MarginLayoutParams;
    iput v1, v11, Landroid/view/ViewGroup$LayoutParams;->height:I
    const/4 v4, 0x0
    if-eqz v0, :margin
    const/16 v4, 0xc
    :margin
    iput v4, v11, Landroid/view/ViewGroup$MarginLayoutParams;->topMargin:I
    invoke-virtual {v9, v11}, Landroid/view/View;->setLayoutParams(Landroid/view/ViewGroup$LayoutParams;)V
    :next
    add-int/lit8 v8, v8, 0x1
    goto :loop
    :end
    return-void
.end method
"""
dex3 = f"{root}/smali_classes3/com/beastmulti/legacystb"
os.makedirs(dex3, exist_ok=True)
with open(f"{dex3}/PackSearch.smali", "w", encoding="utf-8") as f:
    f.write(watcher)

# ---- ترتيب الرئيسية: شريط علوي، شعار، بحث، قائمة، ثم ثلاثة أقسام في صف ----
open(f"{root}/res/drawable/odey_chip.xml", "w", encoding="utf-8").write(
    f'<shape xmlns:android="{A}"><solid android:color="#e6171522"/><corners android:radius="14dp"/></shape>')
t = ET.parse(f"{root}/res/layout-port/activity_home_new.xml")
r = t.getroot()
btn = next(e for e in r if e.tag.endswith("PackSearch"))
edt = next(e for e in r if e.get(f"{{{A}}}tag") == "odey_search")
corner = parent_of(t, find(t, "lnr_4"))
bar = ET.Element("LinearLayout", {f"{{{A}}}id": "@+id/odey_bar"})
box(bar, "0dp", "@dimen/_40sdp", Top_toTopOf="parent", **FULL)
put(bar, {"orientation": "horizontal", "gravity": "center_vertical", "layout_marginTop": "@dimen/_28sdp",
          "layout_marginStart": "@dimen/_12sdp", "layout_marginEnd": "@dimen/_12sdp"})
r.remove(btn)
r.insert(len(r) - 1, bar)
box(btn, "wrap_content", "match_parent")
put(btn, {"background": "@drawable/odey_tile", "layout_marginTop": "0dp", "layout_marginStart": "0dp",
          "elevation": "0dp", "paddingStart": "@dimen/_16sdp", "paddingEnd": "@dimen/_16sdp"})
bar.append(btn)
ET.SubElement(bar, "View", {f"{{{A}}}layout_width": "0dp", f"{{{A}}}layout_height": "1dp",
                            f"{{{A}}}layout_weight": "1"})
for i in (4, 5):
    item = find(t, f"lnr_{i}")
    corner.remove(item)
    bar.append(item)
    put(item, {"layout_width": "@dimen/_50sdp", "layout_height": "match_parent", "gravity": "center",
               "background": "@drawable/odey_chip", "layout_marginStart": "@dimen/_6sdp",
               "layout_marginEnd": "0dp"})
    put(find(t, f"menu_{i}"), {"layout_width": "@dimen/_20sdp", "layout_height": "@dimen/_20sdp"})
r.remove(corner)
# الساعة في وسط الشريط العلوي حتى لا تغطي الأزرار، والتاريخ مخفي
box(find(t, "view_c_time"), "wrap_content", "wrap_content", Top_toTopOf="@id/odey_bar",
    Bottom_toBottomOf="@id/odey_bar", **FULL)
put(find(t, "view_c_time"), {"layout_margin": "0dp"})
put(find(t, "lbl_current_day"), {"layout_width": "0dp", "layout_height": "0dp"})

box(find(t, "img_app_logo"), "0dp", "@dimen/_60sdp", Top_toBottomOf="@id/odey_bar", **FULL)
put(find(t, "img_app_logo"), {"layout_marginTop": "@dimen/_8sdp", "scaleType": "fitCenter"})
edt.set(f"{{{A}}}id", "@+id/odey_query")
box(edt, "0dp", "@dimen/_36sdp", Top_toBottomOf="@id/img_app_logo", **FULL)
put(edt, {"layout_marginTop": "@dimen/_6sdp", "background": "@drawable/odey_chip", "elevation": "0dp"})
rec = parent_of(t, parent_of(t, find(t, "menuRecyclerview")))
box(rec, "0dp", "0dp", Top_toBottomOf="@id/odey_query", Bottom_toTopOf="@id/view_button", **FULL)

row = parent_of(t, find(t, "lnr_1"))
put(row, {"orientation": "horizontal", "paddingStart": "@dimen/_8sdp", "paddingEnd": "@dimen/_8sdp"})
for i in (1, 2, 3):
    put(find(t, f"lnr_{i}"), {"orientation": "vertical", "gravity": "center", "layout_width": "0dp",
        "layout_weight": "1", "layout_height": "@dimen/_58sdp", "background": "@drawable/odey_chip",
        "layout_marginStart": "@dimen/_4sdp", "layout_marginEnd": "@dimen/_4sdp",
        "layout_marginBottom": "0dp"})
    put(find(t, f"menu_{i}"), {"layout_width": "@dimen/_28sdp", "layout_height": "@dimen/_28sdp"})
    put(find(t, f"menu_lbl_{i}"), {"layout_marginStart": "0dp", "layout_gravity": "center",
                                   "textSize": "@dimen/_10ssp"})
save(t, "activity_home_new")

# ---- الإعدادات: أيقونة ترس صغيرة بدون نص ----
open(f"{root}/res/drawable/odey_gear.xml", "w", encoding="utf-8").write(
    f'<vector xmlns:android="{A}" android:width="24dp" android:height="24dp" '
    'android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#ffffffff" android:pathData="'
    'M19.14,12.94c0.04,-0.3 0.06,-0.61 0.06,-0.94s-0.02,-0.64 -0.07,-0.94l2.03,-1.58c0.18,-0.14 0.23,-0.41 '
    '0.12,-0.61l-1.92,-3.32c-0.12,-0.22 -0.37,-0.29 -0.59,-0.22l-2.39,0.96c-0.5,-0.38 -1.03,-0.7 -1.62,-0.94'
    'L14.4,2.81C14.36,2.57 14.16,2.4 13.92,2.4h-3.84c-0.24,0 -0.43,0.17 -0.47,0.41L9.25,5.35C8.66,5.59 8.12,5.92 '
    '7.63,6.29L5.24,5.33c-0.22,-0.08 -0.47,0 -0.59,0.22L2.74,8.87C2.62,9.08 2.66,9.34 2.86,9.48l2.03,1.58'
    'C4.84,11.36 4.8,11.69 4.8,12s0.02,0.64 0.07,0.94l-2.03,1.58c-0.18,0.14 -0.23,0.41 -0.12,0.61l1.92,3.32'
    'c0.12,0.22 0.37,0.29 0.59,0.22l2.39,-0.96c0.5,0.38 1.03,0.7 1.62,0.94l0.36,2.54c0.05,0.24 0.24,0.41 '
    '0.48,0.41h3.84c0.24,0 0.44,-0.17 0.47,-0.41l0.36,-2.54c0.59,-0.24 1.13,-0.56 1.62,-0.94l2.39,0.96'
    'c0.22,0.08 0.47,0 0.59,-0.22l1.92,-3.32c0.12,-0.22 0.07,-0.47 -0.12,-0.61L19.14,12.94zM12,15.6'
    'c-1.98,0 -3.6,-1.62 -3.6,-3.6s1.62,-3.6 3.6,-3.6s3.6,1.62 3.6,3.6S13.98,15.6 12,15.6z"/></vector>')
t = ET.parse(f"{root}/res/layout-port/activity_home_new.xml")
put(find(t, "lnr_5"), {"layout_width": "@dimen/_34sdp"})
# foreground يبقى ظاهراً حتى لو غيّر التطبيق صورة الزر من الكود
put(find(t, "menu_5"), {"layout_width": "@dimen/_22sdp", "layout_height": "@dimen/_22sdp",
                        "imageAlpha": "0", "foreground": "@drawable/odey_gear"})
put(find(t, "menu_lbl_5"), {"layout_width": "0dp", "layout_height": "0dp"})
save(t, "activity_home_new")

# ---- حذف دليل البرامج (الزر الرابع) ----
t = ET.parse(f"{root}/res/layout-port/activity_home_new.xml")
put(find(t, "lnr_4"), {"visibility": "gone"})
save(t, "activity_home_new")

# ---- زر جانبي: فتح القناة في مشغل من الهاتف ----
t = ET.parse(f"{root}/res/layout-port/activity_live_tv_new.xml")
put(ET.SubElement(find(t, "view_player"), "com.beastmulti.legacystb.ExtPlayer"), {
    "layout_width": "@dimen/_34sdp", "layout_height": "@dimen/_34sdp", "layout_gravity": "end|center_vertical",
    "layout_marginEnd": "@dimen/_6sdp", "text": "⧉", "textSize": "@dimen/_16ssp", "textColor": "#ffffffff",
    "gravity": "center", "background": "@drawable/odey_tile", "contentDescription": "اختيار المشغل",
    "clickable": "true", "focusable": "true", "elevation": "8dp"})
save(t, "activity_live_tv_new")

with open(f"{root}/smali_classes3/com/beastmulti/legacystb/ExtPlayer.smali", "w", encoding="utf-8") as f:
    f.write("""
.class public Lcom/beastmulti/legacystb/ExtPlayer;
.super Landroid/widget/TextView;
.implements Landroid/view/View$OnClickListener;

.method public constructor <init>(Landroid/content/Context;Landroid/util/AttributeSet;)V
    .locals 0
    invoke-direct {p0, p1, p2}, Landroid/widget/TextView;-><init>(Landroid/content/Context;Landroid/util/AttributeSet;)V
    invoke-virtual {p0, p0}, Landroid/view/View;->setOnClickListener(Landroid/view/View$OnClickListener;)V
    return-void
.end method

.method public onClick(Landroid/view/View;)V
    .locals 5
    invoke-virtual {p0}, Landroid/view/View;->getContext()Landroid/content/Context;
    move-result-object v0
    :try_start
    invoke-virtual {v0}, Ljava/lang/Object;->getClass()Ljava/lang/Class;
    move-result-object v1
    const-string v2, "contentUri"
    invoke-virtual {v1, v2}, Ljava/lang/Class;->getDeclaredField(Ljava/lang/String;)Ljava/lang/reflect/Field;
    move-result-object v1
    const/4 v2, 0x1
    invoke-virtual {v1, v2}, Ljava/lang/reflect/Field;->setAccessible(Z)V
    invoke-virtual {v1, v0}, Ljava/lang/reflect/Field;->get(Ljava/lang/Object;)Ljava/lang/Object;
    move-result-object v1
    if-eqz v1, :done
    invoke-virtual {v1}, Ljava/lang/Object;->toString()Ljava/lang/String;
    move-result-object v1
    invoke-virtual {v1}, Ljava/lang/String;->length()I
    move-result v2
    if-eqz v2, :done
    invoke-static {v1}, Landroid/net/Uri;->parse(Ljava/lang/String;)Landroid/net/Uri;
    move-result-object v1
    new-instance v2, Landroid/content/Intent;
    const-string v3, "android.intent.action.VIEW"
    invoke-direct {v2, v3}, Landroid/content/Intent;-><init>(Ljava/lang/String;)V
    const-string v3, "video/*"
    invoke-virtual {v2, v1, v3}, Landroid/content/Intent;->setDataAndType(Landroid/net/Uri;Ljava/lang/String;)Landroid/content/Intent;
    const-string v3, "اختر المشغل"
    invoke-static {v2, v3}, Landroid/content/Intent;->createChooser(Landroid/content/Intent;Ljava/lang/CharSequence;)Landroid/content/Intent;
    move-result-object v2
    invoke-virtual {v0, v2}, Landroid/content/Context;->startActivity(Landroid/content/Intent;)V
    :try_end
    .catch Ljava/lang/Exception; {:try_start .. :try_end} :done
    :done
    return-void
.end method
""")

print("phone layout: OK")
