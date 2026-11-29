"""Apply the current R1 evidence to the internal handoff. Re-running replaces only the R1 section."""
import csv,hashlib,json,re,statistics as stat,subprocess
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from rework_media import R,O,recent,frames
P=R.parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def link(p):
    return p.relative_to(P).as_posix()
def section(file,body):
    path=P/file;old=path.read_text(encoding='utf-8-sig') if path.exists() else ''
    begin='<!-- R1_RESULT -->';end='<!-- /R1_RESULT -->'
    block=begin+'\n'+body.strip()+'\n'+end
    if begin in old:old=re.sub(re.escape(begin)+'.*?'+re.escape(end),lambda _:block,old,flags=re.S)
    else:old=old.rstrip()+'\n\n'+block
    path.write_text(old.rstrip()+'\n',encoding='utf8')
def write(f,s): (P/f).write_text(s.strip()+'\n',encoding='utf8')
def table(header,rows):
    return '| '+' | '.join(header)+' |\n|'+'|'.join('---' for _ in header)+'|\n'+'\n'.join('| '+' | '.join(str(v) for v in row)+' |' for row in rows)
def savecsv(path,rows):
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def metrics(rows,col):
    a=np.array([float(r[col]) for r in rows]);return [round(1000/a.mean(),2),round(np.quantile(a,.95),2),round(np.quantile(a,.99),2),round(np.median([int(r['draw_calls']) for r in rows])),round(np.max([int(r['triangles']) for r in rows]))]
