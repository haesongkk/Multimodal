"""UE editor: uniform character scale and contact-calibrated locomotion copies."""
import unreal as u
import json, math
from pathlib import Path
from editor_toolset.toolsets.blueprint import BlueprintTools as B

ROOT=Path('D:/Multimodal');OUT=ROOT/'Outputs/ClientHomeHarmony'
BASE='/Game/Multimodal/90_Sandbox/Experiments/ClientHome/Harmony'
SOURCE='/Game/Multimodal/03_Graphics/Animations/Characters/Detective/'
SCALE=160.;WALK_SPEED=270.
e=u.get_editor_subsystem(u.EditorAssetSubsystem)
opts=u.AnimPoseEvaluationOptions()
world_space=u.AnimPoseSpaces.WORLD
feet=['LeftToeBase','RightToeBase']
report={'scale_xyz':[SCALE]*3,'default_walk_speed':WALK_SPEED,'animations':{}}

def xyz(v):return [v.x,v.y,v.z]
def sample(a,n,options=opts):
    result=[]
    for i in range(n+1):
        t=a.get_play_length()*i/n
        pose=u.AnimPoseExtensions.get_anim_pose_at_time(a,t,options)
        result.append([xyz(u.AnimPoseExtensions.get_bone_pose(pose,b,world_space).translation) for b in feet])
    return result

for clip in ['Walk','Run']:
    source=u.load_asset(SOURCE+'AS_Detective_'+clip+'_Loop')
    path=BASE+'/Animations/AS_CH_Harmony_'+clip+'_Grounded'
    assert not e.does_asset_exist(path), 'Already generated: '+path
    n=u.AnimationLibrary.get_num_frames(source);dt=source.get_play_length()/n
    positions=sample(source,n)
    contact=[];velocities=[]
    for i in range(n):
        velocities.append([[(positions[i+1][j][k]-positions[i][j][k])/dt for k in range(3)] for j in range(2)])
        # Use the lower backwards-moving toe as the supporting foot.
        contact.append(min(range(2),key=lambda j:(positions[i][j][2]+positions[i+1][j][2])*.5+(1 if velocities[-1][j][1]>=0 else 0)))
    active=[velocities[i][contact[i]] for i in range(n)]
    native=-sum(v[1] for v in active)/n
    sideways=sum(v[0] for v in active)/n
    assert native>0
    correction=[[0.,0.]]
    for v in active:
        correction.append([correction[-1][0]+(sideways-v[0])*dt,correction[-1][1]+(-native-v[1])*dt])
    assert max(abs(x) for x in correction[-1])<1e-5
    a=e.duplicate_asset(source.get_path_name().split('.')[0],path);assert a
    translations=[];rotations=[];scales=[]
    for i in range(n+1):
        local=u.AnimationLibrary.get_bone_pose_for_time(source,'Root',i*dt,False)
        offset=u.Vector(correction[i][0],correction[i][1],.020-min(p[2] for p in positions[i]))
        translations.append(local.translation+offset);rotations.append(local.rotation);scales.append(local.scale3d)
    controller=a.controller
    controller.open_bracket('Calibrate planted-foot travel and floor height')
    assert controller.set_bone_track_keys('Root',translations,rotations,scales)
    controller.close_bracket()
    a.set_editor_property('enable_root_motion',False)
    a.set_editor_property('force_root_lock',False)
    assert e.save_loaded_asset(a)
    after=sample(a,n)
    before_error=[];after_error=[]
    for i,j in enumerate(contact):
        before_error.append(abs(velocities[i][j][1]+native)*SCALE)
        after_error.append(abs((after[i+1][j][1]-after[i][j][1])/dt+native)*SCALE)
    row={'asset':path,'native_speed_cm_s':native*SCALE,'frames':n,'seconds':source.get_play_length(),
         'source_stance_drift_cm_s':sum(before_error)/n,'corrected_stance_drift_cm_s':sum(after_error)/n,
         'root_correction_max_cm':max(math.hypot(*v)*SCALE for v in correction),
         'support_toe_min_cm':min(min(p[2] for p in frame)*SCALE for frame in after),
         'support_toe_max_cm':max(min(p[2] for p in frame)*SCALE for frame in after)}
    assert row['corrected_stance_drift_cm_s']<1.,row
    report['animations'][clip]=row
(OUT/'grounded_animation_validation.json').write_text(json.dumps(report,indent=2))

