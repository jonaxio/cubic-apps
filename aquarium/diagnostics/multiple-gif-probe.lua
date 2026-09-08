local actual_gif_set = lv_gif_set_src
local probe_lines = {}
local function probe(text)
  probe_lines[#probe_lines+1] = text
  file.putcontents('/sd/apps/aquarium/gif-load-probe.log',table.concat(probe_lines,'\n'))
end
function lv_gif_set_src(id,path)
  probe('before id=' .. tostring(id) .. ' path=' .. tostring(path) .. ' time=' .. millis())
  actual_gif_set(id,path)
  probe('after id=' .. tostring(id) .. ' time=' .. millis())
end
-- Little Ocean 2: native JPEG/GIF objects, no custom canvas drawing bindings.
if _G.AQUARIUM_APP and _G.AQUARIUM_APP.stop then pcall(_G.AQUARIUM_APP.stop) end
local APP = { running = true, version = "2.0.2", mode = "starting", objects = {}, image_checks = {} }
_G.AQUARIUM_APP = APP
local BASE, IMAGE_BASE = "/sd/apps/aquarium/", "S:/apps/aquarium/"
local FRAME_MS, TAU = 50, math.pi * 2
local IMAGE_WAIT_MS = 2000
local function exists_fn(name) return type(_G[name]) == "function" end
local function clamp(n, lo, hi) return math.max(lo, math.min(hi, n)) end
local function round(n) return math.floor(n + 0.5) end
local seed = ((exists_fn("millis") and millis() or 1) % 2147483646) + 1
local function random(lo, hi)
    seed = (seed * 48271.0) % 2147483647
    return lo + seed % (hi-lo+1)
end
local state = { clock = 0, visits = 0, fish = {}, jelly = {},
    shark = { active = false, wait = random(28000,42000), elapsed = 0,
        x = -90, y = 93, width = 132, height = 48, kind = "shark" } }
APP.state = state
local function fish(kind, x, y, direction, speed, width, height, opacity)
    state.fish[#state.fish+1] = { kind = kind, x = x, y = y, home_y = y,
        dir = direction, speed = speed, width = width, height = height,
        phase = random(0,628)/100, alert = 0, opacity = opacity or 245 }
end
fish("clown", 214, 131, -1, 9, 52, 34)
fish("yellow", 91, 161, 1, 7, 60, 46, 232)
fish("blue", 168, 178, 1, 11, 50, 30, 224)
fish("clown_small", 139, 92, 1, 8, 32, 22, 216)
for i = 1,3 do fish("school", 201+i*20, 55+i*7, -1, 13, 17, 11, 132) end
state.jelly = {
    { kind = "jelly", x = 61, y = 70, home_x = 61, home_y = 70, width = 34, height = 60, phase = 0, opacity = 126 },
    { kind = "jelly_small", x = 264, y = 100, home_x = 264, home_y = 100, width = 25, height = 44, phase = 2.6, opacity = 108 },
}

local function report(mode, reason)
    APP.mode, APP.reason = mode, tostring(reason or "")
    local lines = { "Little Ocean " .. APP.version, "mode=" .. mode,
        "detail=" .. APP.reason, "install=" .. BASE }
    if sys and sys.version then
        local ok, version = pcall(sys.version)
        if ok then
            if type(version) == "table" then
                for k,v in pairs(version) do
                    if type(v) == "string" or type(v) == "number" then
                        lines[#lines+1] = "firmware." .. tostring(k) .. "=" .. tostring(v)
                    end
                end
            else lines[#lines+1] = "firmware=" .. tostring(version) end
        end
    end
    for _, name in ipairs({"lv_img_create","lv_img_set_src","lv_gif_create","lv_gif_set_src","millis"}) do
        lines[#lines+1] = name .. "=" .. (exists_fn(name) and "yes" or "missing")
    end
    local message = table.concat(lines,"\n") .. "\n"
    print("[aquarium] " .. mode .. ": " .. APP.reason)
    -- Only startup/result/failure records; no per-frame SD writes.
    if file and file.putcontents then
        local ok, result = pcall(file.putcontents,BASE .. "startup.log",message)
        APP.log_saved = ok and result and true or false
    end
end
local function own(object)
    assert(type(object) == "number" and object > 0,"UI object allocation failed")
    APP.objects[#APP.objects+1] = object
    return object
end
local function clear_objects()
    for i = #APP.objects,1,-1 do
        if exists_fn("lv_obj_del") then pcall(lv_obj_del,APP.objects[i]) end
    end
    APP.objects, APP.image_checks = {}, {}
    for _, f in ipairs(state.fish) do f.node, f.loaded_dir = nil, nil end
    for _, j in ipairs(state.jelly) do j.node = nil end
    state.shark.node, state.shark.loaded_dir = nil, nil
end
local function check_file(name)
    if file and file.exists then
        assert(file.exists(BASE .. name),"Missing file: " .. name)
    end
end
local function check_size(object,w,h,name)
    APP.image_checks[object] = nil
    if exists_fn("lv_obj_get_width") and exists_fn("lv_obj_get_height") then
        if lv_obj_get_width(object) == w and lv_obj_get_height(object) == h then return end
        -- LVGL calculates content size during a later display refresh. A new
        -- correctly decoded image can still report 0x0 here. Never force its
        -- size to the expected value: that would conceal a real load failure.
        APP.image_checks[object] = {w=w,h=h,name=name,
            since=exists_fn("millis") and millis() or 0}
    end
end
local function check_images(now)
    for object, expected in pairs(APP.image_checks) do
        local w,h = lv_obj_get_width(object),lv_obj_get_height(object)
        local waited = (now-expected.since)%4294967296
        if w == expected.w and h == expected.h then
            APP.image_checks[object] = nil
        elseif waited >= IMAGE_WAIT_MS then
            error("Image size unavailable: " .. expected.name .. " observed=" .. tostring(w) .. "x" .. tostring(h) ..
                " expected=" .. expected.w .. "x" .. expected.h .. " waited_ms=" .. waited ..
                " (check file, decoder, memory or display refresh)")
        end
    end
end
local function photo(name)
    check_file("assets/" .. name)
    local object = own(lv_img_create(lv_scr_act()))
    lv_img_set_src(object,IMAGE_BASE .. "assets/" .. name)
    check_size(object,320,240,name)
    lv_obj_set_pos(object,0,0)
    return object
end
local function notice(message)
    if not (exists_fn("lv_label_create") and exists_fn("lv_label_set_text") and exists_fn("lv_scr_act")) then return end
    local label = own(lv_label_create(lv_scr_act()))
    lv_label_set_text(label,message)
    if exists_fn("lv_obj_set_pos") then lv_obj_set_pos(label,10,12) end
    if exists_fn("lv_obj_set_size") then lv_obj_set_size(label,300,85) end
    if exists_fn("lv_obj_set_style_text_color") then lv_obj_set_style_text_color(label,0xFFFFFF,0) end
    if exists_fn("lv_obj_set_style_bg_color") then lv_obj_set_style_bg_color(label,0x102C40,0) end
    if exists_fn("lv_obj_set_style_bg_opa") then lv_obj_set_style_bg_opa(label,230,0) end
end
local function fail(reason)
    clear_objects()
    report("static",reason)
    local ok, err = pcall(photo,"poster.jpg")
    if not ok then clear_objects(); report("error",tostring(reason) .. "; " .. tostring(err)) end
    pcall(notice, "Ocean: " .. (ok and "still image mode" or "unable to start") ..
        "\nSee /apps/aquarium/startup.log\nHome to exit")
end
local function set_source(f, direction)
    local suffix = direction == -1 and "l" or "r"
    local name = "assets/" .. f.kind .. "_" .. suffix .. ".gif"
    check_file(name)
    -- HoloCubic 1.208's GIF binding uses an SD file path. Unlike the image
    -- binding, S:/ silently leaves the GIF at 0x0 (verified on the device).
    lv_gif_set_src(f.node,BASE .. name)
    check_size(f.node,f.width,f.height,name)
    f.loaded_dir = direction
end
local function sprite(f, opacity, paused)
    f.node = own(lv_gif_create(lv_scr_act()))
    lv_obj_set_pos(f.node,-200,-200)
    if not paused then set_source(f,f.dir or 1) end
    if exists_fn("lv_obj_set_style_opa") then lv_obj_set_style_opa(f.node,opacity,0) end
end

function APP.update(dt)
    if not APP.running or APP.mode ~= "ready" then return end
    dt = clamp(dt,0,250)
    state.clock = state.clock+dt
    local seconds, sh = dt/1000,state.shark
    if sh.active then
        sh.elapsed = math.min(sh.duration,sh.elapsed+dt)
        local progress = sh.elapsed/sh.duration
        sh.x = sh.dir == 1 and -90+500*progress or 410-500*progress
        sh.y = sh.home_y+math.sin(progress*TAU)*5
        if sh.elapsed >= sh.duration then sh.active,sh.wait = false,random(55000,95000) end
    else
        sh.wait = sh.wait-dt
        if sh.wait <= 0 then
            sh.active,sh.elapsed = true,0
            sh.duration,sh.dir = random(16000,20000),random(0,1) == 0 and -1 or 1
            sh.x = sh.dir == 1 and -90 or 410
            sh.home_y = random(83,109)
            sh.y = sh.home_y
            state.visits = state.visits+1
        end
    end
    for _, f in ipairs(state.fish) do
        f.phase = (f.phase+seconds*1.4)%TAU
        f.alert = math.max(0,f.alert-dt)
        if sh.active and math.abs(f.x-sh.x) < 82 and math.abs(f.y-sh.y) < 54 then f.alert = 1400 end
        f.x = f.x+f.dir*f.speed*seconds*(f.alert > 0 and 1.65 or 1)
        -- Turn only after the whole animal leaves the camera's field of view.
        local margin = f.width/2+12
        if f.x < -margin then f.x,f.dir = -margin,1 end
        if f.x > 320+margin then f.x,f.dir = 320+margin,-1 end
        local target = f.home_y+math.sin(state.clock/3200+f.phase)*4
        if f.alert > 0 then target = target+(f.home_y >= sh.y and 9 or -9) end
        f.y = f.y+(target-f.y)*math.min(1,seconds*1.8)
    end
    for _, j in ipairs(state.jelly) do
        j.phase = (j.phase+seconds*1.0)%TAU
        j.x = j.home_x+math.sin(state.clock/7900+j.home_y)*11
        j.y = j.home_y+math.sin(state.clock/3900+j.home_x)*6
    end
end
function APP.render()
    if not APP.running or APP.mode ~= "ready" then return end
    local sh = state.shark
    if sh.active then
        if sh.loaded_dir ~= sh.dir then set_source(sh,sh.dir) end
        lv_obj_set_pos(sh.node,round(sh.x-sh.width/2),round(sh.y-sh.height/2))
    elseif sh.loaded_dir then
        lv_obj_set_pos(sh.node,-200,-200)
        lv_gif_set_src(sh.node,nil) -- Pause native GIF decoding between visits.
        APP.image_checks[sh.node] = nil
        sh.loaded_dir = nil
    end
    for _, j in ipairs(state.jelly) do
        lv_obj_set_pos(j.node,round(j.x-j.width/2),round(j.y-j.height/2))
    end
    for _, f in ipairs(state.fish) do
        if f.loaded_dir ~= f.dir then set_source(f,f.dir) end
        lv_obj_set_pos(f.node,round(f.x-f.width/2),round(f.y-f.height/2))
    end
end
function APP.stop()
    if not APP.running then return end
    APP.running = false
    if APP.timer then pcall(function() APP.timer:unregister() end); APP.timer = nil end
    clear_objects()
    if _G.AQUARIUM_APP == APP then _G.AQUARIUM_APP = nil end
end
APP.shutdown = APP.stop
local function start()
    report("starting","Checking native image/GIF support")
    for _, name in ipairs({"lv_scr_act","lv_img_create","lv_img_set_src","lv_obj_set_pos","lv_obj_del"}) do
        assert(exists_fn(name),"Firmware API missing: " .. name)
    end
    -- Own and delete only our objects; avoid clearing another service's UI.
    photo("ocean.jpg")
    assert(exists_fn("lv_gif_create") and exists_fn("lv_gif_set_src"),"Firmware GIF APIs unavailable")
    assert(exists_fn("millis") and app and app.exiting and tmr and tmr.create and tmr.ALARM_AUTO,
        "Firmware timer/lifecycle APIs unavailable")
    sprite(state.shark,164,true)
    for _, j in ipairs(state.jelly) do sprite(j,j.opacity) end
    for _, f in ipairs(state.fish) do sprite(f,f.opacity) end
    APP.mode = "ready"
    APP.render()
    if next(APP.image_checks) then APP.mode = "starting" end
end
local ok, err = pcall(start)
if not ok then fail(err) end
-- Keep cleanup polling even when showing a static fallback.
if APP.running and tmr and tmr.create and app and app.exiting and exists_fn("millis") then
    local timer_ok, timer_err = pcall(function()
        local last_tick = millis()
        APP.timer = assert(tmr.create(),"Timer allocation failed")
        local result = APP.timer:alarm(FRAME_MS,tmr.ALARM_AUTO,function()
            if not APP.running then return end
            if app.exiting() then APP.stop(); return end
            local now = millis()
            local dt = (now-last_tick)%4294967296
            last_tick = now
            local frame_ok, frame_err = pcall(function()
                check_images(now)
                if APP.mode == "starting" and not next(APP.image_checks) then
                    report("ready","Image sizes available after display refresh; native GIF residents started")
                end
                if APP.mode == "ready" then APP.update(dt); APP.render() end
            end)
            if not frame_ok then
                if APP.mode == "static" then
                    -- The fallback also failed after a full refresh grace
                    -- period. Do not endlessly reload the same poster.
                    local reason = APP.reason
                    clear_objects()
                    report("error",reason .. "; " .. tostring(frame_err))
                    pcall(notice,"Ocean: unable to start\nSee /apps/aquarium/startup.log\nHome to exit")
                elseif APP.mode ~= "error" then fail(frame_err) end
            end
        end)
        assert(result ~= false and result ~= nil,"Timer start failed")
    end)
    if not timer_ok then
        if APP.timer then pcall(function() APP.timer:unregister() end); APP.timer = nil end
        fail(timer_err)
    end
end
if APP.mode == "ready" then report("ready","Native JPEG background and GIF residents started") end
