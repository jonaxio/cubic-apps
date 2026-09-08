local o=lv_gif_create(lv_scr_act())
lv_gif_set_src(o,'/sd/apps/aquarium/assets/reef.gif')
lv_obj_set_pos(o,0,0)
local t=tmr.create(); local age=0
t:alarm(100,tmr.ALARM_AUTO,function()
 if app.exiting() then t:unregister();lv_obj_del(o);return end
 age=age+100
 if age==500 or age==2000 then
  file.putcontents('/sd/apps/aquarium/scene-probe.log','size='..lv_obj_get_width(o)..'x'..lv_obj_get_height(o)..' age='..age..' usage='..sjson.encode(sys.usage()))
 end
end)
