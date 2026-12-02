"""Refine local lighting after viewing the first Harmony preview."""
import unreal as u
from editor_toolset.toolsets.blueprint import BlueprintTools as B

BASE='/Game/Multimodal/03_Graphics/Materials/Buildings/ClientHome/Harmony'
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert world.get_name()=='LV_ClientHome_Harmony'
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
e=u.get_editor_subsystem(u.EditorAssetSubsystem)
ml=u.MaterialEditingLibrary
sky_path=BASE+'/M_CH_Harmony_DuskSky'
sky=u.load_asset(sky_path) if e.does_asset_exist(sky_path) else u.AssetToolsHelpers.get_asset_tools().create_asset('M_CH_Harmony_DuskSky',BASE,u.Material,u.MaterialFactoryNew())
ml.delete_all_material_expressions(sky)
sky.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
color=ml.create_material_expression(sky,u.MaterialExpressionConstant3Vector)
color.set_editor_property('constant',u.LinearColor(.025,.045,.085,1))
ml.connect_material_property(color,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
ml.recompile_material(sky)
assert e.save_loaded_asset(sky)
for a in actors.get_all_level_actors():
    label=a.get_actor_label()
    if label=='CH_ClearSky_Backdrop':
        c=a.get_component_by_class(u.StaticMeshComponent)
        for i in range(c.get_num_materials()):c.set_material(i,sky)
    if label=='CH_Linear_UniformCeiling':
        a.get_component_by_class(u.LightComponent).set_editor_property('intensity',1600.)
    if isinstance(a,u.PostProcessVolume) and label=='PostProcessVolume2':
        s=a.get_editor_property('settings');s.set_editor_property('auto_exposure_bias',-.75)
        a.set_editor_property('settings',s)

for name,x in [('Kitchen',-1300),('Dining',-650),('Study',150),('Living',1100)]:
    label='CH_Harmony_FrontBounce_'+name
    existing=next((a for a in actors.get_all_level_actors() if a.get_actor_label()==label),None)
    a=existing or actors.spawn_actor_from_class(u.RectLight,u.Vector(x,-220,200),u.Rotator(pitch=-8,yaw=90,roll=0))
    a.set_actor_label(label)
    c=a.get_component_by_class(u.RectLightComponent)
    c.set_mobility(u.ComponentMobility.MOVABLE)
    for k,v in {'intensity_units':u.LightUnits.LUMENS,'intensity':350.,'source_width':650.,'source_height':240.,
                'attenuation_radius':850.,'use_temperature':True,'temperature':4600.,'cast_shadows':False,
                'indirect_lighting_intensity':.5}.items():c.set_editor_property(k,v)

m=u.load_asset('/Game/Multimodal/03_Graphics/Materials/Characters/Player/ClientHome/M_CH_Harmony_Detective')
ml=u.MaterialEditingLibrary
for n in ml.get_material_expressions(m):
    if isinstance(n,u.MaterialExpressionCustom) and str(n.get_editor_property('code')).startswith('float3 c=lerp(C,'):
        n.set_editor_property('code','float blue=saturate((C.b-max(C.r,C.g))*5.0); float3 c=lerp(C,dot(C,float3(.2126,.7152,.0722)).xxx,.22); c=lerp(c,c*float3(1.04,1.08,.88),blue); return c*float3(.98,.97,.94);')
ml.recompile_material(m)
assert u.get_editor_subsystem(u.EditorAssetSubsystem).save_loaded_asset(m)
assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
