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
with open(os.path.join(os.path.dirname(os.path.dirname(home)), "Phone.smali"), "w", encoding="utf-8") as f:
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

with open(os.path.join(os.path.dirname(os.path.dirname(home)), "Phone.smali"), "a", encoding="utf-8") as f:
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

print("phone layout: OK")
