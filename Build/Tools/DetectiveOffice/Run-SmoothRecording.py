import subprocess,time,json,shutil
from pathlib import Path
import imageio_ffmpeg
root=Path('D:/Multimodal');out=root/'Outputs/DetectiveOfficeRecording';ff=imageio_ffmpeg.get_ffmpeg_exe()
(out/'smooth_status.txt').write_text('waiting')
cmd=[ff,'-y','-hide_banner','-f','lavfi','-i','ddagrab=framerate=30:draw_mouse=0','-vf','hwdownload,format=bgra,crop=2474:1392:44:0,scale=1280:720','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',str(out/'SmoothRaw.mp4')]
with (out/'smooth_capture.log').open('w') as log:
 start=time.time();proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=log,stderr=log)
 time.sleep(1)
 if proc.poll() is not None:raise RuntimeError('Capture failed')
 shutil.copyfile(root/'Build/Tools/DetectiveOffice/Route-SmoothRecording.py',root/'Outputs/DetectiveOfficeIntegration/job.py')
 deadline=time.time()+160
 while time.time()<deadline:
  status=(out/'smooth_status.txt').read_text()
  if status=='complete' or 'Traceback' in status:break
  time.sleep(.25)
 proc.communicate(b'q',timeout=20)
 if status!='complete':raise RuntimeError(status)
 time.sleep(1)
 data=json.loads((out/'smooth_route.json').read_text());offset=data['start']-start
 subprocess.run([ff,'-y','-hide_banner','-ss',str(offset),'-i',str(out/'SmoothRaw.mp4'),'-i',str(out/'SmoothAudio.wav'),'-t',str(data['duration']),'-c:v','libx264','-preset','fast','-crf','18','-c:a','aac','-b:a','192k','-movflags','+faststart',str(out/'DetectiveOffice_Playthrough_Smooth.mp4')],stdout=log,stderr=log,check=True)
(out/'smooth_done.txt').write_text('complete')
