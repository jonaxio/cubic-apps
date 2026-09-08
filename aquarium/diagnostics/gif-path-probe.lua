-- Temporary on-device comparison. Not part of the runtime package.
local BASE = "/sd/apps/aquarium/"
local rows, object, timer, index, age = {}, nil, nil, 0, 0
local cases = {"S:/apps/aquarium/assets/jelly_r.gif", "/sd/apps/aquarium/assets/jelly_r.gif"}
local function record(text)
    rows[#rows+1] = text
    file.putcontents(BASE .. "gif-probe.log",table.concat(rows,"\n") .. "\n")
end
local function size()
    return tostring(lv_obj_get_width(object)) .. "x" .. tostring(lv_obj_get_height(object))
end
local function cleanup()
    if object then lv_obj_del(object); object = nil end
end
local function next_case()
    cleanup()
    index,age = index+1,0
    if not cases[index] then record("done"); return end
    object = lv_gif_create(lv_scr_act())
    lv_obj_set_pos(object,130,70)
    local ok,err = pcall(lv_gif_set_src,object,cases[index])
    record(cases[index] .. " set=" .. tostring(ok) .. " result=" .. tostring(err) .. " immediate=" .. size())
end
record("GIF path comparison; firmware=" .. tostring(sys.version()))
next_case()
timer=tmr.create()
timer:alarm(100,tmr.ALARM_AUTO,function()
    if app.exiting() then timer:unregister(); cleanup(); return end
    if not cases[index] then return end
    age=age+100
    if age==500 or age==2200 then record("after_ms=" .. age .. " size=" .. size()) end
    if age>=2300 then next_case() end
end)
