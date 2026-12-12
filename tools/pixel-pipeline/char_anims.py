"""حركات الشخصية المولّدة بالمعادلات (مشترَكة بين build_char.py و build_char_ref.py).
المحاور: في الأطراف الدوران السالب حول X = للأمام، والدوران حول Z في الذراع = فتحها للجانب.
"""
import math

import bpy


def add_actions(rig, H):
    FPS = 24
    bpy.context.scene.render.fps = FPS
    pb = rig.pose.bones
    for p in pb:
        p.rotation_mode = "XYZ"
    R = math.radians


    def clear():
        for p in pb:
            p.rotation_euler = (0, 0, 0)
            p.location = (0, 0, 0)


    def key_all(f):
        for p in pb:
            p.keyframe_insert("rotation_euler", frame=f)
        pb["hips"].keyframe_insert("location", frame=f)


    def make_action(name, frames, pose_fn, cyclic=True):
        act = bpy.data.actions.new(name)
        rig.animation_data_create()
        rig.animation_data.action = act
        for f in range(frames + 1):
            clear()
            u = f / frames
            pose_fn(u * 2 * math.pi if cyclic else u)
            key_all(f)
        track = rig.animation_data.nla_tracks.new()
        track.name = name
        st = track.strips.new(name, 1, act)
        st.name = name
        rig.animation_data.action = None


    def arms_rest(spread=4):
        # الذراع أصلاً بجانب الجسم؛ ميل بسيط للخارج
        pb["upper_arm.R"].rotation_euler[2] = -(R(spread))
        pb["upper_arm.L"].rotation_euler[2] = -(-R(spread))


    def gait(t, amp_leg, amp_knee, amp_arm, bob, lean, arms=True):
        sw = math.sin(t)
        pb["thigh.R"].rotation_euler[0] = R(amp_leg) * sw
        pb["thigh.L"].rotation_euler[0] = -R(amp_leg) * sw
        pb["shin.R"].rotation_euler[0] = -R(amp_knee) * max(0.0, math.sin(t + 1.2))
        pb["shin.L"].rotation_euler[0] = -R(amp_knee) * max(0.0, math.sin(t + 1.2 + math.pi))
        pb["foot.R"].rotation_euler[0] = R(amp_knee * 0.3) * max(0.0, -math.sin(t + 0.4))
        pb["foot.L"].rotation_euler[0] = R(amp_knee * 0.3) * max(0.0, math.sin(t + 0.4))
        if arms:
            arms_rest()
            pb["upper_arm.R"].rotation_euler[0] = -R(amp_arm) * sw
            pb["upper_arm.L"].rotation_euler[0] = R(amp_arm) * sw
            pb["forearm.R"].rotation_euler[0] = R(amp_arm * 0.8) * (0.4 + 0.6 * max(0.0, -sw))
            pb["forearm.L"].rotation_euler[0] = R(amp_arm * 0.8) * (0.4 + 0.6 * max(0.0, sw))
        pb["hips"].location = (0, abs(math.cos(t)) * bob * H, 0)
        pb["hips"].rotation_euler[1] = R(3) * sw
        pb["spine"].rotation_euler[0] = R(lean)
        pb["chest"].rotation_euler[1] = -R(5) * sw
        pb["head"].rotation_euler[0] = -R(lean * 0.6)


    def idle(t):
        b = math.sin(t)
        arms_rest(5)
        pb["chest"].rotation_euler[0] = R(1.5) * b
        pb["head"].rotation_euler[0] = -R(1.2) * b
        pb["head"].rotation_euler[1] = R(3) * math.sin(t * 0.5)
        pb["upper_arm.R"].rotation_euler[2] -= R(1.5) * b
        pb["upper_arm.L"].rotation_euler[2] += R(1.5) * b
        pb["forearm.R"].rotation_euler[0] = R(6)
        pb["forearm.L"].rotation_euler[0] = R(6)
        pb["hips"].location = (0, -0.004 * H * (0.5 + 0.5 * b), 0)


    def carry_arms(lift=0.0):
        # يحمل شيئاً أمام صدره بكلتا يديه
        for side, sgn in (("R", 1), ("L", -1)):
            pb["upper_arm." + side].rotation_euler[0] = -R(55 + lift)
            pb["upper_arm." + side].rotation_euler[2] = -(-R(10) * sgn)
            pb["forearm." + side].rotation_euler[0] = -R(50)


    def carry_idle(t):
        idle(t)
        carry_arms(3 * math.sin(t))


    def carry_walk(t):
        gait(t, 22, 38, 0, 0.02, 4, arms=False)
        carry_arms(4 * math.sin(2 * t))


    def ready(t):
        # وضعية الاستعداد للمسك: ركبتان منثنيتان، يدان للأمام وللأعلى
        b = math.sin(t)
        pb["hips"].location = (0, -0.035 * H, 0)
        for side, sgn in (("R", 1), ("L", -1)):
            pb["thigh." + side].rotation_euler[0] = -R(18)
            pb["shin." + side].rotation_euler[0] = R(30)
            pb["foot." + side].rotation_euler[0] = -R(12)
            pb["upper_arm." + side].rotation_euler[0] = -R(110 + 5 * b)
            pb["upper_arm." + side].rotation_euler[2] = -(-R(18) * sgn)
            pb["forearm." + side].rotation_euler[0] = -R(20)
        pb["spine"].rotation_euler[0] = R(8)
        pb["head"].rotation_euler[0] = -R(22)  # ينظر لأعلى


    def jump(u):
        # 0-0.25 قرفصة، 0.25-0.45 انطلاق ممدود، 0.45-1 تكوّر في الهواء
        if u < 0.25:
            k = u / 0.25
            pb["hips"].location = (0, -0.08 * H * k, 0)
            for s in "RL":
                pb["thigh." + s].rotation_euler[0] = -R(35) * k
                pb["shin." + s].rotation_euler[0] = R(60) * k
                pb["foot." + s].rotation_euler[0] = -R(25) * k
                pb["upper_arm." + s].rotation_euler[0] = R(30) * k
            pb["spine"].rotation_euler[0] = R(20) * k
        elif u < 0.45:
            k = (u - 0.25) / 0.2
            for s in "RL":
                pb["thigh." + s].rotation_euler[0] = R(5) * k
                pb["foot." + s].rotation_euler[0] = R(30) * k
                pb["upper_arm." + s].rotation_euler[0] = -R(150) * k
            pb["spine"].rotation_euler[0] = -R(6) * k
        else:
            k = min(1.0, (u - 0.45) / 0.2)
            pb["thigh.R"].rotation_euler[0] = -R(50) * k
            pb["shin.R"].rotation_euler[0] = R(70) * k
            pb["thigh.L"].rotation_euler[0] = -R(20) * k
            pb["shin.L"].rotation_euler[0] = R(45) * k
            for s, sgn in (("R", 1), ("L", -1)):
                pb["upper_arm." + s].rotation_euler[0] = -R(150 - 60 * k)
                pb["upper_arm." + s].rotation_euler[2] = -(R(35) * k * sgn)
            pb["spine"].rotation_euler[0] = R(10) * k


    def land(u):
        k = math.sin(u * math.pi)  # ينضغط ثم يقوم
        pb["hips"].location = (0, -0.09 * H * k, 0)
        for s, sgn in (("R", 1), ("L", -1)):
            pb["thigh." + s].rotation_euler[0] = -R(40) * k
            pb["shin." + s].rotation_euler[0] = R(70) * k
            pb["foot." + s].rotation_euler[0] = -R(30) * k
            pb["upper_arm." + s].rotation_euler[2] = -(R(40) * k * sgn)
        pb["spine"].rotation_euler[0] = R(25) * k


    def throw(u):
        # رمية بكلتا اليدين فوق الرأس (مثل رمي جرة): سحب للخلف ثم دفع للأمام والأعلى
        if u < 0.45:
            k = u / 0.45
            k = k * k * (3 - 2 * k)
            arm_x = -R(80 + 80 * k)
            sp = -R(18) * k
            hips_y = -0.03 * H * k
        elif u < 0.65:
            k = (u - 0.45) / 0.2
            arm_x = -R(160 - 110 * k)
            sp = -R(18) + R(40) * k
            hips_y = -0.03 * H * (1 - k)
        else:
            k = (u - 0.65) / 0.35
            arm_x = -R(50 - 30 * k)
            sp = R(22) * (1 - k)
            hips_y = 0
        for s, sgn in (("R", 1), ("L", -1)):
            pb["upper_arm." + s].rotation_euler[0] = arm_x
            pb["upper_arm." + s].rotation_euler[2] = -(-R(12) * sgn)
            pb["forearm." + s].rotation_euler[0] = -R(25)
        pb["spine"].rotation_euler[0] = sp
        pb["hips"].location = (0, hips_y, 0)
        pb["thigh.R"].rotation_euler[0] = -R(20)  # قدم للأمام
        pb["shin.R"].rotation_euler[0] = R(15)
        pb["thigh.L"].rotation_euler[0] = R(15)


    def catch(u):
        # اليدان من فوق تنزلان وتضمّان الشيء للصدر، مع ارتداد في الركبتين
        k = math.sin(min(1.0, u * 1.3) * math.pi / 2)
        b = math.sin(u * math.pi)
        for s, sgn in (("R", 1), ("L", -1)):
            pb["upper_arm." + s].rotation_euler[0] = -R(110 - 55 * k)
            pb["upper_arm." + s].rotation_euler[2] = -(-R(15) * sgn)
            pb["forearm." + s].rotation_euler[0] = -R(20 + 30 * k)
            pb["thigh." + s].rotation_euler[0] = -R(25) * b
            pb["shin." + s].rotation_euler[0] = R(45) * b
        pb["hips"].location = (0, -0.06 * H * b, 0)
        pb["spine"].rotation_euler[0] = R(15) * b


    def push(t):
        gait(t, 18, 30, 0, 0.01, 22, arms=False)
        for s, sgn in (("R", 1), ("L", -1)):
            pb["upper_arm." + s].rotation_euler[0] = -R(80)
            pb["upper_arm." + s].rotation_euler[2] = -(-R(8) * sgn)
            pb["forearm." + s].rotation_euler[0] = -R(15)


    def fall(t):
        # سقوط: الذراعان والساقان تتخبط
        for s, ph in (("R", 0.0), ("L", math.pi)):
            pb["upper_arm." + s].rotation_euler[0] = -R(140) + R(40) * math.sin(t * 2 + ph)
            pb["upper_arm." + s].rotation_euler[2] = -(R(40) * (1 if s == "R" else -1))
            pb["thigh." + s].rotation_euler[0] = -R(30) + R(30) * math.sin(t * 2 + ph + 1)
            pb["shin." + s].rotation_euler[0] = R(40)
        pb["head"].rotation_euler[0] = -R(15)


    def call(u):
        # ينادي: يد على الفم أو يلوّح
        k = math.sin(u * math.pi)
        arms_rest()
        pb["upper_arm.R"].rotation_euler[0] = -R(150) * min(1.0, k * 1.6)
        pb["upper_arm.R"].rotation_euler[2] = -(R(25))
        pb["forearm.R"].rotation_euler[2] = R(25) * math.sin(u * math.pi * 6)
        pb["head"].rotation_euler[0] = -R(8) * k


    def scared(t):
        # خائف: منكمش، يتلفت
        b = math.sin(t)
        pb["spine"].rotation_euler[0] = R(14)
        pb["head"].rotation_euler[1] = R(25) * math.sin(t)
        pb["head"].rotation_euler[0] = R(6)
        for s, sgn in (("R", 1), ("L", -1)):
            pb["upper_arm." + s].rotation_euler[0] = -R(40)
            pb["upper_arm." + s].rotation_euler[2] = -(-R(25) * sgn)
            pb["forearm." + s].rotation_euler[0] = -R(100)
            pb["thigh." + s].rotation_euler[0] = -R(8)
            pb["shin." + s].rotation_euler[0] = R(14)
        pb["hips"].location = (0, -0.015 * H + 0.004 * H * b, 0)


    make_action("idle", 48, idle)
    make_action("walk", 24, lambda t: gait(t, 24, 40, 22, 0.02, 3))
    make_action("run", 16, lambda t: gait(t, 40, 75, 45, 0.04, 12))
    make_action("carry_idle", 48, carry_idle)
    make_action("carry_walk", 24, carry_walk)
    make_action("ready", 24, ready)
    make_action("push", 32, push)
    make_action("fall", 12, fall)
    make_action("scared", 48, scared)
    make_action("jump", 14, jump, cyclic=False)
    make_action("land", 8, land, cyclic=False)
    make_action("throw", 12, throw, cyclic=False)
    make_action("catch", 8, catch, cyclic=False)
    make_action("call", 18, call, cyclic=False)

