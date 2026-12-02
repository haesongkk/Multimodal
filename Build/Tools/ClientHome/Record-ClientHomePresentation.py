"""Record the supplied desktop rectangle containing PIE (requires desktop access)."""
import subprocess,time,json,sys
from pathlib import Path
import imageio_ffmpeg
root=Path(__file__).resolve().parents[3]
out=root/'Outputs/ClientHomePresentation'
out.mkdir(parents=True,exist_ok=True)
if len(sys.argv)!=3:raise SystemExit('Usage: Record-ClientHomePresentation.py LEFT TOP')
result=out/'external_result.json'
previous=result.stat().st_mtime_ns if result.exists() else 0
log=(out/'capture_ffmpeg.log').open('wb')
cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-y','-f','gdigrab','-framerate','30','-draw_mouse','0','-offset_x',sys.argv[1],'-offset_y',sys.argv[2],'-video_size','1280x720','-i','desktop','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'ClientHome_CaptureRaw.mp4')]
start=time.time()
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
time.sleep(2)
if proc.poll() is not None:raise RuntimeError('Capture process failed; inspect capture_ffmpeg.log')
capture=root/'Build/Tools/ClientHome/Capture-ClientHomePresentation.py'
(root/'Outputs/ClientHomeLinear/job.py').write_text("CH_TAKE='external'\nexec(compile(open("+repr(str(capture))+",encoding='utf-8').read(),'Capture-ClientHomePresentation.py','exec'))\n",encoding='utf-8')
while time.time()-start<190:
 if proc.poll() is not None:break
 if result.exists() and result.stat().st_mtime_ns!=previous:break
 time.sleep(.25)
time.sleep(.8)
if proc.poll() is None:proc.communicate(b'q',timeout=30)
log.close()
(out/'capture_timing.json').write_text(json.dumps({'start':start,'end':time.time(),'returncode':proc.returncode}),encoding='utf-8')
print('CAPTURE_FINISHED',proc.returncode,flush=True)
