-- Little Ocean / HoloCubic. One 320 x 240 RGB565 canvas, no bitmap assets.
if _G.AQUARIUM_APP then _G.AQUARIUM_APP.stop() end
local APP = { running = true, version = "1.0.0" }
_G.AQUARIUM_APP = APP
local W, H, FRAME_MS = 320, 240, 80
local TAU = math.pi * 2
local seed = (millis() % 2147483646) + 1
local function random(lo, hi)
    seed = (seed * 48271.0) % 2147483647
    return lo + seed % (hi - lo + 1)
end
local function clamp(n, lo, hi) return math.max(lo, math.min(hi, n)) end
local state = { clock = 0, visits = 0, fish = {}, jelly = {}, bubbles = {},
    shark = { active = false, wait = random(28000, 42000), elapsed = 0, x = -90, y = 104 } }
APP.state = state
-- A decorative fantasy aquarium: goldfish and reef animals share the scene.
local function add_fish(kind, x, y, dir, speed, scale, phase)
    state.fish[#state.fish + 1] = { kind = kind, x = x, y = y, home_y = y,
        dir = dir, face = dir, speed = speed, scale = scale, phase = phase,
        turn_wait = 0, alert = 0 }
end
add_fish("clown", 218, 119, -1, 12, 1, 0.4)
add_fish("gold", 91, 150, 1, 9, 1.08, 2.1)
add_fish("blue", 185, 180, 1, 14, 0.82, 4)
add_fish("clown", 142, 81, 1, 10, 0.66, 3.2)
for i = 1, 3 do add_fish("school", 210 + i * 19, 54 + i * 6, -1, 16, 0.50, i) end
state.jelly = {
    { x = 57, y = 64, home_x = 57, home_y = 64, scale = 1, phase = 0, purple = true },
    { x = 264, y = 91, home_x = 264, home_y = 91, scale = 0.75, phase = 2.6 },
}
for i = 1, 9 do
    state.bubbles[i] = { x = random(22, 298), y = random(26, 212),
        origin_x = random(22, 298), speed = random(8, 16), radius = i % 3 == 0 and 3 or 2,
        phase = random(0, 628) / 100 }
end

function APP.update(dt)
    if not APP.running then return end
    dt = clamp(dt, 0, 250)
    state.clock = state.clock + dt
    local seconds, shark = dt / 1000, state.shark
    if shark.active then
        shark.elapsed = math.min(shark.duration, shark.elapsed + dt)
        local p = shark.elapsed / shark.duration
        shark.x = shark.dir == 1 and (-90 + 500 * p) or (410 - 500 * p)
        shark.y = shark.home_y + math.sin(p * TAU) * 5
        if shark.elapsed >= shark.duration then
            shark.active, shark.wait = false, random(55000, 95000)
        end
    else
        shark.wait = shark.wait - dt
        if shark.wait <= 0 then
            shark.active, shark.elapsed = true, 0
            shark.duration, shark.dir = random(16000, 20000), random(0, 1) == 0 and -1 or 1
            shark.x = shark.dir == 1 and -90 or 410
            shark.home_y = random(92, 119)
            shark.y = shark.home_y
            state.visits = state.visits + 1
        end
    end
    for _, f in ipairs(state.fish) do
        f.phase = (f.phase + seconds * (f.kind == "gold" and 2.6 or 3.4)) % TAU
        f.turn_wait = math.max(0, f.turn_wait - dt)
        f.alert = math.max(0, f.alert - dt)
        if shark.active and math.abs(f.x - shark.x) < 82 and math.abs(f.y - shark.y) < 52 then
            f.alert = 1400
            if f.turn_wait == 0 and f.x > 58 and f.x < 262 then
                f.dir = f.x >= shark.x and 1 or -1
                f.turn_wait = 2200
            end
        end
        f.x = f.x + f.dir * f.speed * seconds * (f.alert > 0 and 1.85 or 1)
        if f.x < 38 then f.x, f.dir, f.turn_wait = 38, 1, 2400 end
        if f.x > 282 then f.x, f.dir, f.turn_wait = 282, -1, 2400 end
        f.face = f.face + (f.dir - f.face) * math.min(1, seconds * 5)
        f.y = f.home_y + math.sin(state.clock / 2400 + f.home_y) * 4
    end
    for _, j in ipairs(state.jelly) do
        j.phase = (j.phase + seconds * 1.8) % TAU
        j.x = j.home_x + math.sin(state.clock / 6700 + j.home_y) * 12
        j.y = j.home_y + math.sin(state.clock / 3300 + j.home_x) * 6 + math.sin(j.phase) * 2
    end
    for _, b in ipairs(state.bubbles) do
        b.y = b.y - b.speed * seconds
        b.phase = (b.phase + seconds * 1.5) % TAU
        b.x = b.origin_x + math.sin(b.phase) * 3
        if b.y < 19 then b.y, b.origin_x = random(210, 228), random(22, 298) end
    end
