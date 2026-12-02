"""Encode native Dora TGA sequences at their 30 Hz simulation clock with a licensed project music mix."""
from pathlib import Path
import csv, subprocess, json, re, sys, hashlib
import imageio_ffmpeg
root=Path(__file__).resolve().parent
project=root.parents[3]
review=root/'review'
review.mkdir(exist_ok=True)
take=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else max((p for p in (root/'evidence').glob('v6Film-*') if (p/'result.log').exists() and (p/'result.log').read_text().startswith('true')),key=lambda p:p.stat().st_mtime)
rows=list(csv.DictReader((take/'clips.csv').open()))
crowd=max((p for p in (root/'evidence').glob('v6Crowd-*') if (p/'result.log').exists() and (p/'result.log').read_text().startswith('true')),key=lambda p:p.stat().st_mtime)
import os
edit=take/'edit-frames';edit.mkdir(exist_ok=True);ordered=[];cursor=0
for row in rows:
 segments=[(row['scene'],take,int(row['first']),int(row['last']))]
 if row['scene']=='water':
  water=max((p for p in (root/'evidence').glob('v6WaterFilm-*') if (p/'result.log').is_file() and (p/'result.log').read_text().startswith('true')),key=lambda p:p.stat().st_mtime)
  segments=[('water',water,1,162)]
 if row['scene']=='affinity':segments.append(('crowd',crowd,1,120))
 for label,folder,first,last in segments:
  begin=cursor+1
  for i in range(first,last+1):
   cursor+=1;dest=edit/f'f{cursor:05}.tga'
   source=folder/f'f{i:05}.tga'
   if dest.exists() and not os.path.samefile(source,dest):dest.unlink()
   if not dest.exists():os.link(source,dest)
  ordered.append(dict(scene=label,first=begin,last=cursor))
rows=ordered
duration=cursor/30
assert 60<=duration<=90
ff=imageio_ffmpeg.get_ffmpeg_exe()
titles={
'jade':('守望 · 永昌','一枚残玉，将你带回嘉靖年间的水乡。'),
'guide':('在内弯码头醒来','跟老船家说说话，沿着河埠认识乡亲。'),
'formation':('乡勇成营','刀盾、长枪、弓手与支援连，由你编入同一营。'),
'sunset':('烽火乡关','落日越过街市，急报从河岸传来。'),
'wangde':('共守一乡','王德带来敌情，乡亲开始为防守做准备。'),
'water':('踏水而行','脚下涟漪散开，从水面赶往彼岸。'),
'affinity':('因地布阵','主陆路稳阵，侧翼压制，水关截击。'),
'crowd':('百人守堡','三营集结侧翼，其他防区与水关仍在同一战场内推进。'),
'support':('众志成城','鼓手催进，医护照应，工兵投罐，乡兵齐射。'),
'orders':('一令驰援','展开战略图，以 0.35 倍战场时钟调兵。'),
'alarm':('水关告急','敌占读条仍可挽回。'),
'sabre':('赤帜临阵','辨认刀势，避开红色危险区。'),
'execution':('破阵','击破架势，抓住反击的一瞬。'),
'night':('灯火永昌','战后回到庭院，等街市的灯亮起。'),
'kitchen':('永昌小馆','一畦青菜，一席乡味。'),
'serve':('热菜上桌','黄金火候烹出珍品，乡邻留下酬金与好评。'),
'court':('守望 · 永昌','家园与记忆，留给仍在这里的人。')}
def stamp(x):
 n=round(x*100);return f'{n//360000}:{n//6000%60:02d}:{n//100%60:02d}.{n%100:02d}'
ass='''[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Title,Microsoft YaHei,48,&H00D7EDFF,&H00FFFFFF,&H0034231C,&H701C1610,-1,0,0,0,100,100,4,0,1,2,1,1,90,60,157,1
Style: Text,Microsoft YaHei,25,&H00EBF3F5,&H00FFFFFF,&H0034231C,&H701C1610,0,0,0,0,100,100,1,0,1,1,1,1,92,60,119,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
'''
for row in rows:
 a,b=(int(row['first'])-1)/30,int(row['last'])/30
 head,body=titles[row['scene']]
 for style,line in [('Title',head),('Text',body)]:
  ass+=f'Dialogue: 0,{stamp(a+.12)},{stamp(b-.1)},{style},,0,0,0,,{{\\fad(180,160)}}{line}\n'
(take/'trailer.ass').write_text(ass,encoding='utf-8-sig')
music=project/'tasks/YC-AUDIO-001A/music'
town=music/'MUS_THEME_WATER_TOWN.wav';battle=music/'MUS_THEME_BATTLE_high.wav'
edges={r['scene']:(int(r['first'])-1)/30 for r in rows}
first,last=edges['affinity'],edges['night']
times=[first+1,last-first+2,duration-last+1]
mix=';'.join(f'[{j+1}:a]aresample=48000,atrim=duration={t:.4f},asetpts=PTS-STARTPTS[a{j}]' for j,t in enumerate(times))
mix+=';[a0][a1]acrossfade=d=2:c1=tri:c2=tri[x];[x][a2]acrossfade=d=2:c1=tri:c2=tri,loudnorm=I=-16:TP=-1.5:LRA=9,aresample=48000,afade=t=out:st='+str(duration-1.25)+':d=1.25[a]'
out=review/'v6-competition-trailer.mp4'
args=[ff,'-y','-hide_banner','-loglevel','error','-framerate','30','-start_number','1','-i','edit-frames/f%05d.tga']
for wav in [town,battle,town]:args+=['-stream_loop','-1','-i',str(wav)]
args+=['-filter_complex',mix,'-map','0:v','-map','[a]','-vf','subtitles=trailer.ass','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p','-threads','5','-c:a','aac','-b:a','192k','-t',str(duration),'-movflags','+faststart',str(out)]
subprocess.run(args,cwd=take,check=True)
probe=subprocess.run([ff,'-hide_banner','-i',str(out),'-vn','-af','volumedetect','-f','null','-'],capture_output=True,encoding='utf-8',errors='replace',check=True).stderr
assert '1920x1080' in probe and '30 fps' in probe and 'Audio: aac' in probe and '48000 Hz' in probe
peak=float(re.search(r'max_volume:\s*([-.\d]+) dB',probe)[1]);assert -10<peak<-.1
(review/'trailer-verification.txt').write_text('\n'.join(line for line in probe.splitlines() if any(token in line for token in ['Duration:','Stream #0:','mean_volume:','max_volume:']))+'\n'+f'{int(rows[-1]["last"])} native frames; {duration:.2f}s; music postmix, no recorded microphone or PID sound.\n'+'\n'.join(f'{p.name} {hashlib.sha256(p.read_bytes()).hexdigest()}' for p in [town,battle]),encoding='utf-8')
