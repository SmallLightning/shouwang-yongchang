local D = require("Dora")
local Content, Path = D.Content, D.Path

return function()
    local manifest = "tasks/YC-CAMERA-001A/chapter_complete/full_campaign_v6/RuntimePaths.json"
    local configPath = Content:getFullPath(manifest)
    local config = assert(Content:load(configPath), "Missing V6 runtime paths: " .. manifest)
    local relativePaths = assert(D.json.decode(config))
    local campaignDir = Path:getPath(configPath)
    local projectDir = Path(campaignDir, "../../../..")
    local previousPaths = Content.searchPaths
    local paths = {campaignDir}
    for _, relative in ipairs(relativePaths) do
        paths[#paths + 1] = Path(campaignDir, relative)
    end
    paths[#paths + 1] = projectDir
    paths[#paths + 1] = Path(projectDir, "assets/characters/gu_suchuan_rig_v2")
    for _, path in ipairs(previousPaths) do
        paths[#paths + 1] = path
    end

    local playData = Path(Content.writablePath, "JianShouDongOu")
    if not Content:exist(playData) then
        assert(Content:mkdir(playData), "Cannot create campaign data directory: " .. playData)
    end

    Content.searchPaths = paths
    local ok, why = xpcall(function()
        require("CamCampaignRun")("campaign", playData, playData, nil, {keepWindow = true})
    end, debug.traceback)
    Content.searchPaths = previousPaths
    if not ok then error(why, 0) end

    local host = package.loaded["Script.Dev.Entry"]
    if host and type(host.stop) == "function" then
        D.thread(function()
            D.sleep()
            host.stop()
        end)
    end
end
