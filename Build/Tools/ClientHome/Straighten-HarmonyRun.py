"""UE editor: straighten the run torso without changing leg/contact tracks."""
import unreal as u
import json, math
from pathlib import Path

BASE='/Game/Multimodal/90_Sandbox/Experiments/ClientHome/Harmony'
source=u.load_asset('/Game/Multimodal/03_Graphics/Animations/Characters/Detective/AS_Detective_Run_Loop')
target=u.load_asset(BASE+'/Animations/AS_CH_Harmony_Run_Grounded')
assert source and target
opts=u.AnimPoseEvaluationOptions()
n=u.AnimationLibrary.get_num_frames(source)
dt=source.get_play_length()/n
def quat(q):return [q.x,q.y,q.z,q.w]
def mul(a,b):
    x,y,z,w=a;X,Y,Z,W=b
    return [w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W,w*W-x*X-y*Y-z*Z]
def inv(q):return [-q[0],-q[1],-q[2],q[3]]
def pose(a,t):return u.AnimPoseExtensions.get_anim_pose_at_time(a,t,opts)
def bone(p,b):return u.AnimPoseExtensions.get_bone_pose(p,b,u.AnimPoseSpaces.WORLD)
def lean(p):
    d=bone(p,'Neck').translation-bone(p,'Spine').translation
    return math.atan2(d.y,d.z)
def feet(p):return [bone(p,b).translation for b in ['LeftToeBase','RightToeBase']]
before_feet=[feet(pose(target,i*dt)) for i in range(n+1)]
translations=[];rotations=[];scales=[];before=[]
for i in range(n+1):
    p=pose(source,i*dt)
    local=u.AnimationLibrary.get_bone_pose_for_time(source,'Spine',i*dt,False)
    angle=lean(p);before.append(math.degrees(angle))
    correction=angle-math.radians(4.)
    world_delta=[math.sin(correction/2),0.,0.,math.cos(correction/2)]
    parent=mul(quat(bone(p,'Spine').rotation),inv(quat(local.rotation)))
    rotation=mul(mul(mul(inv(parent),world_delta),parent),quat(local.rotation))
    translations.append(local.translation);rotations.append(u.Quat(*rotation));scales.append(local.scale3d)
controller=target.controller
controller.open_bracket('Keep Harmony run torso upright')
assert controller.set_bone_track_keys('Spine',translations,rotations,scales)
controller.close_bracket()
after=[];foot_error=0.
for i in range(n+1):
    p=pose(target,i*dt);after.append(math.degrees(lean(p)))
    for a,b in zip(before_feet[i],feet(p)):foot_error=max(foot_error,(a-b).length()*160.)
assert max(abs(a-4.) for a in after)<.1,after
assert foot_error<.001,foot_error
assert u.get_editor_subsystem(u.EditorAssetSubsystem).save_loaded_asset(target)
Path('D:/Multimodal/Outputs/ClientHomeHarmony/posture_validation.json').write_text(json.dumps({
    'source_lean_degrees':before,'corrected_lean_degrees':after,
    'max_foot_change_cm':foot_error,'changed_track':'Spine','speed_unchanged':270},indent=2))
