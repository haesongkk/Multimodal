"""UE 5.8 editor script: isolated Original-derived evening art pass."""
import unreal as u
import json
import re
from pathlib import Path
from editor_toolset.toolsets.blueprint import BlueprintTools as B

OUT = Path('D:/Multimodal/Outputs/ClientHomeHarmony')
BASE = '/Game/Multimodal/90_Sandbox/Experiments/ClientHome/Harmony'
SOURCE = '/Game/Multimodal/90_Sandbox/Maps/ClientHome/LV_ClientHome_Original'
DEST = '/Game/Multimodal/90_Sandbox/Maps/ClientHome/LV_ClientHome_Harmony'
e = u.get_editor_subsystem(u.EditorAssetSubsystem)
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
ml = u.MaterialEditingLibrary
if e.does_asset_exist(DEST):
    assert globals().get('RESUME', False) and not (OUT/'build_result.json').exists(), 'Working map already exists; do not overwrite it.'
    assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_name() == 'LV_ClientHome_Harmony'
else:
    assert level.new_level_from_template(DEST, SOURCE)
cache = {}
created = []

def duplicate(src, dest):
    assert not e.does_asset_exist(dest), dest
    obj = e.duplicate_asset(src, dest)
    assert obj, (src, dest)
    created.append(obj)
    return obj

def constant(mat, value):
    n = ml.create_material_expression(mat, u.MaterialExpressionConstant)
    n.set_editor_property('r', value)
    return n

def soften(mat, character=False, wall=False):
    prop = u.MaterialProperty
    source = ml.get_material_property_input_node(mat, prop.MP_BASE_COLOR)
    if source:
        output = ml.get_material_property_input_node_output_name(mat, prop.MP_BASE_COLOR)
        grade = ml.create_material_expression(mat, u.MaterialExpressionCustom)
        inp = u.CustomInput(); inp.set_editor_property('input_name', 'C')
        grade.set_editor_property('inputs', [inp])
        grade.set_editor_property('output_type', u.CustomMaterialOutputType.CMOT_FLOAT3)
        code = 'float3 c=lerp(C,dot(C,float3(.2126,.7152,.0722)).xxx,' + ('.10' if character else '.16') + ');'
        code += 'c=lerp(c,float3(.34,.30,.23),.12);' if wall else ''
        code += 'return c*float3(.98,.97,.94);' if character else 'return c*float3(.96,.96,.93);'
        grade.set_editor_property('code', code)
        assert ml.connect_material_expressions(source, output, grade, 'C')
        assert ml.connect_material_property(grade, '', prop.MP_BASE_COLOR)
    rough = ml.get_material_property_input_node(mat, prop.MP_ROUGHNESS)
    rough_output = ml.get_material_property_input_node_output_name(mat, prop.MP_ROUGHNESS)
    if rough:
        floor = ml.create_material_expression(mat, u.MaterialExpressionMax)
        floor.set_editor_property('const_b', .82 if character else .62)
        ml.connect_material_expressions(rough, rough_output, floor, 'A')
        ml.connect_material_property(floor, '', prop.MP_ROUGHNESS)
    else:
        ml.connect_material_property(constant(mat, .82 if character else .72), '', prop.MP_ROUGHNESS)
    ml.connect_material_property(constant(mat, .28), '', prop.MP_SPECULAR)
    normal = ml.get_material_property_input_node(mat, prop.MP_NORMAL)
    if normal:
        output = ml.get_material_property_input_node_output_name(mat, prop.MP_NORMAL)
        blend = ml.create_material_expression(mat, u.MaterialExpressionLinearInterpolate)
        blend.set_editor_property('const_alpha', .18 if character else .38)
        flat = ml.create_material_expression(mat, u.MaterialExpressionConstant3Vector)
        flat.set_editor_property('constant', u.LinearColor(0, 0, 1, 1))
        ml.connect_material_expressions(normal, output, blend, 'A')
        ml.connect_material_expressions(flat, '', blend, 'B')
        ml.connect_material_property(blend, '', prop.MP_NORMAL)
    ml.recompile_material(mat)

def variant(source):
    key = source.get_path_name()
    if key in cache:
        return cache[key]
    is_instance = isinstance(source, u.MaterialInstanceConstant)
    subject = re.sub(r'^(MI|MM|M)_', '', source.get_name()).removeprefix('CH_')
    subject = subject.replace('Reveal_MI_', 'Reveal_').replace('Reveal_MM_', 'Reveal_')
    name = ('MI_' if is_instance else 'M_') + 'CH_Harmony_' + subject
    if e.does_asset_exist(BASE + '/Materials/' + name):
        new = u.load_asset(BASE + '/Materials/' + name)
        cache[key] = new
        return new
    new = duplicate(key.split('.')[0], BASE + '/Materials/' + name)
    cache[key] = new
    if is_instance:
        parent = source.get_editor_property('parent')
        ml.set_material_instance_parent(new, variant(parent))
        names = {str(x) for x in ml.get_scalar_parameter_names(new)}
        if 'Detail_Normal_Power' in names:
            ml.set_material_instance_scalar_parameter_value(new, 'Detail_Normal_Power', .15)
        ml.update_material_instance(new)
    else:
        soften(new, wall=any(x in source.get_name() for x in ['VertBlend', 'Wood_Floor']))
    return new

