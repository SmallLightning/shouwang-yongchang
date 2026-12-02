local Battle=require("battle")
local S={};S.__index=S
-- day, target instance, action verb, authored dialogue, optional outcome.
S.nodes={
 {1,"boat","问老船家","老船家：石阶湿，慢些。到街市打听王家，先认一认路。"},
 {1,"merchant","打听王氏","商贩：运粮车停在田道口了。你过石桥，搭农户一把手，一起送到粮仓。"},
 {1,"farmer","接过粮担","农户：这担请送交仓管。","carry"},
 {1,"keeper","交付粮担","仓管在仓前田道接过粮担：记下了。这一担够值夜的人吃了。去宗祠找王沛吧。","deliver"},
 {1,"pei","拜访王沛","王沛：护乡先要认得乡亲。去校场找王德，他正在点名。"},
 {1,"de","接受校场考验","王德：站到队前来，试着指挥一轮。","drill"},
 {2,"de","听取敌情","王德：沿河有消息。先操练弓手，再去铁匠铺看看。"},
 {2,"de","训练弓手","弓手整队完毕，弦具已逐一检查。","train"},
 {2,"smith","修理器具","铁匠：这一批已经修好，带回去便能用。","repair"},
 {2,"scout","侦察河道","哨员沿桥北道路迎来：下游发现了船影。我已报给王叔杲，他就在这边。","scout"},
 {2,"uncle","商议乡防","王叔杲：先保眼前人家。长久之计，我们还要再商量。"},
 {2,"de","参加夜间防守","王德：就在桥北交班。守住渡口，也照看好田边的人家。","night"},
 {3,"pei","听取上金消息","嘉靖三十五年，上金抗倭。本次三波为游戏虚构。","final"},
 {3,"uncle","回报与收束","王叔杲：今日起，你也是义师的骨干了。下次相见，再议筑堡。","ending"}
}
local Book=require("CampaignBook")
for _,n in ipairs(Book.nodes) do table.insert(S.nodes,n) end
S.sides={merchant={"帮忙清点摊货","民心"},farmer={"整理田埂","粮草"},smith={"收拾铺中木料","建材"},boat={"核对渡船名册","情报"}}
function S.new()
    return setmetatable({step=1,day=1,ap=3,kills=0,materials=0,grain=0,carrying=false,optional={},page="声明",name="",last="",loss=0,aid=0,wounded=0,suppliesLost=0,rescued=0},S)
end
function S:advanceIntro(name)
    if self.page=="声明" then self.page="序章"
    elseif self.page=="序章" then self.page="命名"
    elseif self.page=="命名" then
        local clean=(name or ""):gsub("[%c|]",""):gsub("　"," "):match("^%s*(.-)%s*$")
        self.name=clean~="" and clean or "顾溯川";self.page="探索"
    end
end
function S:advance()
    self.step=self.step+1;local node=self.nodes[self.step]
    if node and self.day~=node[1] then self.day=node[1];self.ap=3 end
    self.page=node and "探索" or "结尾"
end
function S:act(who)
    local n=self.nodes[self.step]
    if self.page~="探索" or not n or n[2]~=who then return false end
    self.page="交谈";self.last=n[4];return true
end
function S:finishTalk()
    if self.page~="交谈" then return false end
    local effect=self.nodes[self.step][5]
    if effect=="fight2" or effect=="fight3" then
        self.battle=Battle.new(effect=="fight2" and 2 or 3,self)
        if self.day>=6 then self.battle.zones=self.day==8 and {"主堡门","侧门敌台","水关"} or {"施工缺口","石场侧翼","运料河岸"} end
        local b=self.battle
        if self.optional["4merchant"] and self.day==4 then for _,u in ipairs(b.units) do u.morale=u.morale+.04 end end
        if self.optional["8merchant"] and self.day==8 then for _,u in ipairs(b.units) do u.morale=u.morale+.05 end end
        self.page="演练";return true
    end
    if effect=="sacrifice" or effect=="folk" or effect=="modern" or effect=="survey" or effect=="closure" or effect=="patrol" then
        self.page="纪事";self.film=effect;return true
    end
    if effect=="materials" then self.materials=self.materials+2 end
    if effect=="carry" then self.carrying=true end
    if effect=="deliver" then assert(self.carrying);self.carrying=false;self.grain=self.grain+1 end
    -- Mandatory preparation remains available at zero AP.
    if effect=="drill" or effect=="night" or effect=="final" then
        self.battle=Battle.new(effect=="final" and 3 or 1,self);self.page="演练";return true
    end
    self:advance();return true
