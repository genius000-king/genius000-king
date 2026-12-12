shader_type canvas_item;
// يُطبَّق على SubViewportContainer: الصورة ثلاثية الأبعاد (320x180) تتحول إلى لوحة ألوان محدودة
// مأخوذة من صورة المغارة، مع تنقيط Bayer 4x4 لكل بكسل منطقي، فتصير الظلال درجات منقطة
// كما في البكسل آرت المرسوم يدوياً. الواجهة فوقها لا تتأثر.
uniform sampler2D palette : filter_nearest;
uniform int pal_n = 22;
uniform vec2 low_res = vec2(320.0, 180.0);
uniform float dither = 0.05;
uniform float lift = 1.0;
uniform bool enabled = true;

const float BAYER[16] = float[](0.0, 8.0, 2.0, 10.0, 12.0, 4.0, 14.0, 6.0, 3.0, 11.0, 1.0, 9.0, 15.0, 7.0, 13.0, 5.0);

void fragment() {
	vec2 px = floor(UV * low_res);
	vec3 c = texture(TEXTURE, (px + 0.5) / low_res).rgb * lift;
	if (enabled) {
		int bi = int(mod(px.x, 4.0)) + int(mod(px.y, 4.0)) * 4;
		c += (BAYER[bi] / 16.0 - 0.5) * dither;
		vec3 best = vec3(0.0);
		float bd = 1e9;
		for (int i = 0; i < pal_n; i++) {
			vec3 p = texture(palette, vec2((float(i) + 0.5) / float(pal_n), 0.5)).rgb;
			vec3 d = c - p;
			// المسافة تعطي الإضاءة وزناً أكبر من اللون، فتبقى الأشكال مقروءة
			float dl = dot(d, vec3(0.30, 0.59, 0.11));
			float dd = dl * dl * 4.0 + dot(d, d) * 0.6;
			if (dd < bd) { bd = dd; best = p; }
		}
		c = best;
	}
	COLOR = vec4(c, 1.0);
}
