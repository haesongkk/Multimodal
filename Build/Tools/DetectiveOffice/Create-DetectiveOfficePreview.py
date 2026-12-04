"""Save a playable preview using SaveMap, avoiding in-memory World duplication."""
import unreal as u,json,traceback
from pathlib import Path
out=Path('D:/Multimodal/Outputs/DetectiveOfficeImport')
def create_preview():
 w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
 assert w.get_path_name().startswith('/Game/ExternalAssets/DetectiveOffice/Maps/Team_eun_DetectiveOffice')
 dst='/Game/Multimodal/90_Sandbox/Maps/DetectiveOffice/LV_DetectiveOffice_Preview'
 w.get_world_settings().set_editor_property('default_game_mode',u.GameModeBase.static_class())
 assert u.EditorLoadingAndSavingUtils.save_map(w,dst)
 u.EditorLevelLibrary.set_level_viewport_camera_info(u.Vector(1298.44,278.32,160),u.Rotator(0,0,0))
 (out/'preview.json').write_text(json.dumps({'map':dst,'game_mode':'/Script/Engine.GameModeBase'},indent=2))
try: create_preview()
except Exception: (out/'preview_error.txt').write_text(traceback.format_exc()); raise
u.EditorPythonScripting.set_keep_python_script_alive(True)
_seen=0
def run_job(dt):
 global _seen
 p=out/'job.py'
 if not p.exists() or p.stat().st_mtime_ns==_seen:return
 _seen=p.stat().st_mtime_ns
 try:
  exec(compile(p.read_text(encoding='utf-8-sig'),str(p),'exec'),{'u':u,'out':out})
  (out/'job_status.txt').write_text('OK '+str(_seen))
 except Exception: (out/'job_status.txt').write_text(traceback.format_exc())
_handle=u.register_slate_post_tick_callback(run_job)
