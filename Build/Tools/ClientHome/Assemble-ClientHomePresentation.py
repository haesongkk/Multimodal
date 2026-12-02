"""Trim the real capture and create timed Korean narration subtitles."""
import json,subprocess,re
from pathlib import Path
import imageio_ffmpeg
root=Path(__file__).resolve().parents[3]
out=root/'Outputs/ClientHomePresentation'
out.mkdir(parents=True,exist_ok=True)
run=json.loads((out/'external_result.json').read_text(encoding='utf-8'))
timing=json.loads((out/'capture_timing.json').read_text(encoding='utf-8'))
narration=json.loads((root/'SourceAssets/Data/ClientHome/PresentationNarration.json').read_text(encoding='utf-8'))
assert run['error'] is None,run['error']
events={e['shot']:e for e in run['events'] if 'shot' in e}
offset=max(0,run['wall_start']-timing['start'])
duration=run['duration']
ff=imageio_ffmpeg.get_ffmpeg_exe()
def runff(args,log):
 with (out/log).open('wb') as f:subprocess.run([ff,'-y']+args,stdout=f,stderr=f,check=True)
raw=out/'ClientHome_CaptureRaw.mp4'
clean=out/'ClientHome_Play.mp4'
if not clean.exists() or (raw.exists() and clean.stat().st_mtime<raw.stat().st_mtime):
 if not raw.exists():raise FileNotFoundError('Record ClientHome_CaptureRaw.mp4 first.')
 runff(['-ss',str(offset),'-i',str(out/'ClientHome_CaptureRaw.mp4'),'-t',str(duration),'-vf','fps=30','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'ClientHome_Play.mp4')],'encode_clean.log')
def stamp(t):
 ms=round(t*1000);return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'
srt=[];script=['의뢰인의 집 - 직접 녹음용 나레이션','영상: ClientHome_Play.mp4','합성음성 미포함. 아래 구간에 맞춰 직접 녹음한 음성을 삽입하세요.','']
def boundary(item):return max(0,events[item['key']]['t']-.5+item.get('offset',0))
for i,item in enumerate(narration):
 start=0 if i==0 else boundary(item)
 end=boundary(narration[i+1]) if i+1<len(narration) else duration
 sentences=re.split(r'(?<=[.!?])\s+',item['text']);weight=sum(map(len,sentences))
 at=start
 for sentence in sentences:
  to=at+(end-start)*len(sentence)/weight
  words=sentence.split();lines=['']
  for word in words:
   if len(lines[-1])+len(word)>37:lines.append(word)
   else:lines[-1]+=(' ' if lines[-1] else '')+word
  srt.append(f'{len(srt)+1}\n{stamp(at)} --> {stamp(to)}\n'+ '\n'.join(lines)+'\n');at=to
 item['start']=start;item['end']=end
 script.extend([f"{stamp(start)} ~ {stamp(end)} | {item['title']}",item['text'],''])
(out/'ClientHome_KO.srt').write_text('\n'.join(srt),encoding='utf-8-sig')
(out/'ClientHome_Narration.txt').write_text('\n'.join(script),encoding='utf-8-sig')
(out/'narration_timed.json').write_text(json.dumps(narration,ensure_ascii=False,indent=2),encoding='utf-8')
# Place subtitles below the unmodified game viewport so they never cover the HUD.
vf="pad=1280:816:0:0:color=0x15191C,subtitles=ClientHome_KO.srt:force_style='FontName=Malgun Gothic,FontSize=11,PrimaryColour=&H00FFFFFF,OutlineColour=&H0015191C,BorderStyle=1,Outline=1,Shadow=0,MarginV=6,Alignment=2'"
with (out/'encode_subtitles.log').open('wb') as f:
 subprocess.run([ff,'-y','-i','ClientHome_Play.mp4','-vf',vf,'-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart','ClientHome_Play_Subtitled.mp4'],cwd=out,stdout=f,stderr=f,check=True)
(out/'delivery_metadata.json').write_text(json.dumps({'duration':duration,'offset':offset,'count':run['count'],'subtitle_entries':len(srt)},indent=2),encoding='utf-8')
print('ASSEMBLY_COMPLETE',duration,len(srt))