bp=u.load_asset(BASE+'/Framework/BP_CH_Player_Harmony')
g=B.get_graph(bp,'UpdateDetectiveAnimation')
for node in B.find_nodes(g):
    for pin in node.list_all_pins():
        if str(pin.get_pin_name())=='NewAnimToPlay':
            v=pin.get_pin_value()
            for clip in ['Walk','Run']:
                if 'AS_Detective_'+clip+'_Loop' in v:
                    path=report['animations'][clip]['asset'];B.set_pin_value(B._pin_to_id(pin),path+'.'+path.rsplit('/',1)[-1])
        if str(pin.get_pin_name())=='B' and pin.get_pin_value() in ['400.0','400.000000','400']:
            B.set_pin_value(B._pin_to_id(pin),'170.0')

g=B.get_graph(bp,'EventGraph')
def node(path):
    result=u.BlueprintGraphEditor.get_graph_editor(g).add_call_function_node(path);assert result,path
    return result
def pin(n,name,out=False):
    info=B._get_node_info(n)
    return next(p.pin_id for p in (info.output_pins if out else info.input_pins) if p.name==name)
def wire(a,ap,b,bp):B.connect_pins(pin(a,ap,True),pin(b,bp))
def val(n,p,v):B.set_pin_value(pin(n,p),str(v))
update=next(n for n in B.find_nodes(g) if 'UpdateDetectiveAnimation' in B._get_node_info(n).type_id)
assert not B._resolve_pin(pin(update,'then',True)).list_connected_pins(), 'Play-rate update already installed'
velocity=node('/Script/Engine.Actor:GetVelocity')
speed=node('/Script/Engine.KismetMathLibrary:VSizeXY');wire(velocity,'ReturnValue',speed,'A')
state=u.BlueprintGraphEditor.get_graph_editor(g).add_get_member_variable_node('DetectiveAnimState')
run=node('/Script/Engine.KismetMathLibrary:EqualEqual_IntInt');wire(state,'DetectiveAnimState',run,'A');val(run,'B',2)
native=node('/Script/Engine.KismetMathLibrary:SelectFloat');wire(run,'ReturnValue',native,'bPickA')
val(native,'A',report['animations']['Run']['native_speed_cm_s']);val(native,'B',report['animations']['Walk']['native_speed_cm_s'])
rate=node('/Script/Engine.KismetMathLibrary:Divide_DoubleDouble');wire(speed,'ReturnValue',rate,'A');wire(native,'ReturnValue',rate,'B')
clamp=node('/Script/Engine.KismetMathLibrary:FClamp');wire(rate,'ReturnValue',clamp,'Value');val(clamp,'Min',.01);val(clamp,'Max',4.)
idle=node('/Script/Engine.KismetMathLibrary:EqualEqual_IntInt');wire(state,'DetectiveAnimState',idle,'A');val(idle,'B',0)
choose=node('/Script/Engine.KismetMathLibrary:SelectFloat');wire(idle,'ReturnValue',choose,'bPickA');val(choose,'A',1.);wire(clamp,'ReturnValue',choose,'B')
mesh_type=next(t for t in B.find_node_types(g,'GetMesh') if t.startswith('Variables|') and t.endswith('|GetMesh'))
mesh=B.create_node(g,mesh_type,u.IntPoint(0,0))
playrate=node('/Script/Engine.SkeletalMeshComponent:SetPlayRate')
wire(update,'then',playrate,'execute');wire(mesh,'Mesh',playrate,'self');wire(choose,'ReturnValue',playrate,'Rate')

sub=u.get_engine_subsystem(u.SubobjectDataSubsystem)
for h in sub.k2_gather_subobject_data_for_blueprint(bp):
    obj=u.SubobjectDataBlueprintFunctionLibrary.get_object(u.SubobjectDataBlueprintFunctionLibrary.get_data(h))
    if isinstance(obj,u.SkeletalMeshComponent):obj.set_editor_property('relative_scale3d',u.Vector(SCALE,SCALE,SCALE))
    if isinstance(obj,u.CharacterMovementComponent):obj.set_editor_property('max_walk_speed',WALK_SPEED)
B.compile_blueprint(bp)
cdo=u.get_default_object(bp.generated_class());cdo.set_editor_property('DetectiveAnimState',-1)
assert bp.get_editor_property('status')==u.BlueprintStatus.BS_UP_TO_DATE
assert e.save_loaded_asset(bp)
report['blueprint_status']=str(bp.get_editor_property('status'))
report['saved_walk_speed']=cdo.character_movement.get_editor_property('max_walk_speed')
report['saved_mesh_scale']=xyz(cdo.mesh.get_editor_property('relative_scale3d'))
(OUT/'locomotion_apply.json').write_text(json.dumps(report,indent=2))