end

local canvas
local function round(n) return math.floor(n + 0.5) end
local rect_dsc = { bg_opa = 255, radius = 0, border_width = 0, border_opa = 255, border_color = 0 }
-- Clip spans ourselves, including the shark's deliberate entrance/exit off screen.
local function box(x, y, w, h, color, radius, border)
    x, y, w, h = round(x), round(y), round(w), round(h)
    if x >= W or y >= H or x + w <= 0 or y + h <= 0 or w <= 0 or h <= 0 then return end
    local right, bottom = math.min(W, x + w), math.min(H, y + h)
    x, y = math.max(0, x), math.max(0, y)
    rect_dsc.bg_color, rect_dsc.radius = color, round(radius or 0)
    rect_dsc.border_width = border and 1 or 0
    rect_dsc.border_color = border or 0
    lv_canvas_draw_rect(canvas, x, y, right - x, bottom - y, rect_dsc)
end
local function dot(x, y, r, color) box(x-r, y-r, r*2+1, r*2+1, color, r) end
local function line(x1, y1, x2, y2, color, width)
    if x1 >= 0 and x1 <= 319 and x2 >= 0 and x2 <= 319 and
       y1 >= 0 and y1 <= 239 and y2 >= 0 and y2 <= 239 then
        lv_canvas_draw_line(canvas, round(x1), round(y1), round(x2), round(y2), color, 255, width or 1)
        return
    end
    -- Liang-Barsky clipping keeps coordinates inside the allocated canvas.
    local dx, dy, low, high = x2-x1, y2-y1, 0, 1
    local function edge(p, q)
        if p == 0 then return q >= 0 end
        local r = q/p
        if p < 0 then if r > high then return false end; low = math.max(low, r)
        else if r < low then return false end; high = math.min(high, r) end
        return true
    end
    if not edge(-dx, x1) or not edge(dx, 319-x1) or not edge(-dy, y1) or not edge(dy, 239-y1) then return end
    lv_canvas_draw_line(canvas, round(x1+low*dx), round(y1+low*dy),
        round(x1+high*dx), round(y1+high*dy), color, 255, width or 1)
end
local function ellipse(x, y, rx, ry, color)
    ry = math.max(1, round(ry))
    local left, span, top, height
    for row = -ry, ry do
        local half = rx * math.sqrt(math.max(0, 1 - (row/ry)^2))
        local next_left, next_span = round(x-half), round(half*2+1)
        if left == next_left and span == next_span then height = height+1
        else
            if left then box(left, top, span, height, color) end
            left, span, top, height = next_left, next_span, round(y+row), 1
        end
    end
    if left then box(left, top, span, height, color) end
