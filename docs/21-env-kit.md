STATUS: A ready (Ground: dunes/camp_earth/cave_stone/street/temple_paving/nile_bank؛ Kit: A-F كلها موجودة، الجودة متفاوتة)

# 21 — مكتبة البيئة (Kit + Ground)

## القواعد البصرية المطبّقة
- لا نسيج صورة. التفاصيل من الهندسة ولون الرؤوس/الوجوه فقط.
- ألوان الأساس مأخوذة من درجات palette_noon (الأدوار 4–12 و17–21): الوجه العلوي المضاء يقع عليها، والوجه الأمامي/الظل ينزل درجة. الإضاءة المُعايَرة في `kit_lab.gd` (sun 0.2 + ambient 0.38، الظل opacity 1) تعطي سطحاً علوياً ≈ درجة اللوحة وظلاً ≈ الدرجة التي تحتها.
- الكثبان: تظليل ناعم (normals صريحة لكل رأس)، لون متصل بين درجات الرمل (أدوار 6–8 غالباً)، جانب الكثيب المحجوب عن الريح أغمق بهدوء، خيط ضوء خفيف على القمة، الدروب والبسط المسطّحة أهدأ وأغمق قليلاً، تموجات ريح كشرائط رفيعة بتباين منخفض، حصى وأعشاب وآثار حوافر (`prints="hoof"`) أو أقدام.
- الأرضيات المرصوفة (`cave_stone`, `street`, `temple_paving`): بلاطات هندسية فعلية بميل وغوص طفيف، حافة أمامية، قاعدة فواصل، شقوق، فجوات متجمعة.
- ≥40% فراغ: الدعائم لا تملأ، والمستدعي يوزعها.
- اتجاه القطعة: الواجهة نحو +z عند yaw=0.

## API
`Ground.new(cfg).build(parent) -> StaticBody3D` ، `ground.height(x,z)`. مفاتيح cfg: origin, size, cell, style, seed, amp, flats[{center,radius,y}], paths[PackedVector2Array]، اختياري: wind, wavelength, prints("hoof"|"foot"|"none"), path_w, detail. التصادم: ConcavePolygonShape3D؛ الشبكة مقطّعة 10×10 خلية.

كل دوال Kit static: `Kit.NAME(lp: LowPoly, p: Vector3, yaw := 0.0, s := 1.0, seed := 0, ...)`.
A: goat_tent, fire_pit(…, lit:=true), stone_well, trough, dry_stone_wall(lp,a,b,h:=0.9,seed:=0), palm_rib_fence(lp,a,b,h:=1.2,seed:=0), acacia, shrub, rock_cluster(…, size:="m"), cliff_outcrop(…, crack:=true), date_palm, spring_pool(…, rx:=2.2, rz:=1.6), saddle_bags, water_jar, sheep_mesh(lp,p,yaw,s,stubborn:=false,seed:=0), dog, person(lp,p,yaw,s,look:={robe,head,beard,height,staff,skin,trim}).
B: broken_column(…,h:=1.9), father_statue(seed%3 = الزي), brazier(…,lit:=true), chest_on_plinth, rubble_pile, glyph_wall(lp,a,b,h:=2.6,seed:=0), stairs(…,steps,w,rise,run).
C: mudbrick_house(lp,p,yaw,w,d,floors,seed), stall(…,awning:Color), crates_baskets, hanging_lamp(p = نقطة التثبيت بالجدار)، carpet_roll, mashrabiya(…,w,h), antique_shop_shelves.
D: quay_edge(lp,a,b,h:=0.7,seed:=0), bollard, felucca(…,sail:=true), marble_column(…,h), fountain, palace_arch.
E: papyrus_column, pylon, obelisk, sphinx_small, temple_wall(lp,a,b,h:=3.2,seed:=0).
F: nubian_house(…,dome:=false), nile_edge(lp,a,b,seed:=0), small_boat.
تعديلات LowPoly (متوافقة للخلف): push/pop (تحويل محلي)، tri، quad، loft(rings,cols,close,inner)، lathe(pos,profile,seg,cols,squash,cap,phase).

## الصور
![قديم/جديد](img/21-kit-old-vs-new.png)
![المخيم](img/21-kit-camp.png)
![المغارة](img/21-kit-cave.png)
![القاهرة](img/21-kit-cairo.png)

## سجل النقد
- v1: ألوان الأساس عشوائية فخرجت نقط تنقيط (dither) في كل مكان، وظلال الرمل اختارتها اللوحة خضراء (دور 21). العلاج: معايرة الإضاءة بالقياس وربط الألوان بدرجات اللوحة.
- v1 كثبان: مثلثات مسطحة بقفزات قيمة كبيرة (زجاج مكسور) — رفضها المصمم. v2: تظليل ناعم بألوان رؤوس متصلة، حصر الأدوار 6–8، دروب وبسط هادئة، حذف بقع الخدش الخضراء.
- الخيمة v1 كانت ستارة مسطحة، ثم سقف داكن (أدوار 1–3) بسنام وأعمدة وحبال؛ تُقرأ أفضل مع yaw≈-0.5 (ترى الجانب).
- بئر: سقف المكبّ كبير حجب الفوهة، صُغّر.
- مرصوف: يشبه جدار طوب (انظر نقاط الضعف).

## الأداء (مثلثات)
camp_ground 11.5k (70×46 م، cell 0.9)؛ camp_props 21.3k (خيمتان، نار، بئر، معلف، سياج، 6 خراف، كلب، شخصان، أشجار، صخور، جرف، نبع، 3 نخلات) — الإجمالي ≈ 33k.
خيمة 700، نار 600، بئر 830، حائط حجر (5م) 820، سياج (5م) 690، سنط 690، نخلة 1.3k، جرف 1.2k، خروف 320، كلب 320، شخص 330–430، تمثال 400، بيت 830–1.0k، كشك 570، رفوف 1.2k، فلوكة 280، عمود رخام 510، بيلون 890، نوبي 480.

## نقاط الضعف المعروفة
- الأرضيات المرصوفة (cave_stone/street) تقرأ كجدار طوب منتظم؛ تحتاج بلاطات غير منتظمة (Voronoi) وتنويع أحجام.
- الكثبان هادئة جداً بعد التنعيم: التموجات خافتة، وتحتاج تحكماً في التباين من المصمم.
- cave_stone لم يُراجع بلوحة المغارة وإضاءة شعلة حقيقية؛ ألوانه من لوحة المغارة لكنها غير مقاسة.
- الأخضر (نخيل، سياج) يتحول لزيتوني بسبب دورين فقط للنبات في اللوحة.
- فلوكة، أبو الهول، بيلون، قوس القصر، المسلة: لم تُنقد بصرياً بعد جولة واحدة (أُنشئت، تعمل، قراءتها متوسطة).
- الأضواء والمياه تُضاف من المستدعي (نار، فوانيس، نبع، نافورة).