def run():
    checks=['auditHD','auditFHD','auditQHD','branchTest','continueTest','campaignTest','interiors','villageTest','introLive','qualityReel','qualityUiHD','qualityUiFHD','qualityUiQHD','qualityHD','qualityFHD','qualityQHD','battleTest','battleFilm','chapterUITest']
    ev={k:recent(k) for k in checks}
    if any((p/'perf.csv').exists() and (p/'result.log').exists() for p in (R/'evidence').glob('qualityRepeatFHD-*')):
        ev['qualityRepeatFHD']=recent('qualityRepeatFHD')
    if (O/'chapter-4x-silent.mp4').is_file():
        ev['chapterFilm']=recent('chapterFilm')
    def evidence(k,leaf='chapter.log'):return '['+k+']('+link(ev[k]/leaf)+')'
    base=R/'evidence/battleTest-6c42a9f7'
    perf=[]
    def collect(title,rows,col,folder):
        fps,p95,p99,calls,tri=metrics(rows,col)
        mem=round(max(int(r['working_bytes']) for r in frames(folder,'memory.csv'))/2**20,1) if (folder/'memory.csv').exists() else '未记录'
        return dict(condition=title,samples=len(rows),worst_ms=round(max(float(q[col]) for q in rows),2),fps=fps,p95_ms=p95,p99_ms=p99,draw_calls_median=calls,triangles_max=tri,peak_working_MiB=mem,enemy_visible='—' if 'visible_enemy' not in rows[0] else max(int(r['visible_enemy']) for r in rows),defenders_visible='—' if 'defenders' not in rows[0] else max(int(r['defenders']) for r in rows),source=link(folder/'perf.csv'))
    for title,folder in [('原报告 HD',P/'evidence/battleTest-b5def6ff'),('改前复现 HD',base),('改后同脚本 HD',ev['battleTest'])]:
        perf.append(collect(title,frames(folder,'perf.csv'),'ms',folder))
    for mode in ('HD','FHD','QHD'):
        f=ev['quality'+mode];r=frames(f,'perf.csv')
        for view in ('low','middle','high'):
            for wave,label in [('1','满编首波'),('3','第三波')]:
                part=[x for x in r if x['view']==view and x['wave']==wave]
                assert len(part)==120
                perf.append(collect(mode+' '+label+' '+view,part,'wall_ms',f))
    repeatInfo=''
    if 'qualityRepeatFHD' in ev:
        f=ev['qualityRepeatFHD'];rr=[x for x in frames(f,'perf.csv') if x['view']=='low' and x['wave']=='3']
        res=collect('FHD 第三波 low 独立重启复验',rr,'wall_ms',f);perf.append(res)
        repeatInfo=f'同配置独立重启后测得 {res["fps"]:.2f} FPS，P99 {res["p99_ms"]:.2f} ms。'
    savecsv(O/'performance.csv',perf)
    summ=table(['测试','FPS','P95 ms','P99 ms','绘制调用中位','最大三角数','进程峰值 MiB'],[[d[k] for k in ('condition','fps','p95_ms','p99_ms','draw_calls_median','triangles_max','peak_working_MiB')] for d in perf])
    walk=frames(ev['auditFHD'],'walk.csv');indoor=frames(ev['interiors'],'interiors.csv');assert len(walk)==12 and len(indoor)==6 and all(x['result']=='pass' for x in indoor)
    native=ev['qualityReel'];sites=frames(native,'plates.csv');assert len(sites)==32
    b=ev['battleFilm'];browser=json.loads((b/'web-checks.json').read_bytes());pages=json.loads((ev['chapterUITest']/'ui-checks.json').read_bytes())
    assert browser[-1][0]=='native report closed' and pages[-1][0]=='return to title'
    assets=list(csv.DictReader((P/'ASSET_REPLACEMENT_MANIFEST.csv').open(encoding='utf-8-sig')));cues=list(csv.DictReader((P/'AUDIO_CUE_PLACEMENT.csv').open(encoding='utf-8-sig')))
    assert len(assets)==len({r['logical_id'] for r in assets}) and all(sha(P/r['source_path'])==r['sha256'] for r in assets)
    assert len(cues)==len({r['cue_id'] for r in cues}) and {r['status'] for r in cues}=={'reserved','silent_placeholder'}
    from collections import Counter
    states=Counter(r['replacement_acceptance_status'] for r in assets);audio=Counter(r['status'] for r in cues)
    s=(ev['campaignTest']/'chapter.log').read_text(encoding='utf8')
    settle=next(x for x in s.splitlines() if x.startswith('ending wounded='))
    assert 'title and continue restored chapter ending' in s and '5 waves played' in settle
    clips=json.loads((R/'hero/CLIPS.json').read_bytes())
    clipNames=', '.join(x['clip'] for x in clips)
    old=R/'delivery'
    thumbs=[]
    for key in ('dock','market','yard','smith'):
        f1=old/(key+'.png');f2=ev['auditFHD']/(key+'-follow.tga')
        with Image.open(f1) as a,Image.open(f2) as d:
            for im in (a,d):
                im=im.convert('RGB');im.thumbnail((450,254));thumbs.append((key,im))
    spread=Image.new('RGB',(900,4*275),'#ECE9E2');dr=ImageDraw.Draw(spread)
    for i,(key,img) in enumerate(thumbs):
        x=i%2*450;y=i//2*275;spread.paste(img,(x,y));dr.text((x+4,y+253),('baseline  ' if i%2==0 else 'R1  ')+key,fill='black')
    spread.save(O/'follow-comparison.jpg',quality=90)
    interiorList='、'.join(x['building'] for x in indoor)
    buildings=json.loads((P.parent/'YC-012A/ASSET_CONTRACT.json').read_bytes())['buildings']
    lookup={x['building']:x for x in indoor}
    audit=[]
    for id,bld in buildings.items():
        r=lookup.get(id,{})
        audit.append(dict(building=id,center_XZ=json.dumps(bld['center']),size_WHD=json.dumps(bld['WHD']),opening_WH=json.dumps(bld['opening']),doorStand_XZ=json.dumps(bld['doorStand']),threshold_XZ=json.dumps(bld['threshold']),facing=bld['facing'],plinth_H=bld['profile']['plinth'],roof_socket=json.dumps(bld.get('roofSocket')),collision='MAP007 contract '+id,interior_runtime=r.get('result','本轮未逐栋测试'),roof_alpha=r.get('roof_alpha',''),evidence=link(ev['interiors']/'interiors.csv') if r else ''))
    savecsv(O/'buildings.csv',audit)
    issues=[
    ['P0','场景地表与路缘','从码头沿岸走到石桥并回望。旧 Follow 中地面均一。','表面缺少尺度纹理，原地表未反映路网与房屋。','build_quality.py、district_ground.py、quality_landscape.py','同点 Follow 原图与完整走图','follow-comparison.jpg / walk.csv','技术通过，地图边缘与空地仍待美术审阅'],
    ['P0','码头／街市','旧码头仅见简易船板；看摊面、换至摊后观察。','泊位、铺面与生活道具缺少独立结构。','moored-skiff、dock-stairs-net-lines、market-*-wares','检查船沿/座板/桨、栈桥台阶与固定摊位，复走主路','skiff-close.png / market-trade-close.png','可复现；主线入口距铺面仍有空地'],
    ['P0','田仓／铁匠铺','进入库房和炉边，检查同一机位近远层。','原占位较大、工作台缺功能物。','farm-crops-irrigation、granary-stocks、smith-chimney-bellows','田垄、作物、粮筐、炉/砧及过门复验','crop-row-wide.png / forge-work-wide.png / interiors.csv','粮仓部分筐被原家具挡住，非全角度可见'],
    ['P0','宗祠／校场／勘察区','从门前看宗祠，进入室内；随后前往校场和勘察地。','住宅与礼制建筑轮廓接近；训练地缺少人员尺度。','屋瓦、檐下柱梁、文书、训练架列队、survey-canvas','原生广角及近景、入室开合','ancestral-wide.png / hall-table-wide.png / yard-wide.png / survey-close.png','仍为灰模；勘察区保持开放'],
    ['P0','镜头穿遮与对话','沿门框进出、绕桥；对比宗祠镜16与17。','旧反打把王沛移回室外锚；近墙隐藏阈值过硬。','CamCampaign.lua、game.lua、QualityVillage.lua','同室反打、平滑恢复、实体门及屋顶淡出','hall-silent.mp4 / interiors.csv','六处入室通过；未穷举21栋及任意视角'],
    ['P0','船家／主角','重看码头07–12，检查整缆、察觉、回身和问答。','旧静态方块代理与主角缺少表演对应。','QualityVillage.lua、CamCampaign.lua、ACT-R1','实机原速采样，含动作时钟、发言预览、摄影机姿态','boatman-silent.mp4 / intro-silent.mp4','船家为分件代理，四段绳随工作手方向牵引；手指接触和自然度待人工'],
    ['P0','敌我接敌／战术标注','中低机位观察攻防并点选重叠队标。','朝向固定与抽象符号难以对应接敌；重叠文本遮挡选择。','BattleField.lua、BattleTactics.lua、battle.lua','按真实接触槽驱动弓矢、枪线、盾队受压；援护、ETA、战报退出','battle-silent.mp4 / web-checks.json','通过状态回归；兵种为编队代理，远程和真实个体伤害仍简化'],
    ['P0','战斗帧时间','相同 HD 部署测试，随后第三波低中高机位。','静态几何重复提交；战斗仍更新探索显示及多余射线。','batch_battle_world.py、QualityVillage.lua、BattleTactics.lua','同一硬件与脚本前后对比，另测连续帧、峰值内存','performance.csv','仅本机当前规模；三分位和样本数见表'],
    ['P0','界面、焦点和长文本','开舆图/行囊/对话并拖镜；以长姓名命名后重开。','原窗口自动扩宽；隐藏标注影响拾取；跨页快捷键争用。','CamChapterPanel.lua、CamCampaignRun.lua、battle-adapter.js','42字姓名、三档焦点、原型DOM点击回传原生状态','qualityUi*/、ui-checks.json、battle-ui-silent.mp4','界面为原型与原生宿主联调；未做真人可读性打分'],
    ['P0','资产与静音事件','比对实例路径与实际加载件；空音频映射检查。','旧登记缺少替换验收状态；connected易被误读。','quality_manifest.py、ChapterAudioRouter.lua、register_chapter.py','逐源 SHA256 重算、唯一ID、演出与战斗日志','两份 CSV、chapter.log','正式音频未交付；待替换、听验'],
    ['P1','首次游玩','请新玩家从标题无攻略游玩。','自动输入不能衡量自主理解和节奏。','FIRST_PLAYTEST_GUIDE.md','观察者记录首次停顿、误操作、耗时','首次试玩空表','待浮风安排真人首次试玩']]
    report=fr"""# YC-CHAPTER-001-R1 第一章整改报告

**可试玩。** Dora { '1.10.2.10' } 从序章、码头命名走到第三日战后回报与结尾，另起进程读回结尾。{settle}。此行是自动路线的状态机结果，并非真人首通时间。真人首次体验、NPC 表演自然度和正式音频仍待验收。

## 启动与录像

使用 Windows PowerShell，指令见 FIRST_PLAYTEST_GUIDE.md。玩家档 chapter-player.sav 和自动测试档分开。全部改动位于任务候选，正式入口没有接线。完整三日跑图日志为 {evidence('campaignTest')}，独立进程读档为 {evidence('continueTest')}。

- [32 张机位图索引](chapter_complete/delivery_r1/regions-review.jpg)，[四区同一导航机位旧新对照](chapter_complete/delivery_r1/follow-comparison.jpg)。拼版为审阅缩略图，PNG 为真实 TGA 同尺寸转存。固定构图为摆拍，连续行走另见 {evidence('auditFHD','walk.csv')}。
- [抽帧审阅图](chapter_complete/delivery_r1/cinematic-review.jpg)、[序章与玉佩](chapter_complete/delivery_r1/intro-silent.mp4)、[船家动作及对话](chapter_complete/delivery_r1/boatman-silent.mp4)、[宗祠入场及反打](chapter_complete/delivery_r1/hall-silent.mp4)、[探索镜头操作与回正](chapter_complete/delivery_r1/orbit-silent.mp4)。
- [布阵到结算实机录像](chapter_complete/delivery_r1/battle-silent.mp4)、[Antigravity 原型与 Dora 合屏](chapter_complete/delivery_r1/battle-ui-silent.mp4)。合屏左侧为帧缓冲，右侧为 Edge 实际原型。按同机时间匹配，逐帧误差在 matched-wall.json。点击由 Playwright 执行。所有媒体均为 silent preview。

## 问题、修改与证据

{table(['级别','场景','复现','原因','修改','验证','证据','状态'],issues)}

## 运行与测量

程序化地表取原 MAP-007 道路及建筑足迹，按 12 纹素/H 生成土草过渡与接地色。独立路缘/草簇、桥栏、屋面瓦列、室内陈设和水面纹层可在新入口观察。静态组详见 quality_models/objects.json；树、建筑没有新增逻辑碰撞体。原 H 尺度、桥阶、门槛、交互触点继续使用 YC-012A 数据。逐座门洞/门前站位与室内测量见 [buildings.csv](chapter_complete/delivery_r1/buildings.csv)。
   
十区与两桥以相机相对输入连续实走 {walk[-1]['walk_h']} H；模拟 {walk[-1]['sim_seconds']} 秒。{evidence('auditHD','walk.csv')}、{evidence('auditFHD','walk.csv')}、{evidence('auditQHD','walk.csv')}。六处实测开门、走入、近墙渐隐、存读档、回到室外与关门，分别为 {interiorList}。屋顶剩余 alpha 约 0.08。其余建筑保留接口与尺寸记录。{evidence('interiors','interiors.csv')}、{evidence('villageTest')}。

战斗性能单机复测。主机报告 Intel Core Ultra 7 255HX，同时枚举 Intel Graphics 和 RTX 5090，未逐帧测量各 GPU 用时。前三行沿用同一个 BattleExercise，150 个连续帧间隔；后十八行逐机位120帧，满编首波及有减员的第三波实际开始后 1.44–3.60 模拟秒，同战况比较，通过 App.runningTime 计真实连续帧间隔。上屏帧缓冲逐次断言；没有在采样中抓屏。峰值内存为独立 Dora 进程每 500 ms 采样的工作集，含启动与全部机位。战场使用静态几何合批，动态编队、门窗及玩家逻辑独立；动态阴影关闭。整机队列与操作系统负载会影响尾部延迟。

{summ}

[战场机位对照](chapter_complete/delivery_r1/battle-framing.jpg)、[原始统计索引](chapter_complete/delivery_r1/performance.csv)。FHD 第三波低机位首次采集中出现单帧 359.95 ms，P99 达 126.73 ms。慢帧仍约 105–106 次绘制，峰值缺少 CPU/GPU 分段证据。{repeatInfo}该异常保留为间歇卡顿，持续稳帧尚待前台长时复测。没有 GPU 时间戳或逐项消融，这组对比只说明合并实施的净效果。低中高视图 PNG 的命名为 battle-HD/FHD/QHD-low/middle/high。不同机位可见代理数、三角形和每帧调用见对应 perf.csv。

## 地图、战场和 UI 的剩余质量差距

路边草木、屋顶与工作台已具备空间厚度，外围地面和远山在部分自由旋转角度仍呈灰模轮廓。室内桌案和货箱部分复用原尺度，低机位可能遮住较小道具。校场展示刚体训练动作；弓矢、枪刺、举盾由真实编队接触时钟触发，交战仍按小队和防区压力结算。缺少逐箭物理命中、每个敌兵独立 HP/格挡、全组精细动作及真实阵亡计数。波间余令、ETA、己方减员与救援分别来自实际状态机。高机位重叠优先显示选中队伍，其余小队可点击世界锚或原型队卡选择。尚待人工判断远距可读性与UI拥挤程度。

## 可复现实验

从 Windows PowerShell 进入本机候选目录执行。首次试玩只需启动第一条命令；造模及取证命令用于维护和独立复核。Dora 位于 C:/Daily_Software/Dora SSR，原灰模契约与入口按同一任务树的 ../YC-012A 相对位置读取。建模脚本使用 Python 3.12.10、NumPy 2.5.4、Pillow 13.0.0、Shapely 2.2.0 及项目既有 glTF 工具。FFmpeg 9.0.2 负责编码，Edge 与 Playwright 1.65.2 用于原型联调。生成器总种子 62711，世界地表纹理种子 146；本轮资产均为程序化制作。

```powershell
Set-Location "$env:APPDATA\IppClub\DoraSSR\守望·永昌\tasks\YC-CAMERA-001A\chapter_complete"
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\run.ps1 chapter
```

从同一目录运行 build_quality.py、batch_battle_world.py、make_hostile.py、register_chapter.py 可重新导出程序化灰模和表格。run.ps1 的 campaignTest / continueTest 必须按顺序运行。qualityReel 拍定点与剧情；qualityHD / qualityFHD / qualityQHD 采战斗帧时；qualityUiHD / qualityUiFHD / qualityUiQHD 复测 UI；verify_battle_ui.py --film 联调三波；verify_pages.py 复测探索页面。取证产生新的 evidence 子目录。rework_media.py plate movies battle interface 转存与编码，rework_report.py 生成汇总与 SHA-256。所有脚本限于本候选或任务文档。人工玩家、验收脚本和浏览器联调均使用分别命名的存档。

## 主角、音频与界面

顾溯川直接使用建模线程 ACT-R1，原件 SHA-256 为 {sha(R/'hero/GuSuchuan-ACT-R1.glb')}；缩放 0.413054415，局部脚底抬升 0.039501042 H，视觉朝向绕 Y 轴转 180°。06 镜可读胸口断环与单侧红披肩，03 镜能分辨脚尖及倒地轴向。当前模型提供 {len(clips)} 个片段：{clipNames}。船家、王氏与居民使用分件代理，和正式蒙皮分开登记。序章日志验证回溯 F41、苏醒 F39 的实际事件。对照07/08两镜时发现主角曾提前站起，现冻结现场 Wake 首帧，09镜播放同一片段；IntroLive 检查了两镜的实际片段与 elapsed。近景披肩/飘带在所有动作的穿插率未量化，手指、视线和绳结的精确接触仍需建模与表演复核。

资产表 {len(assets)} 个唯一逻辑记录，状态 {dict(states)}。可复用目录 ID 可被多个不同建筑实例引用。音频 {len(cues)} 个唯一 cue，状态 {dict(audio)}；没有实际音轨进入本轮验收。分镜进入、故事推进、脚步接触、交战、布阵和 UI 命令已区分为静音派发和预留。音频组提供授权文件后按同 ID 填入 AudioBindings.lua，并录制带系统音轨的新版本，对照对白压低、循环、淡入退出与水声密度实听。

Antigravity 战斗页面完成 {len(browser)} 项原生回传检查（{evidence('battleFilm','web-checks.json')}），探索/设置等页面 {len(pages)} 项（{evidence('chapterUITest','ui-checks.json')}）。长姓名保持全值进档，HUD 使用缩略显示；长对白按现有窗口可用宽度换行。原生三档压力测试见 {evidence('qualityUiHD')}、{evidence('qualityUiFHD')}、{evidence('qualityUiQHD')}。[长姓名、长台词与结算界面复核图](chapter_complete/delivery_r1/ui-review.jpg)。页面层次与样式仍由 Antigravity 负责。

**复核重点**　首次游玩是否能自行找到粮仓和回报点；从常用战术高度辨认真实威胁与在途部队；船家发现主角、宗祠反打和穿门过程是否顺畅。使用 FIRST_PLAYTEST_GUIDE.md 的空表。灯光、稀疏的外围背景、树冠遮挡、屋后通行空间和战场远机位的小标签仍可从人工反馈中定位具体机位。"""
    if 'chapterFilm' in ev:report+='\n\n[三日全流程四倍速回放](chapter_complete/delivery_r1/chapter-4x-silent.mp4) 来自独立进程真实 Dora 运行，按模拟时间加速，自动控制角色；首次游玩另行记录。'
    write('QUALITY_REWORK_REPORT.md',report)
    section('CHAPTER_COMPLETION_MATRIX.md',table(['R1 项目','技术证据','验收边界'],[['三日与重启',evidence('campaignTest')+' / '+evidence('continueTest'),'真人首通待验'],['地图与六处室内',evidence('auditFHD','walk.csv')+' / '+evidence('interiors','interiors.csv'),'其余15栋未逐栋进出'],['战斗及 UI',evidence('battleFilm','web-checks.json'),'实际接战为代理'],['注册与音频',f'{len(assets)} 资产 / {len(cues)} cue','正式美术、音效待审'],['第三波实测','delivery_r1/performance.csv','当前设备与实测编制']]))
    section('MAP_GREYBOX_PLAN.md','## R1 逐区结果\n\n'+table(['区域','现场核对','证据'],[(k,v,'chapter_complete/delivery_r1/'+f+'.png') for k,v,f in [('码头','船体、缆桩、网架、岸阶与船家','skiff-close'),('街市','六组摊面、连续布篷、称量及居民活动','market-trade-close'),('田地与库房','作物行、土埂、水沟、筐架','crop-row-wide'),('铁匠铺','炉口、砧、风箱、架与工具','forge-work-wide'),('宗祠','院前立面、檐下木构、内堂桌案','hall-table-wide'),('校场','弓靶、枪盾架、训练队列','yard-wide'),('桥梁','两桥坡面与岸端连接','second_bridge-wide'),('勘察空地','测量杆与临时棚','survey-wide')]])+'\n\n十区和两桥实际脚底路线见 '+evidence('auditFHD','walk.csv')+'。')
    section('SHOT_LIST.md','## R1 实机修订\n\n04/06 在 ACT-R1 的玉佩挂点回拉少量距离；07 改看真正的泊船位置，08 环绕船家，09 收到苏醒。10–12 按实际角色间距作双人、过肩与选择稳定机位。11 镜跟随靠近后的船家，验收脚本逐帧检查反打注视点。16/17 的王沛、王德留在同一内堂，结束后恢复原探索锚点。实际 wall_s、镜号、片段与姿态见 '+evidence('qualityReel','boatman.csv')+'、'+evidence('qualityReel','hall.csv')+'。')
    section('UI_FUNCTION_BINDINGS.md','## R1 验收\n\nselect_squad / select_zone / move_squad / start_wave / aid_zone / focus / exit 以原生状态确认，结果见 '+evidence('battleFilm','web-checks.json')+'。行军状态显示剩余秒数与到位计力条件；原地图范围拾取独立于文字避让。输入框、页面与镜头分开处理。\n\n交 Antigravity 复核：高机位重叠的标签、部署面板与右键拖动时的视觉关系、长对白阅读节奏。参考原图 battle-FHD-high.png 与合屏 battle-ui-silent.mp4；不更改原型布局。')
    section('BATTLE_TEST_PLAN.md','## R1 本机结果\n\n'+evidence('battleTest')+' 完成预备队行军、两令、援护、三波、离场与结算单次；'+evidence('battleFilm','web-checks.json')+' 验证原型点击。均保留波间暂停与在途排除。验收另看低中高机位原图、交战录像及 [第三波采样](chapter_complete/delivery_r1/performance.csv)。')
    section('ASSET_REPLACEMENT_MANIFEST.md',f'## R1 现用登记\n\n{len(assets)} 个逻辑记录。已加载的主角仅到 scene_verified；代理与灰模均为 not_replaced。替换必须复测尺寸、原点、走道、开门/显隐、动作与相机，浮风验收后才使用 gameplay_accepted。逐栋开口与实际入室覆盖见 [buildings.csv](chapter_complete/delivery_r1/buildings.csv)。')
    section('AUDIO_CUE_PLACEMENT.md',f'## R1 实际路由\n\n{len(cues)} 条 cue，静音可派发 {audio["silent_placeholder"]} 条，预留 {audio["reserved"]} 条。ChapterAudioRouter.resolve/dispatch 根据现有 AudioBindings 校验路径。来源为空时记录 silent_placeholder，映射路径缺失记录 missing_file。音乐按状态切换，区域循环随进入退出启停。对白压低和空间混响为音频制作参数，尚待实听。')
    for name,body in [('REPORT.md','## R1 最新试玩结果\n\n[整改报告](QUALITY_REWORK_REPORT.md) · [区域画面](chapter_complete/delivery_r1/regions-review.jpg) · [三波实机](chapter_complete/delivery_r1/battle-silent.mp4)。'),('ACCEPTANCE.md','## R1 验收边界\n\n三日状态、三波、六栋进出、三档实测与 UI 联调记录见 [整改报告](QUALITY_REWORK_REPORT.md)。真人首通、自然演出和声音均待验收。'),('README.md','## R1 试玩入口\n\n'+(P/'FIRST_PLAYTEST_GUIDE.md').read_text().split('## 给试玩者\n\n')[1].split('选择「开始第一章」')[0]+'\n[首次游玩观察表](FIRST_PLAYTEST_GUIDE.md) · [质量报告与录像](QUALITY_REWORK_REPORT.md)')]:
        section(name,body)
    # Hash both original frames and delivered derivatives. Avoid digesting transient runtime or personal save slots.
    raw=[]
    for f in ev.values():
        raw.extend(x for x in f.iterdir() if x.is_file() and x.suffix in {'.tga','.jpg','.png','.csv','.log','.json'})
    def hashes(path,files):
        path.write_text(''.join(sha(f)+'  '+link(f)+'\n' for f in sorted(set(files))),encoding='utf8')
    hashes(O/'RAW_SHA256.txt',raw)
    docs=['QUALITY_REWORK_PLAN.md','QUALITY_REWORK_REPORT.md','FIRST_PLAYTEST_GUIDE.md','CHAPTER_COMPLETION_MATRIX.md','MAP_GREYBOX_PLAN.md','ASSET_REPLACEMENT_MANIFEST.csv','ASSET_REPLACEMENT_MANIFEST.md','AUDIO_CUE_PLACEMENT.csv','AUDIO_CUE_PLACEMENT.md','BATTLE_TEST_PLAN.md','SHOT_LIST.md','UI_FUNCTION_BINDINGS.md','REPORT.md','README.md','ACCEPTANCE.md']
    files=[P/d for d in docs]+[x for x in R.iterdir() if x.is_file() and x.suffix in {'.lua','.py','.js','.ps1'}]+list((R/'quality_models').glob('*'))+list((R/'hero').glob('*'))+[x for x in O.iterdir() if x.name!='SHA256.txt']
    hashes(O/'SHA256.txt',[x for x in files if x.is_file()])
    print(len(raw),'source frames/logs;',len(files),'delivery files;',len(assets),'assets;',len(cues),'cues')
if __name__=='__main__':run()