end
local function triangle(x1, y1, x2, y2, x3, y3, color)
    if y1 > y2 then x1, x2, y1, y2 = x2, x1, y2, y1 end
    if y2 > y3 then x2, x3, y2, y3 = x3, x2, y3, y2 end
    if y1 > y2 then x1, x2, y1, y2 = x2, x1, y2, y1 end
    if y3 == y1 then return end
    local left, span, top, height
    for y = math.max(0, math.ceil(y1)), math.min(239, math.floor(y3)) do
        local a = x1 + (x3-x1) * (y-y1)/(y3-y1)
        local b
        if y < y2 then b = x1 + (x2-x1) * (y-y1)/(y2-y1)
        elseif y3 ~= y2 then b = x2 + (x3-x2) * (y-y2)/(y3-y2)
        else b = x2 end
        local next_left, next_span = round(math.min(a,b)), round(math.abs(b-a)+1)
        if left == next_left and span == next_span then height = height+1
        else
            if left then box(left, top, span, height, color) end
            left, span, top, height = next_left, next_span, y, 1
        end
    end
    if left then box(left, top, span, height, color) end
end
local water = { 0x102C40, 0x102B3F, 0x10293D, 0x10283B, 0x102639, 0x102537,
    0x102435, 0x102333, 0x102231, 0x10212F, 0x10202D, 0x101F2B }
local plants = { {17,222,54,0x26776E}, {30,222,38,0x39988A}, {45,225,26,0x4BB098},
    {281,224,35,0x257F73}, {302,224,63,0x39988A}, {315,226,43,0x205D58} }
local function seabed()
    ellipse(62, 238, 105, 21, 0xBCA17C)
    ellipse(242, 241, 131, 24, 0xD7BD93)
    ellipse(157, 244, 172, 20, 0xE5CFAB)
    for i = 1, 28 do
        local x, y = (i*71)%308+6, 224+(i*11)%14
        box(x, y, i%3+1, 1, i%2 == 0 and 0xB79F7C or 0xF6DFB6)
    end
end
local function plant(p)
    local x, base, height, color = p[1], p[2], p[3], p[4]
    local previous_x, previous_y = x, base
    for i = 1, 7 do
        local y = base - height*i/7
        local px = x + math.sin(state.clock/1800 + i*0.55 + x) * i*0.7
        line(previous_x, previous_y, px, y, color, 3)
        if i%2 == 0 then
            local sign = i%4 == 0 and 1 or -1
            ellipse(px+sign*4, y-3, 5, 2, color)
        end
        previous_x, previous_y = px, y
    end
end
local function background()
    lv_canvas_fill_bg(canvas, water[1], 255)
    for i, color in ipairs(water) do box(0, (i-1)*19, 320, 19, color) end
    -- Subtle light shafts remain behind all inhabitants.
    triangle(44, 0, 99, 0, 168, 188, 0x142E40)
    triangle(198, 0, 217, 0, 258, 171, 0x142D3E)
    for i = 0, 9 do
        local x = i*36 + math.sin(state.clock/2500+i)*5
        line(x, 13+math.sin(i+state.clock/3200)*2, x+22, 13+math.sin(i+0.8+state.clock/3200)*2, 0x32606A)
    end
    for i = 1, 14 do
        local x = (i*83 + state.clock/1100) % 310 + 5
        local y = 27 + (i*43)%170
        box(x, y, 1, 1, 0x3E656F)
    end
    for _, b in ipairs(state.bubbles) do
        box(b.x-b.radius, b.y-b.radius, b.radius*2+1, b.radius*2+1,
            0x163342, b.radius, 0x3F7885)
        box(b.x-1, b.y-b.radius, 1, 1, 0x81B9BE)
    end
end

