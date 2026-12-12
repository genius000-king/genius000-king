// تحويل الصورة ثلاثية الأبعاد إلى بكسل آرت «من الكاميرا نفسها» (طريقة t3ssel8r):
// المشهد يُرسم بدقة منخفضة بكاميرا متعامدة، ثم هذا المرور يقرأ عمق كل بكسل وجيرانه:
//  - حافة عمق (هذا البكسل أقرب من جاره بفرق مفاجئ) = حدّ داكن بعرض بكسل واحد بلون الجسم نفسه أغمق
//  - حافة بارزة (البكسل أقرب مما يتوقعه جاراه على الجهتين) = خط فاتح يُبرز الكتل كما يرسمها الرسام
// المزج بالضرب يحفظ لون كل جسم كما هو.
// لا قشرة سوداء منفوخة حول المجسم (كانت تأكل التفاصيل وتضخم الوجه).
shader_type spatial;
render_mode unshaded, fog_disabled, depth_test_disabled, depth_draw_never, cull_disabled, shadows_disabled, blend_mul;

uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;
uniform float edge_thr = 0.12;      // متر: فرق عمق يُعد حافة
uniform float crease_thr = 0.012;   // متر: بروز يُعد حافة بارزة
uniform float outline_k = 0.32;     // لون الحد = لون الجسم × هذا
uniform float crease_k = 1.32;      // لون الحافة البارزة = لون الجسم × هذا

void vertex() {
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
}

float vz(vec2 uv, mat4 invp) {
	float d = texture(depth_tex, uv).r;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec4 v = invp * vec4(uv * 2.0 - 1.0, d * 2.0 - 1.0, 1.0);
#else
	vec4 v = invp * vec4(uv * 2.0 - 1.0, d, 1.0);
#endif
	return v.z / v.w;  // سالب أمام الكاميرا: الأكبر = الأقرب
}

void fragment() {
	vec2 px = 1.0 / VIEWPORT_SIZE;
	float c = vz(SCREEN_UV, INV_PROJECTION_MATRIX);
	float l = vz(SCREEN_UV - vec2(px.x, 0.0), INV_PROJECTION_MATRIX);
	float r = vz(SCREEN_UV + vec2(px.x, 0.0), INV_PROJECTION_MATRIX);
	float u = vz(SCREEN_UV - vec2(0.0, px.y), INV_PROJECTION_MATRIX);
	float d = vz(SCREEN_UV + vec2(0.0, px.y), INV_PROJECTION_MATRIX);
	// حافة: أنا أقرب من جاري بقفزة لا يفسرها ميل السطح (الميل = الفرق مع الجار المقابل)
	float e = 0.0;
	e = max(e, step(max(edge_thr, 4.0 * abs(r - c)), c - l));
	e = max(e, step(max(edge_thr, 4.0 * abs(l - c)), c - r));
	e = max(e, step(max(edge_thr, 4.0 * abs(d - c)), c - u));
	e = max(e, step(max(edge_thr, 4.0 * abs(u - c)), c - d));
	// بروز: أنا أقرب من متوسط جاريّ المتقابلين (سطح محدّب نحو الكاميرا)، وليست حافة
	float conv = max(c - 0.5 * (l + r), c - 0.5 * (u + d));
	float k = conv > crease_thr && conv < edge_thr ? 1.0 : 0.0;
	// السماء/الخلفية البعيدة لا حدود لها
	if (c < -900.0) { e = 0.0; k = 0.0; }
	// مزج بالضرب: لا نقرأ لون الشاشة أصلاً (يختلف بين المحركات)، فقط نغمّق الحد أو نفتّح البروز
	ALBEDO = vec3(e > 0.5 ? outline_k : (k > 0.5 ? crease_k : 1.0));
}
