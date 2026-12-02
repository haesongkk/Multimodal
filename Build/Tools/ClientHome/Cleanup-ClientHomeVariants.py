"""UE editor: retain Harmony and delete unreachable ClientHome variant assets."""
import unreal as u,json
from pathlib import Path
from editor_toolset.toolsets.blueprint import BlueprintTools as B
out=Path('D:/Multimodal/Outputs/ClientHomeCleanup')
keep='/Game/Multimodal/90_Sandbox/Maps/ClientHome/LV_ClientHome_Harmony'
assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_name()=='LV_ClientHome_Harmony'
e=u.get_editor_subsystem(u.EditorAssetSubsystem)
bp=u.load_asset('/Game/Multimodal/90_Sandbox/Experiments/ClientHome/Harmony/Framework/BP_CH_Player_Harmony')
g=B.get_graph(bp,'EventGraph');removed_nodes=[]
for n in list(B.find_nodes(g)):
    old_open=any(str(p.get_pin_name())=='LevelName' and 'LV_ClientHome_' in p.get_pin_value() for p in n.list_all_pins())
    key=n.get_class().get_name()=='K2Node_InputKey' and str(n.get_node_title()).strip() in ['F1','F2']
    if old_open or key:
        removed_nodes.append(n.get_name());B.delete_node(n)
B.compile_blueprint(bp)
assert bp.get_editor_property('status')==u.BlueprintStatus.BS_UP_TO_DATE
assert e.save_loaded_asset(bp,False)
r=u.AssetRegistryHelpers.get_asset_registry();r.search_all_assets(True)
options=u.AssetRegistryDependencyOptions(include_soft_package_references=True,include_hard_package_references=True,include_searchable_names=False,include_soft_management_references=True,include_hard_management_references=True)
assets=r.get_assets_by_path('/Game',True)
graph={str(a.package_name):{'class':str(a.asset_class_path.asset_name),'deps':[str(p) for p in r.get_dependencies(a.package_name,options)]} for a in assets}
maps={p for p,a in graph.items() if a['class']=='World' and 'ClientHome' in p and p!=keep}
candidates={p for p in graph if 'ClientHome' in p}
seen=set();stack=list((set(graph)-candidates)|{keep})
while stack:
    p=stack.pop()
    if p in seen:continue
    seen.add(p)
    if p in graph:stack.extend(d for d in graph[p]['deps'] if d not in maps)
deleting=(candidates-seen)|maps
assert keep not in deleting
incoming=[(p,d) for p,a in graph.items() if p not in deleting for d in a['deps'] if d in deleting]
assert not incoming,incoming
plan={'kept_map':keep,'maps':sorted(maps),'delete':sorted(deleting),'retained_clienthome':sorted(candidates-deleting),'removed_shortcut_nodes':removed_nodes}
(out/'deletion_plan.json').write_text(json.dumps(plan,indent=2))
done=[]
for p in sorted(maps)+sorted(deleting-maps):
    assert e.delete_asset(p),'Delete failed: '+p
    done.append(p)
    (out/'deletion_result.json').write_text(json.dumps({'deleted':done,'complete':len(done)==len(deleting)},indent=2))
r.search_all_assets(True)
assert all(not e.does_asset_exist(p) for p in deleting)
remaining=r.get_assets_by_path('/Game',True)
missing=[(str(a.package_name),str(d)) for a in remaining for d in r.get_dependencies(a.package_name,options) if str(d) in deleting]
assert not missing,missing
assert e.does_asset_exist(keep)
(out/'asset_validation.json').write_text(json.dumps({'deleted_count':len(done),'remaining_clienthome_maps':[str(a.package_name) for a in remaining if str(a.asset_class_path.asset_name)=='World' and 'ClientHome' in str(a.package_name)],'dangling_references_to_deleted_assets':missing},indent=2))
