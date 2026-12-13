class_name Throwable
extends Node3D
## شيء يُحمل ويُرمى ويُمسك: جرّة فخار (تنكسر إذا سقطت) أو تمثال ذهبي صغير (لا ينكسر لكن يرنّ).
## الطيران حساب يدوي (قذيفة): نعرف مسبقاً أين سيسقط، فنرسم مكانه على الأرض للاعب.

enum State { REST, CARRIED, FLYING, LOST }

const GRAV := 14.0
var kind := "jar"
var fragile := true
var state := State.REST
var vel := Vector3.ZERO
var thrower: Node3D = null
var flight_t := 0.0
var land_point := Vector3.ZERO
var home := Vector3.ZERO
var spin := Vector3.ZERO


func setup(kind_: String) -> void:
	kind = kind_
	fragile = kind == "jar" or kind == "pot"
	if kind == "jar":
		_part(_cyl(0.16, 0.13, 0.26), Vector3(0, 0.13, 0), Color("a0532c"))
		_part(_cyl(0.13, 0.16, 0.1), Vector3(0, 0.31, 0), Color("8a4424"))
		_part(_cyl(0.07, 0.09, 0.08), Vector3(0, 0.4, 0), Color("a0532c"))
		_part(_cyl(0.165, 0.165, 0.03), Vector3(0, 0.2, 0), Color("e0c08a"))  # خط زخرفي
	elif kind == "pot":  # جرة مختومة بالطين: كسرها هو المقصود (أحياناً فيها جعران ذهبي)
		_part(_cyl(0.2, 0.15, 0.34), Vector3(0, 0.17, 0), Color("b5703f"))
		_part(_cyl(0.15, 0.2, 0.12), Vector3(0, 0.4, 0), Color("9a5a30"))
		_part(_cyl(0.11, 0.11, 0.06), Vector3(0, 0.49, 0), Color("6e5a46"))  # ختم الطين
		_part(_cyl(0.205, 0.205, 0.03), Vector3(0, 0.26, 0), Color("3a2a5a"))  # خط لازوردي
	elif kind == "crate":  # صندوق خشب صغير (لا ينكسر)
		_part(_box(Vector3(0.42, 0.3, 0.32)), Vector3(0, 0.15, 0), Color("8a5a32"))
		_part(_box(Vector3(0.44, 0.05, 0.34)), Vector3(0, 0.27, 0), Color("6a4227"))
		_part(_box(Vector3(0.05, 0.31, 0.33)), Vector3(0, 0.15, 0), Color("b8803e"))
	elif kind == "lamp":  # فانوس نحاس
		_part(_cyl(0.1, 0.12, 0.26), Vector3(0, 0.13, 0), Color("b8803e"))
		_part(_sphere(0.07), Vector3(0, 0.15, 0), Color("f3c141"), 1.5)
	else:  # تمثال فرقد الذهبي الصغير
		var gold := Color("e0a93a")
		_part(_box(Vector3(0.16, 0.05, 0.12)), Vector3(0, 0.025, 0), Color("8a6a2a"))
		_part(_box(Vector3(0.1, 0.2, 0.08)), Vector3(0, 0.15, 0), gold, 0.35)
		_part(_sphere(0.055), Vector3(0, 0.3, 0), gold, 0.35)
		_part(_box(Vector3(0.12, 0.05, 0.03)), Vector3(0, 0.33, -0.01), Color("3a5a8a"), 0.2)  # غطاء رأس


func _cyl(r1: float, r2: float, h: float) -> Mesh:
	var m := CylinderMesh.new()
	m.bottom_radius = r1
	m.top_radius = r2
	m.height = h
	m.radial_segments = 8
	m.rings = 1
	return m


func _box(s: Vector3) -> Mesh:
	var m := BoxMesh.new()
	m.size = s
	return m


func _sphere(r: float) -> Mesh:
	var m := SphereMesh.new()
	m.radius = r
	m.height = r * 2
	m.radial_segments = 8
	m.rings = 4
	return m


func _part(mesh: Mesh, at: Vector3, c: Color, glow := 0.0) -> void:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	var mat := StandardMaterial3D.new()
	mat.albedo_color = c
	mat.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
	mat.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
	if glow > 0.0:
		mat.emission_enabled = true
		mat.emission = c
		mat.emission_energy_multiplier = glow
	var ol := ShaderMaterial.new()
	ol.shader = Shader.new()
	ol.shader.code = Brother.OUTLINE_SHADER.replace("0.022", "0.012")
	mat.next_pass = ol
	mi.material_override = mat
	mi.position = at
	add_child(mi)


## سرعة الإطلاق كي يصل إلى `to` بعد `t` ثانية بالضبط.
static func launch_velocity(from: Vector3, to: Vector3, t: float) -> Vector3:
	var v := (to - from) / t
	v.y += 0.5 * GRAV * t
	return v
