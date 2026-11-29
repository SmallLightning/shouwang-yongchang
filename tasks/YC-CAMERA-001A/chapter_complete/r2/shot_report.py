from pathlib import Path
import csv
r=Path(__file__).resolve().parent
def samples(mode):
 f=next((r/'evidence').glob(mode+'-*/shots.csv'))
 return list(csv.DictReader(f.open(encoding='utf-8')))
allshots=samples('paceFinal');intro=samples('filmFinal')
descriptions=[
 '未来总景先交代封闭城门和外墙。保留画面右侧退路，随后转到门扇。','在门边横移，观众先看见变化来自门内，再看主角失去支撑。','固定一侧的中景同时看见膝、上身与地面的接触。倒地后停留到 BODY_STILL。','从同侧收至胸前残时玉，留出脸和肩，避免切断人物和玉的关系。','移回城门，残时玉释放后让门和碎片倒转。','以胸前玉光结束未来时段，硬切到安静河面。','水面与系泊船交代方向，只横移半个船位。昏迷呼吸已经播放。','停在船家工作侧，手停下、转头，看向席垫。船缆声音占位。','河埠同侧低机位。先等船家靠近，再看主角手指、眼睑、撑掌、站起。注视点根据实际头高抬升。','双人同框建立视线轴，站稳后才开始问候。','从主角肩旁看船家指路。保留两人之前的左右关系。','双人机位停住，等待玩家选择。','跨桥只保留自由探索。首次桥头见闻走路即见，I 可驻足。','先从入口外认出宗祠的位置，随后进入门前视角。','以门槛和屋檐连接室外与室内。','主厅两人同框，王沛看向听话者。','切至王氏人物反打，停在说话者一侧。','王德转身指向队列，交代下一步要去的地方。','从阵列侧面看立枪与木架，小幅平移，不绕到队列背后。','在战后桥北集合点看回报，再拉远，声音留白。','结尾视线落在未来勘察空地，此处仍是1556开放聚落。','一般办事人只保留一个短中景。同地听讯和练弓连续对话省略此镜。']
out=['# R2 第一章镜头核对','数据取自最终序章原生帧与三日原速运行。坐标使用世界 X、Y、Z，单位 H。表中为每镜最早稳定采样与结束前采样，完整运动轨迹见对应 evidence 目录的 shots.csv。','', '|镜号|意图与衔接|时长 s|实测机位 起 → 末|末注视点|主角片段|静音 cue|','|---|---|---:|---|---|---|---|']
for i,desc in enumerate(descriptions,1):
 rows=[x for x in (intro if i<=12 else allshots) if x['shot']==f'{i:02}' and float(x['shot_s'])>.055]
 if i==22 and rows:rows=[x for x in rows if x['step']==rows[0]['step']]
 if not rows:out.append(f'|{i:02}|{desc}|—|玩家控制|—|Walk / Run|环境事件|');continue
 first,last=rows[0],rows[-1]
 def xyz(row,p):return '/'.join(f"{float(row[p+'_'+k]):.2f}" for k in 'xyz')
 out.append('|%02d|%s|%s|%s → %s|%s|%s|%s|'%(i,desc,last['duration_s'],xyz(first,'eye'),xyz(last,'eye'),xyz(last,'target'),', '.join(dict.fromkeys(x['clip'] for x in rows)),last['silent_cue']))
out+=['','两机位端点以三次平滑插值连接。第 09 镜增加头部高度跟随，第 12 镜在末端等玩家回应。跳过与自然结束都调用同一导演收尾，恢复保存的轨道角、距离、焦点、输入与角色逻辑位置。','',
'探索采用 52° FOV，默认距离 3.9H、俯角 0.275 rad、焦点高度 0.72H。行走时焦点最多向前 0.36H。停止转镜 2.05 秒且人物仍在移动时才逐渐回正，回正衰减率为每秒 0.95。屋檐和墙体保持五条探测射线，世界地图与碰撞数据沿用 R1。']
(r/'SHOT_LIST.md').write_text('\n\n'.join(out[:2])+'\n'+'\n'.join(out[2:])+'\n','utf-8')
