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
