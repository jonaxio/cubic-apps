-- Little Ocean: one full-scene GIF decoder, matching the device GIF player.
if _G.AQUARIUM_APP and _G.AQUARIUM_APP.stop then pcall(_G.AQUARIUM_APP.stop) end
local APP={version="2.1.0",running=true,mode="starting",objects={}}
_G.AQUARIUM_APP=APP
local BASE,IMAGE_BASE="/sd/apps/aquarium/","S:/apps/aquarium/"
local CYCLE_MS,WAIT_MS=32000,2000
local state={clock=0,visits=0,scene="reef",loops=1,scene_started=0}
APP.state=state
local function exists(name) return type(_G[name])=="function" end
local seed=(exists("millis") and millis() or 1)%2147483646+1
local function quiet_loops()
    seed=(seed*48271.0)%2147483647
    return 2+seed%2
end
local function report(mode,reason)
    APP.mode,APP.reason=mode,tostring(reason or "")
    local lines={"Little Ocean "..APP.version,"mode="..mode,"detail="..APP.reason,"install="..BASE}
    if sys and sys.version then
        local ok,value=pcall(sys.version)
        if ok then lines[#lines+1]="firmware="..tostring(value) end
    end
    local message=table.concat(lines,"\n").."\n"
    print("[aquarium] "..mode..": "..APP.reason)
    if file and file.putcontents then
        local ok,value=pcall(file.putcontents,BASE.."startup.log",message)
        APP.log_saved=ok and value and true or false
    end
end
local function own(id)
    assert(type(id)=="number" and id>0,"UI object allocation failed")
    APP.objects[#APP.objects+1]=id
    return id
end
local function clear()
    APP.pending=nil
    for i=#APP.objects,1,-1 do pcall(lv_obj_del,APP.objects[i]) end
    APP.objects={};APP.node=nil
end
local function check_file(name)
    if file and file.exists then assert(file.exists(BASE.."assets/"..name),"Missing file: "..name) end
end
local function defer_size(id,name)
    if exists("lv_obj_get_width") and exists("lv_obj_get_height") then
        APP.pending={id=id,name=name,since=millis()}
    end
end
local function notice(message)
    if not (exists("lv_label_create") and exists("lv_label_set_text")) then return end
    local label=own(lv_label_create(lv_scr_act()))
    lv_label_set_text(label,"Ocean: "..message.."\nSee /apps/aquarium/startup.log\nHome to exit")
    lv_obj_set_pos(label,10,12);lv_obj_set_size(label,300,85)
    if exists("lv_obj_set_style_text_color") then lv_obj_set_style_text_color(label,0xFFFFFF,0) end
    if exists("lv_obj_set_style_bg_color") then lv_obj_set_style_bg_color(label,0x102C40,0) end
    if exists("lv_obj_set_style_bg_opa") then lv_obj_set_style_bg_opa(label,230,0) end
end
local function fatal(reason)
    clear();report("error",reason);pcall(notice,"unable to start")
end
local function fallback(reason)
    clear();report("static",reason)
    local ok,err=pcall(function()
        check_file("poster.jpg")
        local id=own(lv_img_create(lv_scr_act()))
        lv_img_set_src(id,IMAGE_BASE.."assets/poster.jpg")
        lv_obj_set_pos(id,0,0)
        defer_size(id,"poster.jpg")
    end)
    if ok then pcall(notice,"still image mode") else fatal(tostring(reason).."; "..tostring(err)) end
end
local function show_scene(name,loops)
    -- 1.208 GIF binding needs /sd/; the image binding separately accepts S:/.
    lv_gif_set_src(APP.node,BASE.."assets/"..name..".gif")
    state.scene,state.loops,state.scene_started=name,loops,millis()
    defer_size(APP.node,name..".gif")
end
function APP.stop()
    if not APP.running then return end
    APP.running=false
    if APP.timer then pcall(function() APP.timer:unregister() end);APP.timer=nil end
    clear()
    if _G.AQUARIUM_APP==APP then _G.AQUARIUM_APP=nil end
end
APP.shutdown=APP.stop
local function tick()
    if not APP.running then return end
    if app.exiting() then APP.stop();return end
    local now=millis()
    state.clock=state.clock+(now-APP.last_tick)%4294967296
    APP.last_tick=now
    if APP.pending then
        local p=APP.pending
        local w,h=lv_obj_get_width(p.id),lv_obj_get_height(p.id)
        if w==320 and h==240 then
            APP.pending=nil
        elseif (now-p.since)%4294967296>=WAIT_MS then
            error("Image size unavailable: "..p.name.." observed="..tostring(w).."x"..tostring(h).." expected=320x240")
        end
    end
    if APP.mode=="starting" and not APP.pending then
        report("ready","Single scene decoder; /sd/ GIF path; 320x240")
    end
    if APP.mode~="ready" then return end
    if (now-state.scene_started)%4294967296>=CYCLE_MS*state.loops then
        if state.scene=="reef" then
            show_scene("shark",1);state.visits=state.visits+1
        else show_scene("reef",quiet_loops()) end
    end
end
local ok,err=pcall(function()
    report("starting","Checking single-scene playback")
    for _,name in ipairs({"lv_scr_act","lv_obj_del","lv_obj_set_pos","millis"}) do
        assert(exists(name),"Firmware API missing: "..name)
    end
    assert(tmr and tmr.create and app and app.exiting,"Timer/lifecycle APIs unavailable")
    assert(exists("lv_gif_create") and exists("lv_gif_set_src"),"Firmware GIF APIs unavailable")
    -- Check all files before opening the persistent GIF decoder.
    check_file("reef.gif");check_file("shark.gif");check_file("poster.jpg")
    APP.node=own(lv_gif_create(lv_scr_act()))
    lv_obj_set_pos(APP.node,0,0)
    show_scene("reef",1)
end)
if not ok then fallback(err) end
if APP.running and tmr and tmr.create and app and app.exiting and exists("millis") then
    local timer_ok,timer_err=pcall(function()
        APP.last_tick=millis()
        APP.timer=assert(tmr.create(),"Timer allocation failed")
        assert(APP.timer:alarm(100,tmr.ALARM_AUTO,function()
            local frame_ok,frame_err=pcall(tick)
            if not frame_ok then
                if APP.mode=="static" then fatal(APP.reason.."; "..tostring(frame_err))
                elseif APP.mode~="error" then fallback(frame_err) end
            end
        end),"Timer start failed")
    end)
    if not timer_ok then
        if APP.timer then pcall(function() APP.timer:unregister() end);APP.timer=nil end
        fallback(timer_err)
    end
end

-- Append to the app only for on-device verification; do not package it.
local subject = AQUARIUM_APP
local home = app.route_base() .. "/"
httpd.dynamic(httpd.GET,home,function() return {status="200 OK",type="text/plain",body="Temporary aquarium verification"} end)
local route = app.route_base() .. "/_probe"
httpd.dynamic(httpd.GET,route,function()
    local objects = {}
    for _,id in ipairs(subject.objects) do
        objects[#objects+1] = {id=id,w=lv_obj_get_width(id),h=lv_obj_get_height(id),
            x=lv_obj_get_x(id),y=lv_obj_get_y(id)}
    end
    return {status="200 OK",type="application/json",body=sjson.encode({
        version=subject.version,mode=subject.mode,reason=subject.reason,
        clock=subject.state.clock,visits=subject.state.visits,scene=subject.state.scene,
        objects=objects,usage=sys.usage()}),headers={["cache-control"]="no-store"}}
end)
local snapshot_route = route .. "/snapshot"
httpd.dynamic(httpd.GET,snapshot_route,function()
    local snapshot,err=lv_snapshot_take(lv_scr_act())
    if not snapshot then return {status="500 Internal Server Error",type="text/plain",body=tostring(err)} end
    local called,ok,why=pcall(lv_snapshot_save_to_png,snapshot,"/sd/apps/aquarium/screen-probe.png")
    lv_snapshot_free(snapshot)
    return {status="200 OK",type="application/json",body=sjson.encode({ok=called and ok,error=tostring(why)})}
end)
local stop=subject.stop
subject.stop=function()
    pcall(httpd.unregister,httpd.GET,home)
    pcall(httpd.unregister,httpd.GET,route)
    pcall(httpd.unregister,httpd.GET,snapshot_route)
    stop()
end
subject.shutdown=subject.stop
