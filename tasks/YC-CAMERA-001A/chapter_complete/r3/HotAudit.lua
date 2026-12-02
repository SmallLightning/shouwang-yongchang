local D=require("Dora")
local R=require("ChapterAudioRouter")
return function(dir)
 local c={log=print,h={dir={active=false}},g={savePath=dir.."/hot-test.sav",story={page="探索"}}}
 assert(R.dispatch(c,"MUS_THEME_WANG")=="playing")
 local first=c.audio.lanes.music.n
 R.update(c,.01,"ANCESTRAL_HALL_IN")
 assert(D.Content:save(dir.."/hot_audio/MUS_THEME_WANG.sha256",D.Content:load(dir.."/pointer-fixture.txt")))
 D.sleep(1.08);R.update(c,.016,"ANCESTRAL_HALL_IN")
 local second=c.audio.lanes.music
 assert(second.id=="MUS_THEME_WANG" and second.n~=first and second.n.playing and second.path:find("hot_audio",1,true))
 assert(R.dispatch(c,"MUS_THEME_WANG")=="same_theme")
 D.Content:save(dir.."/hot.log","Native source changed under the same live theme ID. Verified copy of the current draft only. No production replacement published.")
 R.close(c)
end