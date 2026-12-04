"""Local editor mailbox for DetectiveOffice integration and verification."""
import unreal as u,json,traceback
from pathlib import Path
out=Path('D:/Multimodal/Outputs/DetectiveOfficeIntegration')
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
 except Exception:(out/'job_status.txt').write_text(traceback.format_exc())
_handle=u.register_slate_post_tick_callback(run_job)
(out/'bridge_ready.txt').write_text('ready')
