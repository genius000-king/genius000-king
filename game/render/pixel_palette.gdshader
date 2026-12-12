shader_type canvas_item;
// مرور اللوحة بدقة 320×180 نفسها (لا بدقة الشاشة): كل بكسل منطقي يتحول إلى أقرب لون
// في لوحة الوقت الحالي مع تنقيط Bayer 4x4. لوحتان بنفس ترتيب الأدوار تُمزجان خانةً بخانة
// (pal_t) فينتقل الجو من المغارة إلى الفجر بلا قفزة. الواجهة فوقها لا تتأثر.
uniform sampler2D pal_a : filter_nearest;
uniform sampler2D pal_b : filter_nearest;
uniform float pal_t = 0.0;
uniform float dither = 0.05;
uniform float lift = 1.0;   // تكيّف العين عند الخروج من الظلمة: >1 ثم يهبط إلى 1
uniform bool enabled = true;

const float BAYER[16] = float[](0.0, 8.0, 2.0, 10.0, 12.0, 4.0, 14.0, 6.0, 3.0, 11.0, 1.0, 9.0, 15.0, 7.0, 13.0, 5.0);

void fragment() {
	vec3 c = texture(TEXTURE, UV).rgb * lift;
	if (enabled) {
		ivec2 q = ivec2(mod(FRAGCOORD.xy, 4.0));
		c += (BAYER[q.x + q.y * 4] / 16.0 - 0.5) * dither;
		vec3 best = vec3(0.0);
		float bd = 1e9;
		for (int i = 0; i < 22; i++) {
			vec3 p = mix(texelFetch(pal_a, ivec2(i, 0), 0).rgb, texelFetch(pal_b, ivec2(i, 0), 0).rgb, pal_t);
			vec3 d = c - p;
			// الإضاءة لها وزن أكبر من الصبغة: الأشكال تبقى مقروءة
			float dl = dot(d, vec3(0.30, 0.59, 0.11));
			float dd = dl * dl * 4.0 + dot(d, d) * 0.6;
			if (dd < bd) { bd = dd; best = p; }
		}
		c = best;
	}
	COLOR = vec4(c, 1.0);
}
