local B={}
B.days={"第一日 · 水乡初醒","第二日 · 战云渐起","第三日 · 上金烽烟","烽火乡关 · 急报","烽火乡关 · 忠烈","石筑永昌 · 勘线","石筑永昌 · 合拢","百年守望 · 巡城","百年守望 · 家风","记忆长存 · 现代回响"}
B.years={"嘉靖三十五年","嘉靖三十五年","嘉靖三十五年","嘉靖三十六年","嘉靖三十七年","嘉靖三十七年","嘉靖三十八年","嘉靖三十八年","嘉靖三十八年","现代"}
-- Step 19 starts after the second chapter's last battle. Wang Pei's post
-- now belongs to Wang Shugao, and the two fallen roles only appear in memory.
function B.wangFallen(s) return s.step>=19 or s.day>=6 or s.optional and (s.optional.remembrance or s.optional.atHome) end
B.entries={chapter1=1,chapter2=15,chapter3=21,chapter4=27,epilogue=32}
B.nodes={
 {4,"boat","接过渡口急报","老船家：昨夜来了三条载人的船。信在我袖里，你带去宗祠，问清哪处还能接人。"},
 {4,"pei","与王氏共议驰援","王沛：王德去桥北接应。我与叔杲照看渡口。你可先到田边筹粮，再回来集合。"},
 {4,"de","赴桥头接应","王德：船靠岸了。先接第一批人，再守住后队回村的路。","fight2"},
 {5,"de","掩护乡亲撤离","王德：我记得每一户的名字。今日少一个，我都得再去寻。","fight3"},
 {5,"uncle","追记王沛与王德","王叔杲：嘉靖三十七年，王沛、王德为护乡亲撤离先后殉国。你救下的人，还要在这里安家。","sacrifice"},
 {5,"uncle","听王叔果议筑堡","王叔果：若只靠人轮番守夜，岂能长久？我同叔杲议定，集族人之力，石筑永昌。"},
 {6,"uncle","与王叔果勘线","王叔果：线绳到这里正好转过去。河要过船，路要通田，堡墙也得给人留门。","survey"},
 {6,"smith","点收木石与门枢","铁匠：门枢打好了。这批木石入账，我去唤车夫。","materials"},
 {6,"keeper","保护运石队","仓管：车还在路上。请守住缺口，让工匠把最后几车运进来。","fight2"},
 {7,"uncle","查看合拢进度","王叔杲：墙已齐腰，新的石料一到便接着垒。先把架上的人接下来。"},
 {7,"uncle","守护工地缺口","乡兵：最后一道缺口还开着。工匠退到棚后了。","fight3"},
 {7,"uncle","见证水门合拢","王叔果：合拢！让船家试一试新水关，船还能照旧回家。","closure"},
 {8,"uncle","受任巡城","王叔杲：四面乡邻都进堡了。随我走一段，看看水关和城门。","patrol"},
 {8,"keeper","点验城中储备","仓管：粮食与干草分开堆了。要预备的东西，你再清点一次。"},
 {8,"uncle","参加守堡大战","王叔杲：各处消息都送到了。你可巡看全局，也可亲自赶往吃紧的地方。","fight3"},
 {9,"uncle","宗祠家风回访","王叔杲：当年守的是乡亲。往后写在家谱里，也要记得这些人的名字。"},
 {9,"merchant","听宁村来客讲故乡","宁村来客：我是宁村所城的人。汤和信俗传自我们宁村，与永昌堡筑城各有来历。灯一亮，你且随我的记忆去看看。","folk"},
 {10,"uncle","循石碑回望古今","顾溯川：石还在，水还在。那日替我系好船缆的人，我也还记得。","modern"}
}
B.prep={
 [4]={boat={"察看敌船","情报"},merchant={"加固桥头木栅","木栅"},farmer={"筹集粮草","粮草"}},
 [6]={merchant={"筹集木石","木石"},smith={"铸造门枢","木石"},keeper={"护送石车","木石"},farmer={"慰问工匠","民心"}},
 [8]={boat={"检阅水关","情报"},merchant={"慰问乡亲","民心"},keeper={"备足箭矢粮草","粮草"}}
}
function B.stage(s)
 if s.day>=10 then return "modern" elseif s.day>=8 then return "fort" elseif s.day==7 or s.day==6 and (s.materials or 0)>=2 then return "raised" elseif s.day==6 then return "works" elseif s.day>=4 then return "alert" end
 return "open"
end
return B