selected = {'MI_Kitchen_Shelf_A','MI_CounterTop_B','MI_Backsplash02','MI_Stove_A',
    'MI_Door','MI_LeatherCouch','MI_Furniture','MI_Fridge','MI_Walls_Tile',
    'MI_Wallpaper_A','MI_Kitchen_Wall','MI_Backsplash','MI_Molding_Trim','MI_Wood_Floor',
    'MI_Dining_Set','MI_Kitchen_Window','MI_CounterTop_A','MI_Curtain_Towels',
    'MI_Vintage_Dining_Chair','MI_Kitchen','MI_Kitchen_Curtains','MI_Table',
    'MI_Carpet','MI_BookShelf','MI_SmallTable','MI_CH_Reveal_MI_Door','MI_CH_Reveal_MI_Walls_Tile'}
assignments = 0
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
    c = a.get_component_by_class(u.StaticMeshComponent)
    if c and not a.get_editor_property('hidden'):
        for i in range(c.get_num_materials()):
            mat = c.get_material(i)
            if mat and mat.get_name() in selected:
                c.set_material(i, variant(mat)); assignments += 1
    label = a.get_actor_label()
    if isinstance(a, u.PostProcessVolume) and label == 'PostProcessVolume2':
        s = a.get_editor_property('settings')
        values = {'auto_exposure_bias': -.5, 'white_temp': 6500., 'bloom_intensity': .25,
            'vignette_intensity': .24, 'ambient_occlusion_intensity': .85,
            'color_saturation': u.Vector4(.92,.92,.92,1),
            'color_saturation_midtones': u.Vector4(1,1,1,1),
            'color_contrast': u.Vector4(1.04,1.04,1.04,1)}
        for key,value in values.items():
            s.set_editor_property('override_' + key, True); s.set_editor_property(key, value)
        s.set_editor_property('override_scene_fringe_intensity', True)
        s.set_editor_property('scene_fringe_intensity', 0.)
        a.set_editor_property('settings', s)
    light = a.get_component_by_class(u.LightComponent)
    if not light:
        continue
    if label == 'CH_Linear_UniformCeiling':
        light.set_editor_property('intensity', 3400.)
        light.set_editor_property('temperature', 4400.)
        light.set_editor_property('contact_shadow_length', .03)
    elif label.startswith('CH_Linear_') and label.endswith('_Fill'):
        light.set_editor_property('intensity', 280.)
        light.set_editor_property('temperature', 3900.)
        light.set_editor_property('attenuation_radius', 750.)
        light.set_editor_property('contact_shadow_length', .03)
    elif label in ['PointLight', 'PointLight2', 'PointLight4', 'CH_Cozy_ReadingGlow', 'CH_Cozy_CatCornerGlow']:
        light.set_editor_property('intensity_units', u.LightUnits.LUMENS)
        light.set_editor_property('intensity', 430. if label == 'PointLight' else 270.)
        light.set_editor_property('use_temperature', True)
        light.set_editor_property('temperature', 3300.)
        light.set_editor_property('attenuation_radius', 480.)
        light.set_editor_property('source_radius', 15.)
        light.set_editor_property('cast_shadows', True)
        light.set_editor_property('contact_shadow_length', .03)
    elif label == 'RectLight4':
        light.set_editor_property('intensity', 32.)
        light.set_editor_property('temperature', 6000.)

framework = '/Game/Multimodal/90_Sandbox/Experiments/ClientHome/Framework/'
player = duplicate(framework + 'BP_CH_Player_StylePreview', BASE + '/Framework/BP_CH_Player_Harmony')
mode = duplicate(framework + 'BP_CH_GameMode_StylePreview', BASE + '/Framework/BP_CH_GameMode_Harmony')
character_mat = duplicate('/Game/Multimodal/03_Graphics/Materials/Characters/Detective/M_Detective', BASE + '/Materials/M_CH_Harmony_Detective')
soften(character_mat, character=True)
sub = u.get_engine_subsystem(u.SubobjectDataSubsystem)
for h in sub.k2_gather_subobject_data_for_blueprint(player):
    obj = u.SubobjectDataBlueprintFunctionLibrary.get_object(u.SubobjectDataBlueprintFunctionLibrary.get_data(h))
    if isinstance(obj, u.SkeletalMeshComponent):
        obj.set_editor_property('relative_scale3d', u.Vector(120,120,120))
        obj.set_material(0, character_mat)
B.compile_blueprint(player)
u.get_default_object(player.generated_class()).set_editor_property('DetectiveAnimState', -1)
# F1 retains the baseline, F2 selects this new working map only in this pawn.
for g in B.list_graphs(player):
    for n in B.find_nodes(g):
        for p in n.list_all_pins():
            if p.get_pin_value() in ['LV_ClientHome_Storybook', '/Game/Multimodal/90_Sandbox/Maps/ClientHome/LV_ClientHome_Storybook']:
                B.set_pin_value(B._pin_to_id(p), DEST)
B.compile_blueprint(player)
B.compile_blueprint(mode)
u.get_default_object(mode.generated_class()).set_editor_property('default_pawn_class', player.generated_class())
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
world.get_world_settings().set_editor_property('default_game_mode', mode.generated_class())
for obj in created:
    assert e.save_loaded_asset(obj), obj.get_path_name()
assert e.save_directory(BASE, only_if_is_dirty=True, recursive=True)
assert level.save_current_level()
report={'map':DEST,'material_assignments':assignments,'assets':[x.get_path_name() for x in created],
    'player_status':str(player.get_editor_property('status')),'gamemode_status':str(mode.get_editor_property('status'))}
(OUT/'build_result.json').write_text(json.dumps(report,indent=2))
