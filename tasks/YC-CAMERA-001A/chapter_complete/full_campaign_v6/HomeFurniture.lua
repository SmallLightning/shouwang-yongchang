local F={}
local x0,x1,z0,z1=table.unpack(require("HomeLayout").garden)
local pondWidth,pondDepth=(x1-x0)*.5,(z1-z0)*.5

-- Local collision bounds of the in-game GLBs, relative to the placement pivot.
local bounds={
 table={-.48,-.35,.48,.35,.45},
 stool={-.17,-.18,.17,.18,.25},
 crate={-.31,-.22,.31,.22,.48},
 screen={-.365,-.222,.365,.077,1.345},
 lamp={-.20,-.20,.20,.20,1.50},
 chair={-.37,-.275,.37,.275,1.155},
 shelf={-.37,-.275,.37,.275,1.545},
 tea={-.37,-.275,.37,.275,.425},
 pot={-.37,-.275,.37,.275,.67},
 stone={-.37,-.275,.37,.275,.665},
 bonsai={-.425,-.26,.45,.26,1.26},
 lotus={-.32,-.31,.32,.31,.70},
 ["palace-lamp"]={-.22,-.22,.22,.22,1.192},
 stove={-.38,-.305,.38,.335,.775},
 ["awning-foot"]={-.087,-.087,.087,.087,2.035},
 stele={-.799,-.35,.799,.35,1.80},
 ["garden-pond"]={-pondWidth,-pondDepth,pondWidth,pondDepth,.23},
 ["crop-bed"]={-.54,-.47,.54,.47,.185}
}

local function distance(b,x,z,rot)
 if rot==1 then x,z=-z,x
 elseif rot==2 then x,z=-x,-z
 elseif rot==3 then x,z=z,-x end
 local dx,dz=math.max(b[1]-x,x-b[3]),math.max(b[2]-z,z-b[4])
 if dx<=0 and dz<=0 then return math.max(dx,dz) end
 return (math.max(0,dx)^2+math.max(0,dz)^2)^.5
end

local screenPanels={-.365,-.158,.365,.010,1.345}
local screenSkids={{-.356,-.219,-.290,-.015,.051},{.290,-.219,.356,-.015,.051}}
local function walkingDistance(name,b,x,z,rot,foot)
 if name~="screen" then return distance(b,x,z,rot) end
 local d=distance(screenPanels,x,z,rot)
 for _,skid in ipairs(screenSkids) do
  if foot<skid[5] then d=math.min(d,distance(skid,x,z,rot)) end
 end
 return d
end

function F.blocks(name,cx,cz,rot,x,z,foot,radius,fromX,fromZ)
 local b=bounds[name]
 if not b or foot>=b[5] or math.abs(x-cx)>math.max(-b[1],-b[2],b[3],b[4])+radius
  or math.abs(z-cz)>math.max(-b[1],-b[2],b[3],b[4])+radius then return false end
 local d=walkingDistance(name,b,x-cx,z-cz,rot,foot)
 if d>=radius then return false end
 return not fromX or d<=walkingDistance(name,b,fromX-cx,fromZ-cz,rot,foot)+.000001
end

local function footprint(b,rot)
 if rot==1 then return b[2],-b[3],b[4],-b[1] end
 if rot==2 then return -b[3],-b[4],-b[1],-b[2] end
 if rot==3 then return -b[4],b[1],-b[2],b[3] end
 return b[1],b[2],b[3],b[4]
end

function F.overlap(name,x,z,rot,other,ox,oz,otherRot)
 local a,b=bounds[name],bounds[other]
 if not a or not b then return false end
 local u0,v0,u1,v1=footprint(a,rot)
 local p0,q0,p1,q1=footprint(b,otherRot)
 return math.min(x+u1,ox+p1)-math.max(x+u0,ox+p0)>.005
  and math.min(z+v1,oz+q1)-math.max(z+v0,oz+q0)>.005
end

local camera={
 table={{0,.414,0,.96,.072,.70}},
 screen={{-.235,.617,-.083,.234,.972,.058,-22},{0,.617,-.038,.234,.972,.058},
         {.235,.617,-.083,.234,.972,.058,22},{-.323,.026,-.117,.065,.052,.202},
         {.323,.026,-.117,.065,.052,.202}},
 shelf={{.237,.277,.018,.087,.214,.194},{-.226,1.168,.018,.097,.202,.194},{.203,.585,.039,.168,.058,.207}},
 tea={{0,.399,0,.74,.052,.55}},
 chair={{0,.422,0,.666,.046,.492},{0,.839,-.234,.174,.576,.051},{0,1.122,-.241,.725,.052,.060},
        {-.294,.646,.018,.070,.060,.462},{.294,.646,.018,.070,.060,.462},
        {-.295,.783,-.224,.063,.722,.064},{.295,.783,-.224,.063,.722,.064}},
 lamp={{0,.034,0,.40,.068,.073},{0,.034,0,.073,.068,.40},
       {0,.443,0,.061,.798,.061},{0,1.125,0,.369,.484,.369}},
 stone={{0,.616,0,.532,.098,.468},{0,.287,0,.256,.574,.235},
        {-.273,.135,-.095,.184,.270,.184},{.273,.135,.095,.184,.270,.184}},
 bonsai={{0,.142,0,.688,.284,.500},{-.025,.505,0,.144,.460,.165}},
 lotus={{0,.247,0,.624,.494,.603}},
 ["palace-lamp"]={{0,.072,0,.430,.144,.430},{0,.377,0,.145,.486,.145},
                  {0,.886,0,.420,.482,.420}},
}
for _,x in ipairs({-.392,.392}) do
 for _,z in ipairs({-.263,.263}) do
  camera.table[#camera.table+1]={x,.197,z,.082,.394,.082}
 end
end
for _,x in ipairs({-.313,.313}) do
 for _,z in ipairs({-.209,.209}) do camera.shelf[#camera.shelf+1]={x,.75,z,.073,1.50,.075} end
end
for _,y in ipairs({.148,.530,1.045,1.523}) do
 camera.shelf[#camera.shelf+1]={0,y,0,y>1.5 and .74 or .647,.052,y>1.5 and .550 or .478}
 if y<1.5 then
  camera.shelf[#camera.shelf+1]={0,y+.115,-.214,.622,.044,.044}
  camera.shelf[#camera.shelf+1]={0,y-.042,.191,.611,.045,.049}
 end
end
for _,x in ipairs({-.281,.281}) do
 for _,z in ipairs({-.194,.194}) do camera.tea[#camera.tea+1]={x,.178,z,.085,.356,.082} end
end
for _,s in ipairs({-1,1}) do
 camera.tea[#camera.tea+1]={0,.326,s*.189,.543,.073,.043}
 camera.tea[#camera.tea+1]={s*.274,.326,0,.044,.073,.388}
 camera.chair[#camera.chair+1]={0,.386,s*.215,.611,.065,.055}
 camera.chair[#camera.chair+1]={0,s>0 and .175 or .207,s*.213,.600,.046,.045}
end
for _,x in ipairs({-.315,.315}) do
 for _,z in ipairs({-.216,.216}) do camera.chair[#camera.chair+1]={x,.214,z,.082,.428,.083} end
end

function F.cameraParts(name)
 if camera[name] then return camera[name] end
 local b=bounds[name]
 return {{(b[1]+b[3])*.5,b[5]*.5,(b[2]+b[4])*.5,b[3]-b[1],b[5],b[4]-b[2]}}
end

return F