local clown_bands = {{-11,7},{1,10}}
local function draw_fish(f)
    local x, y, s, face = f.x, f.y, f.scale, f.face
    local dir = face < 0 and -1 or 1
    local sx = s * dir * (0.35 + 0.65*math.abs(face))
    local function e(px, py, rx, ry, color) ellipse(x+px*sx, y+py*s, rx*math.abs(sx), ry*s, color) end
    local function t(a,b,c,d,g,h,color) triangle(x+a*sx,y+b*s,x+c*sx,y+d*s,x+g*sx,y+h*s,color) end
    local function l(a,b,c,d,color,width) line(x+a*sx,y+b*s,x+c*sx,y+d*s,color,width) end
    local wag = math.sin(f.phase)*(f.kind == "gold" and 4 or 2)
    local ink = 0x142632
    if f.kind == "school" then
        t(-7,0,-14,-5+wag,-14,5+wag,0x4DA7AF)
        e(0,0,9,4,0x71B6BB)
        l(-4,-1,5,-1,0xC0E1D7)
        e(5,-1,1,1,ink)
        return
    end
    if f.kind == "gold" then
        t(-10,0,-33,-18+wag,-26,1,0xE98442)
        t(-10,0,-32,19+wag,-23,3,0xF4A953)
        t(-12,0,-32,-4+wag,-30,9+wag,0xF8C870)
        l(-13,0,-28,-12+wag,0xFFC77A)
        l(-13,2,-27,13+wag,0xFFE09A)
        t(-9,-6,-6,-20,9,-9,0xEA883B)
        t(-3,6,-9,20,11,9,0xEF9A42)
        e(0,0,18,12,0xEE983F)
        e(3,2,14,9,0xFFBA56)
        e(2,5,10,5,0xFFD789)
        e(-2,1,5,4,0xE7913F)
        l(-5,0,0,4,0xFFDE93)
        e(11,-3,4,4,0xFFF2C9)
        e(12,-3,2,2,ink)
        e(12,-4,0.6,0.6,0xFFFFFF)
        l(16,3,19,2,0x9B5B35)
    elseif f.kind == "clown" then
        t(-11,0,-27,-10+wag,-27,10+wag,ink)
        t(-13,0,-25,-7+wag,-25,7+wag,0xF4953C)
        l(-22,-5+wag,-22,5+wag,0xFFF1D4,2)
        t(-12,-6,-5,-17,10,-8,ink)
        t(-9,-7,-4,-14,9,-7,0xF6A342)
        t(-7,7,-4,16,10,8,ink)
        t(-6,7,-3,13,8,8,0xF4A14A)
        e(0,0,19,12,ink)
        e(0,0,17,10,0xF58B38)
        e(3,3,12,6,0xFFA345)
        -- Bands follow the rounded body, with dark edges.
        for _, band in ipairs(clown_bands) do
            e(band[1],0,4,band[2],ink)
            e(band[1],0,2,band[2]-1,0xFFF3D9)
        end
        e(11,-3,4,4,0xFFF4D9)
        e(12,-3,2,2,ink)
        e(12,-4,0.6,0.6,0xFFFFFF)
        e(6,5,4,2,0xE57632)
        l(16,3,18,2,ink)
    else
        t(-11,0,-25,-10+wag,-25,10+wag,0xF0CC62)
        t(-8,-6,1,-16,13,-6,0x346F9B)
        e(0,0,17,11,0x4D9ECD)
        e(3,3,12,6,0x71BAD4)
        e(-4,-1,8,6,0x275D86)
        e(0,-1,5,3,0x559AC2)
        e(10,-3,3,3,0xD9ECDE)
        e(11,-3,1.5,1.5,ink)
        l(4,3,0,6,0xB5D8D5,2)
    end
