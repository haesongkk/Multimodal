"""Organize the supplied DetectiveOffice content through Unreal asset APIs."""
from pathlib import Path
import unreal as u,json,traceback
out=Path('D:/Multimodal/Outputs/DetectiveOfficeImport')
def progress(stage,**kw): (out/'progress.json').write_text(json.dumps(dict(stage=stage,**kw),indent=2))
try:
 data=json.loads((out/'inspection.json').read_text())
 e=u.get_editor_subsystem(u.EditorAssetSubsystem)
 r=u.AssetRegistryHelpers.get_asset_registry()
 assets={}
 for i,row in enumerate(data['assets']):
  p=row['path']; progress('loading',index=i,path=p)
  obj=u.load_asset(p)
  if not obj: raise RuntimeError('Failed to load '+p)
  assets[p]=obj
 media=assets['/Game/movie/MS_Video']
 info={'video_path':media.get_editor_property('file_path'),'maps':{}}
 for p,obj in assets.items():
  if isinstance(obj,u.World):
   ws=obj.get_world_settings()
   info['maps'][p]={'game_mode':str(ws.get_editor_property('default_game_mode'))}
 (out/'source_details.json').write_text(json.dumps(info,indent=2))
 moves={}
 for p in assets:
  if p.startswith('/Game/DetectiveOffice/'):
   dst=p.replace('/Game/DetectiveOffice/','/Game/ExternalAssets/DetectiveOffice/',1)
  elif p.startswith('/Game/movie/') or p.startswith('/Game/BlankDefault/'):
   dst='/Game/ExternalAssets/DetectiveOffice/'+p[6:]
  else: dst='/Game/ExternalAssets/DetectiveOffice/Maps/'+p[6:]
  assert not e.does_asset_exist(dst),dst
  moves[p]=dst
 (out/'moves.json').write_text(json.dumps(moves,indent=2))
 progress('renaming',count=len(moves))
 assert u.AssetToolsHelpers.get_asset_tools().rename_assets([u.AssetRenameData(assets[p],d.rsplit('/',1)[0],d.rsplit('/',1)[1]) for p,d in moves.items()]),'Rename failed'
 progress('saving')
 from editor_toolset.toolsets.blueprint import BlueprintTools
 compiled=[]
 for p,obj in assets.items():
  if isinstance(obj,u.Blueprint):
   BlueprintTools.compile_blueprint(obj)
   compiled.append({'path':obj.get_path_name(),'status':str(obj.get_editor_property('status'))})
  assert e.save_loaded_asset(obj,False),obj.get_path_name()
 (out/'compile.json').write_text(json.dumps(compiled,indent=2))
 r.scan_paths_synchronous(['/Game/ExternalAssets/DetectiveOffice'],True)
 opts=u.AssetRegistryDependencyOptions(include_soft_package_references=True,include_hard_package_references=True)
 stale=[(d,str(dep)) for d in moves.values() for dep in (r.get_dependencies(d,opts) or []) if str(dep) in moves]
 (out/'references_after_move.json').write_text(json.dumps(stale,indent=2))
 progress('organized',count=len(moves),stale_references=stale)
except Exception:
 progress('error',traceback=traceback.format_exc())
 raise