end
function S:side(who)
    local offer=(Book.prep[self.day] or self.sides)[who];local key=self.day..who
    if self.page~="探索" or not offer or self.optional[key] or self.ap<=0 then return false end
    self.optional[key]=true;self.ap=self.ap-1;self.last=offer[1].."完成 · "..offer[2].."+1"
    if offer[2]=="木石" then self.materials=self.materials+1 end
    if offer[2]=="粮草" then self.grain=self.grain+1 end
    return true
end
function S:tick(dt)
    if self.battle then
        self.battle:tick(dt)
        if self.battle.phase=="结束" then
            self.kills=self.kills+(self.battle.kills or 0)
            self.wounded=self.wounded+self.battle.wounded;self.suppliesLost=self.suppliesLost+self.battle.suppliesLost;self.rescued=self.rescued+self.battle.rescued
            if self.day==6 or self.day==7 then self.materials=math.max(0,self.materials-math.min(1,self.battle.suppliesLost)) end
            self.loss=self.loss+self.battle.loss;self.aid=self.aid+self.battle.aid
            self.last=("本场乡防损耗 %d，主角援护 %d 次"):format(self.battle.loss,self.battle.aid)
            self.battle=nil;self.reviewPending=true
        end
    end
end
-- Save at exploration/ending boundaries. A battle restart begins at its briefing.
function S:encode(x,z)
    local flags={};for k in pairs(self.optional) do flags[#flags+1]=k end;table.sort(flags)
    return table.concat({"YCF1",self.name,self.step,self.ap,self.grain,self.carrying and 1 or 0,self.loss,self.aid,
        table.concat(flags,","),("%.6f"):format(x),("%.6f"):format(z),self.wounded,self.suppliesLost,self.rescued,self.materials,self.kills,require("Estate").pack(self)},"|")
end
function S.decode(str)
    local v={};for field in ((str or "").."|"):gmatch("(.-)|") do v[#v+1]=field end
    if (#v~=16 and #v~=17) or v[1]~="YCF1" or v[2]=="" then return end
    for _,i in ipairs({3,4,5,6,7,8,10,11}) do v[i]=tonumber(v[i]);if not v[i] or v[i]~=v[i] then return end end
    for _,i in ipairs({4,5,6,7,8}) do if v[i]<0 or v[i]%1~=0 then return end end
    if v[6]>1 or (v[3]==4 and v[6]~=1) or math.abs(v[10])>1000 or math.abs(v[11])>1000 then return end
    if #v>=16 then for i=12,16 do local n=tonumber(v[i]);if not n or n<0 or n%1~=0 then return end end end
    if v[3]%1~=0 or v[3]<1 or v[3]>#S.nodes+1 or v[4]<0 or v[4]>3 then return end
    local s=S.new();s.name=v[2];s.step=v[3];s.day=S.nodes[s.step] and S.nodes[s.step][1] or 10
    s.materials,s.kills=tonumber(v[15]),tonumber(v[16])
    s.ap,s.grain,s.carrying,s.loss,s.aid=v[4],v[5],v[6]==1,v[7],v[8]
    for key in v[9]:gmatch("[^,]+") do s.optional[key]=true end
    s.wounded=tonumber(v[12]) or 0;s.suppliesLost=tonumber(v[13]) or 0;s.rescued=tonumber(v[14]) or 0
    if v[17] and not require("Estate").unpack(s,v[17]) then return end
    s.page=S.nodes[s.step] and "探索" or "结尾";return s,v[10],v[11]
end
return S