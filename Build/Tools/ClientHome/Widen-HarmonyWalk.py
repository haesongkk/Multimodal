"""UE editor: wider leg swing, grounded stride, and relaxed walking cadence."""
import unreal as u
import math,json
from pathlib import Path
from editor_toolset.toolsets.blueprint import BlueprintTools as B
base='/Game/Multimodal/03_Graphics/Animations/Characters/Player/ClientHome'
src=u.load_asset('/Game/Multimodal/03_Graphics/Animations/Characters/Detective/AS_Detective_Walk_Loop')
path=base+'/AS_CH_Harmony_Walk_Wide'
e=u.get_editor_subsystem(u.EditorAssetSubsystem)
a=u.load_asset(path) if e.does_asset_exist(path) else e.duplicate_asset(src.get_path_name().split('.')[0],path)
n=u.AnimationLibrary.get_num_frames(src);dt=src.get_play_length()/n
opts=u.AnimPoseEvaluationOptions()
def pose(asset,t):return u.AnimPoseExtensions.get_anim_pose_at_time(asset,t,opts)
def bone(p,b):return u.AnimPoseExtensions.get_bone_pose(p,b,u.AnimPoseSpaces.WORLD)
def q(v):return [v.x,v.y,v.z,v.w]
def mul(a,b):
 x,y,z,w=a;X,Y,Z,W=b
 return [w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W,w*W-x*X-y*Y-z*Z]
def inv(a):return [-a[0],-a[1],-a[2],a[3]]
controller=a.controller
controller.open_bracket('Widen walking leg swing without scaling the skeleton')
for name in ['Root','LeftUpLeg','RightUpLeg']:
 positions=[];rotations=[];scales=[]
 for i in range(n+1):
  local=u.AnimationLibrary.get_bone_pose_for_time(src,name,i*dt,False)
  rotation=local.rotation
  if name!='Root':
   p=pose(src,i*dt);world=bone(p,name)
   d=bone(p,name.replace('UpLeg','Leg')).translation-world.translation
   angle=math.atan2(d.y,-d.z)
   extra=angle*.65
   parent=mul(q(world.rotation),inv(q(local.rotation)))
   delta=[math.sin(extra/2),0.,0.,math.cos(extra/2)]
   rotation=u.Quat(*mul(mul(mul(inv(parent),delta),parent),q(local.rotation)))
  positions.append(local.translation);rotations.append(rotation);scales.append(local.scale3d)
 assert controller.set_bone_track_keys(name,positions,rotations,scales)
controller.close_bracket()
feet=['LeftToeBase','RightToeBase']
samples=[[bone(pose(a,i*dt),b).translation for b in feet] for i in range(n+1)]
active=[]
for i in range(n):
 velocities=[(samples[i+1][j]-samples[i][j])/dt for j in range(2)]
 j=min(range(2),key=lambda j:(samples[i][j].z+samples[i+1][j].z)/2+(1 if velocities[j].y>=0 else 0))
 active.append(velocities[j])
native=-sum(v.y for v in active)/n;side=sum(v.x for v in active)/n
offset=u.Vector(0,0,0);positions=[];rotations=[];scales=[]
for i in range(n+1):
 local=u.AnimationLibrary.get_bone_pose_for_time(src,'Root',i*dt,False)
 positions.append(local.translation+u.Vector(offset.x,offset.y,.020-min(p.z for p in samples[i])))
 rotations.append(local.rotation);scales.append(local.scale3d)
 if i<n:offset+=u.Vector(side-active[i].x,-native-active[i].y,0)*dt
assert offset.length()<.0001
controller.open_bracket('Match supporting foot travel in the wider walk')
assert controller.set_bone_track_keys('Root',positions,rotations,scales)
controller.close_bracket()
a.set_editor_property('enable_root_motion',False);a.set_editor_property('force_root_lock',False)
assert e.save_loaded_asset(a)
# Allow 10% slip to avoid an excessively hurried cadence.
effective=native*160/.90
bp=u.load_asset('/Game/Multimodal/02_Blueprints/Characters/Player/ClientHome/BP_CH_Player_Harmony')
for node in B.find_nodes(B.get_graph(bp,'UpdateDetectiveAnimation')):
 for pin in node.list_all_pins():
  if str(pin.get_pin_name())=='NewAnimToPlay' and 'AS_CH_Harmony_Walk_' in pin.get_pin_value():
   B.set_pin_value(B._pin_to_id(pin),path+'.'+path.rsplit('/',1)[-1])
for node in B.find_nodes(B.get_graph(bp,'EventGraph')):
 pins=node.list_all_pins()
 if any(str(p.get_pin_name())=='bPickA' for p in pins) and any(str(p.get_pin_name())=='B' and float(p.get_pin_value() or '0')>10 for p in pins):
  for pin in pins:
   if str(pin.get_pin_name()) in ['A','B']:B.set_pin_value(B._pin_to_id(pin),str(effective))
B.compile_blueprint(bp)
assert bp.get_editor_property('status')==u.BlueprintStatus.BS_UP_TO_DATE
assert e.save_loaded_asset(bp)
Path('D:/Multimodal/Outputs/ClientHomeHarmony/wide_walk_validation.json').write_text(json.dumps({
 'leg_swing_multiplier':1.65,'native_stride_speed':native*160,'movement_speed':270,
 'cadence':270/effective,'previous_cadence':5.788113218357354,'allowed_slip_fraction':.10,
 'asset':path,'compiled':True},indent=2))