end
local function jelly(j)
    local x, y, s, phase = j.x, j.y, j.scale, j.phase
    local pulse = math.sin(phase)
    local rx, ry = (16+pulse*2)*s, (12-pulse*1.5)*s
    local dark = j.purple and 0x856EB1 or 0x428F9D
    local middle = j.purple and 0xB89DDA or 0x81C9CC
    local light = j.purple and 0xE9CCEF or 0xC0EFDE
    for i = -2, 2 do
        local px, py = x+i*5*s, y+5*s
        for n = 1, 7 do
            local nx = x+i*5*s + math.sin(phase+n*0.65+i)*3*s
            local ny = y+(5+n*4)*s
            line(px,py,nx,ny,i%2 == 0 and middle or dark,1)
            px,py = nx,ny
        end
    end
    -- Filled dome and scalloped rim; tentacles originate behind the bell.
    for row = -round(ry), 3 do
        local half = rx*math.sqrt(math.max(0,1-(row/(ry+1))^2))
        box(x-half,y+row,half*2+1,1,dark)
    end
    for row = -round(ry)+2, 0 do
        local half = (rx-2)*math.sqrt(math.max(0,1-((row+1)/(ry+1))^2))
        box(x-half,y+row,half*2+1,1,middle)
    end
    for i = -2, 2 do dot(x+i*rx/2.6,y+3*s,2*s,light) end
    ellipse(x-rx*0.35,y-ry*0.45,3*s,2*s,light)
    line(x+rx*0.35,y-ry*0.55,x+rx*0.52,y-ry*0.18,light,1)
end
local function draw_shark()
    local sh = state.shark
    if not sh.active then return end
    local x, y, d = sh.x, sh.y, sh.dir
    local wag = math.sin(sh.elapsed/420)*3
    local body, light, dark = 0x537985, 0x92AFB0, 0x3A5A6B
    local function t(a,b,c,e,f,g,color) triangle(x+a*d,y+b,x+c*d,y+e,x+f*d,y+g,color) end
    t(-33,0,-67,-25+wag,-58,0,dark)
    t(-33,0,-59,22+wag,-58,0,body)
    t(-8,-10,-18,-35,13,-11,body)
    t(-5,8,-24,30,18,9,dark)
    ellipse(x,y,42,14,body)
    ellipse(x+9*d,y+6,29,6,light)
    t(27,-10,51,2,26,10,body)
    t(-31,-7,-49,-4,-38,5,body)
    dot(x+31*d,y-3,2,0x18313E)
    box(x+31*d,y-4,1,1,0xC6D8D0)
    line(x+34*d,y+5,x+43*d,y+4,dark)
    for i = 0, 2 do line(x+(17-i*4)*d,y-2,x+(15-i*4)*d,y+5,dark) end
end

function APP.render()
    if not APP.running or not canvas then return end
    lv_canvas_frame_begin(canvas)
    background()
    draw_shark()
    for _, j in ipairs(state.jelly) do jelly(j) end
    for _, f in ipairs(state.fish) do draw_fish(f) end
    seabed()
    -- Coral, stones and vegetation occupy only the bottom corners.
    ellipse(53,220,18,7,0x536F6B)
    ellipse(62,218,11,6,0x71897E)
    for i = 0, 4 do
        local x, y = 247+i*6, 210+math.sin(i*2)*5
        line(260,226,x,y,0xBD776D,4)
        dot(x,y,2,0xE7A08B)
    end
    for _, p in ipairs(plants) do plant(p) end
    lv_canvas_frame_end(canvas)
end

function APP.stop()
    if not APP.running then return end
    APP.running = false
    if APP.timer then APP.timer:unregister(); APP.timer = nil end
    if canvas then lv_obj_del(canvas); canvas = nil end
    if _G.AQUARIUM_APP == APP then _G.AQUARIUM_APP = nil end
end
local function start()
    lv_obj_clean(lv_scr_act())
    canvas = assert(lv_canvas_create(lv_scr_act(), W, H, LV_IMG_CF_TRUE_COLOR), "Canvas allocation failed")
    lv_obj_set_pos(canvas, 0, 0)
    APP.render()
    local last_tick = millis()
    APP.timer = assert(tmr.create(), "Timer allocation failed")
    assert(APP.timer:alarm(FRAME_MS, tmr.ALARM_AUTO, function()
        if not APP.running then return end
        if app.exiting() then APP.stop(); return end
        local now = millis()
        local dt = (now-last_tick) % 4294967296
        last_tick = now
        APP.update(dt)
        APP.render()
    end), "Timer start failed")
end
local ok, err = pcall(start)
if not ok then APP.stop(); error(err) end
