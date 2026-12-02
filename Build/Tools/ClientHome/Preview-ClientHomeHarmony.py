"""Open the retained Harmony map using the running editor bridge."""
import sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'Outputs/ClientHomeLinear'))
from mcp_client import call

style = 'Harmony'
if len(sys.argv)>1 and sys.argv[1]!='Harmony':
    raise SystemExit('Only LV_ClientHome_Harmony is retained in this project.')
call('call_tool', {'toolset_name':'EditorToolset.EditorAppToolset','tool_name':'StopPIE','arguments':{}})
done = ROOT / 'Outputs/ClientHomeHarmony/preview_ready.txt'
token = str(time.time_ns())
code = "import unreal as u\nfrom pathlib import Path\nassert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level('/Game/Multimodal/90_Sandbox/Maps/ClientHome/LV_ClientHome_" + style + "')\nPath(" + repr(str(done)) + ").write_text(" + repr(token) + ")\n"
(ROOT / 'Outputs/ClientHomeLinear/job.py').write_text(code, encoding='utf-8')
for _ in range(120):
    if done.exists() and done.read_text() == token:
        break
    time.sleep(.5)
else:
    raise RuntimeError('Map load timed out; check editor bridge job_status.txt')
print(call('call_tool', {'toolset_name':'EditorToolset.EditorAppToolset','tool_name':'StartPIE',
    'arguments':{'options':{'bSimulate':False,'playMode':'PlayMode_InEditorFloating','warmupSeconds':0}}}))
