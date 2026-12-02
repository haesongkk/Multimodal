"""Promote the retained ClientHome assets using Unreal APIs; preserve references."""
import unreal as u,json
from pathlib import Path
from editor_toolset.toolsets.blueprint import BlueprintTools as B
root=Path(u.Paths.project_dir()).resolve()
out=root/'Outputs/ClientHomeOrganization'
moves=json.loads((out/'moves.json').read_text())
e=u.get_editor_subsystem(u.EditorAssetSubsystem)
r=u.AssetRegistryHelpers.get_asset_registry()
r.search_all_assets(True)
opts=u.AssetRegistryDependencyOptions(include_soft_package_references=True,include_hard_package_references=True,include_searchable_names=False,include_soft_management_references=True,include_hard_management_references=True)
refs=set()
for old,new in moves.items():
    assert e.does_asset_exist(old),old
    assert not e.does_asset_exist(new),new
    refs.update(str(x) for x in r.get_referencers(old,opts))
# Load the level and all referencers so rename updates their object references.
assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(next(k for k in moves if '/Maps/' in k))
loaded={p:u.load_asset(p) for p in refs|set(moves)}
assert all(loaded.values())
rename_data=[u.AssetRenameData(loaded[old],new.rsplit('/',1)[0],new.rsplit('/',1)[1]) for old,new in moves.items()]
assert u.AssetToolsHelpers.get_asset_tools().rename_assets(rename_data),'Batch rename failed'
done=list(moves.values())
(out/'move_progress.json').write_text(json.dumps(done,indent=2))
for old,obj in loaded.items():
    if isinstance(obj,u.Blueprint):
        B.compile_blueprint(obj)
        assert obj.get_editor_property('status')==u.BlueprintStatus.BS_UP_TO_DATE,obj.get_path_name()
    assert e.save_loaded_asset(obj,False),obj.get_path_name()
r.search_all_assets(True)
# Saved packages must no longer depend on any old location before redirector removal.
stale=[(str(a.package_name),str(d)) for a in r.get_assets_by_path('/Game',True) if str(a.asset_class_path.asset_name)!='ObjectRedirector' for d in (r.get_dependencies(a.package_name,opts) or []) if str(d) in moves]
(out/'references_after_move.json').write_text(json.dumps(stale,indent=2))
assert not stale,stale
redirectors=[]
for old in moves:
    data=e.find_asset_data(old)
    if data.is_valid():
        assert str(data.asset_class_path.asset_name)=='ObjectRedirector',old
        assert e.delete_asset(old),old
        redirectors.append(old)
(out/'result.json').write_text(json.dumps({'moved':len(done),'saved_referencers':len(loaded),'redirectors_removed':len(redirectors),'stale_references':stale},indent=2))
