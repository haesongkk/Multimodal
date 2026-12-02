"""Read-only capture of the live implementation used by the presentation."""
import unreal as u, json
from pathlib import Path
from editor_toolset.toolsets.blueprint import BlueprintTools as B
root=Path(u.Paths.project_dir())
out=root/'Outputs/ClientHomePresentation'
out.mkdir(parents=True,exist_ok=True)
e=u.get_editor_subsystem(u.EditorAssetSubsystem)
report={'blueprints':{},'materials':{},'actors':[]}
for path in ['/Game/Multimodal/02_Blueprints/Framework/ClientHome/BP_CH_HUD_Linear','/Game/Multimodal/02_Blueprints/Characters/Player/ClientHome/BP_CH_Player_Harmony']:
 bp=u.load_asset(path)
 report['blueprints'][path]={'status':str(bp.get_editor_property('status')),'graphs':{}}
 for name in ['Interact','Confirm','SyncJournal','DisableClueHighlight','EventGraph']:
  if '/Characters/' in path and name!='EventGraph':continue
  try:
   g=B.get_graph(bp,name)
   nodes=[]
   for n in B.find_nodes(g):
    row={'name':n.get_name(),'title':str(n.get_node_title())}
    for key in ['Message','Title','Count','ClueTag']:
     try:row[key]=n.find_input_pin(key).get_pin_value()
     except:pass
    nodes.append(row)
   report['blueprints'][path]['graphs'][name]=nodes
  except:pass
for folder in ['/Game/Multimodal/03_Graphics/Materials/Buildings/ClientHome/Harmony','/Game/Multimodal/08_Effects/Materials/ClientHome']:
 for file in (root/'Content'/folder[len('/Game/'):]).glob('M_*.uasset'):
  path='/Game/'+file.relative_to(root/'Content').with_suffix('').as_posix()
  m=u.load_asset(path)
  if isinstance(m,u.Material):
   nodes=[]
   for n in u.MaterialEditingLibrary.get_material_expressions(m):
    row={'class':n.get_class().get_name()}
    for key in ['code','default_value','parameter_name','constant']:
     try:row[key]=str(n.get_editor_property(key))
     except:pass
    nodes.append(row)
   report['materials'][path]=nodes
w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
p=u.GameplayStatics.get_player_pawn(w,0)
report['mesh']=p.mesh.get_skinned_asset().get_path_name()
for a in u.GameplayStatics.get_all_actors_of_class(w,u.Actor):
 tags=[str(t) for t in a.tags]
 if any(t.startswith(('Home_','CH_Highlight')) for t in tags):
  v=a.get_actor_location()
  report['actors'].append({'name':a.get_name(),'tags':tags,'xyz':[v.x,v.y,v.z]})
(out/'implementation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
