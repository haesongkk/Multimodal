import unreal as u,json
from pathlib import Path
from editor_toolset.toolsets.blueprint import BlueprintTools as B
base='/Game/Multimodal/90_Sandbox/Experiments/ClientHome/Harmony';e=u.get_editor_subsystem(u.EditorAssetSubsystem)
w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world();data={'map':w.get_path_name(),'assets':[],'blueprints':{},'redirectors':[],'missing_material_slots':[]}
for path in e.list_assets(base,recursive=True,include_folder=False):
 o=u.load_asset(path);assert o,path
 data['assets'].append(o.get_path_name())
 if isinstance(o,u.Blueprint):
  B.compile_blueprint(o);data['blueprints'][o.get_name()]=str(o.get_editor_property('status'));assert o.get_editor_property('status')==u.BlueprintStatus.BS_UP_TO_DATE;assert e.save_loaded_asset(o)
 if o.get_class().get_name()=='ObjectRedirector':data['redirectors'].append(path)
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
 c=a.get_component_by_class(u.StaticMeshComponent)
 if c and not a.get_editor_property('hidden'):
  for i in range(c.get_num_materials()):
   if c.get_material(i) is None:data['missing_material_slots'].append([a.get_actor_label(),i])
assert not data['redirectors']
assert not data['missing_material_slots']
assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
Path('D:/Multimodal/Outputs/ClientHomeHarmony/asset_validation.json').write_text(json.dumps(data,indent=2))
