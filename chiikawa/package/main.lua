-- HoloCubic / 320 x 240. Selected character plus a compact, shared trio sprite bank.
if _G.CHIIKAWA_APP then _G.CHIIKAWA_APP.stop() end

local APP = { running = true, version = "1.5.0" }
_G.CHIIKAWA_APP = APP
local BASE = "/sd/apps/chiikawa/"
local FRAME_MS, REST_MS = 80, 160
local SIGNATURE_MS, PARTY_WAIT_MS, PARTY_MS = 30000, 60000, 12000
local party_enabled = true
local show_caption = true
local language = "en"
local signatures = { "meal", "guitar", "feed" }
local C = { ink = 0x624C43, pink = 0xF4B3AF, white = 0xFFFCF4,
    biscuit = 0xE8B777, crumb = 0xAC7953 }
local day = { bg = 0xFFF6E9, panel = 0xFFFCF6, text = 0x624C43,
    muted = 0x977D6B, grass = 0xDAE6C4, hill = 0xE9EED7, leaf = 0xA3B889,
    shadow = 0xBFCEA9, sky = 0xF6E7D4, star = 0xE4B66A }
local night = { bg = 0x303C52, panel = 0x3C4961, text = 0xF9EBD6,
    muted = 0xBECCD7, grass = 0x45564F, hill = 0x3A4B4C, leaf = 0x758B7B,
    shadow = 0x303F42, sky = 0x3B4962, star = 0xEDCD91 }
local pets = {
    { id = "usagi", name = "乌萨奇", en = "USAGI", color = 0xFFE5A4,
      accent = 0xE5B45C, hello = "呀哈！一起玩吧！", hello_en = "Yaha! Let's play!" },
    { id = "hachiware", name = "小八", en = "HACHIWARE", color = C.white,
      accent = 0x8BBAD1, hello = "今天也有小小的好事", hello_en = "Little joys, every day" },
    { id = "chiikawa", name = "吉伊", en = "CHIIKAWA", color = C.white,
      accent = 0xE7A6B0, hello = "你来啦，等你好久啦", hello_en = "So happy you're here" },
}
local captions = {
    idle = { "不用着急，我陪着你", "Take your time. I'm here" },
    run = { "哒哒哒，去找小小的快乐", "Off to find a little joy" },
    jump = { "把开心举高一点点！", "A little hop of happiness!" },
    dance = { "跟着我，左摇摇右晃晃", "Sway a little, smile a little" },
    sleep = { "呼……做一个软软的梦", "Dream a soft little dream" },
    love = { "贴贴！把喜欢都给你", "A tiny hug, just for you" },
    feed = { "啊呜！再吃一小口", "Nom nom! One more bite" },
    meal = { "啊呜，米饭也香香的", "A little bowl of happiness" },
    guitar = { "叮叮当，把小曲唱给你", "A little song, just for you" },
    party = { "小八弹吉他，大家一起玩", "A song with all three friends" },
}
local hints = {
    captions.idle,
    { "今天也有小小的好事", "Little joys, every day" },
    { "静静陪你，慢慢开心", "A little moment with you" },
}
local actions = {
    { "run", "jump", "dance", "sleep", "meal", "love" },
    { "run", "jump", "dance", "sleep", "guitar", "love" },
    { "run", "jump", "dance", "sleep", "feed", "love" },
}
local durations = { greet = 2800, run = 4000, jump = 3000,
    dance = 3200, sleep = 5000, love = 2400, feed = 3200, meal = 4800, guitar = 6000,
    party = PARTY_MS }
local state = { pet = 1, quiet = false, action = "greet", elapsed = 0, clock = 0,
    duration = durations.greet, x = 160, start_x = 160, target_x = 160,
    last_action = nil, blink_at = 3000, blink_end = 0, notice_until = 0,
    wall_clock = 0, signature_at = durations.greet, party_at = PARTY_WAIT_MS,
    party_started = 0, artwork_notice_until = 0 }
APP.state = state
local sprites, party_sprites, load_sprites

-- Local PRNG leaves the random stream of other apps/services untouched.
local seed = (millis() % 2147483646) + 1
local function random(lo, hi)
    seed = (seed * 48271) % 2147483647
    return lo + seed % (hi - lo + 1)
end
local function read_setting(name)
    if not file or not file.getcontents then return nil end
    local ok, value = pcall(file.getcontents, BASE .. name)
    if ok and type(value) == "string" then return value:match("^%s*(.-)%s*$") end
end
local function validate_settings(value)
    if type(value) ~= "table" then return nil, "invalid_settings" end
    if value.language ~= nil and value.language ~= "en" and value.language ~= "zh-CN" then
        return nil, "invalid_settings"
    end
    local selected
    for i, pet in ipairs(pets) do if value.pet == pet.id then selected = i end end
    if not selected or type(value.quiet) ~= "boolean" or type(value.party_enabled) ~= "boolean"
        or type(value.show_caption) ~= "boolean" then
        return nil, "invalid_settings"
    end
    for _, limit in ipairs({ {"party_wait", 30, 600}, {"party_duration", 5, 30}, {"signature_interval", 15, 120} }) do
        local n = value[limit[1]]
        if type(n) ~= "number" or n ~= math.floor(n) or n < limit[2] or n > limit[3] then
            return nil, "invalid_settings"
        end
    end
    return selected
end
function APP.get_settings()
    return { language = language, pet = pets[state.pet].id, quiet = state.quiet, party_enabled = party_enabled, show_caption = show_caption,
        party_wait = PARTY_WAIT_MS / 1000, party_duration = PARTY_MS / 1000,
        signature_interval = SIGNATURE_MS / 1000 }
end
local function apply_preferences(value)
    language = value.language or language
    party_enabled = value.party_enabled
    show_caption = value.show_caption
    PARTY_WAIT_MS, PARTY_MS = value.party_wait * 1000, value.party_duration * 1000
    SIGNATURE_MS, durations.party = value.signature_interval * 1000, PARTY_MS
end
local function restore()
    local selected = read_setting("pet.txt")
    for i, pet in ipairs(pets) do
        if selected == pet.id then state.pet = i end
    end
    state.quiet = read_setting("quiet.txt") == "1"
    -- New preferences are authoritative; absent/corrupt files preserve legacy defaults.
    local raw = read_setting("settings.txt")
    if type(raw) == "string" and #raw <= 512 then
        local data = {}
        for name, value in raw:gmatch("([%a_]+)=([^\r\n]+)") do data[name] = value end
        if data.version == "1" and (data.quiet == "0" or data.quiet == "1")
            and (data.party_enabled == "0" or data.party_enabled == "1")
            and (data.show_caption == "0" or data.show_caption == "1") then
            data.quiet, data.party_enabled = data.quiet == "1", data.party_enabled == "1"
            data.show_caption = data.show_caption == "1"
            data.party_wait, data.party_duration = tonumber(data.party_wait), tonumber(data.party_duration)
            data.signature_interval = tonumber(data.signature_interval)
            -- A damaged or missing language must not discard otherwise valid preferences.
            if data.language ~= "zh-CN" then data.language = "en" end
            local index = validate_settings(data)
            if index then
                state.pet, state.quiet = index, data.quiet
                apply_preferences(data)
            end
        end
    end
    state.party_at = PARTY_WAIT_MS
end
local function save_settings(value)
    -- Only called by changed preferences, never by animation updates.
    local raw = string.format("version=1\nlanguage=%s\npet=%s\nquiet=%d\nparty_enabled=%d\nshow_caption=%d\nparty_wait=%d\nparty_duration=%d\nsignature_interval=%d\n",
        value.language, value.pet, value.quiet and 1 or 0, value.party_enabled and 1 or 0,
        value.show_caption and 1 or 0,
        value.party_wait, value.party_duration, value.signature_interval)
    local ok, result = false, nil
    if file and file.putcontents then ok, result = pcall(file.putcontents, BASE .. "settings.txt", raw) end
    if not ok or not result then
        state.notice_until = state.clock + 3200
        print("[chiikawa] Could not save settings.txt")
        return nil, "save_failed"
    end
    return true
end
local function begin(action)
    if action == "idle" and state.quiet then action = "sleep" end
    if state.action == "party" and action ~= "party" then
        state.party_at = state.wall_clock + PARTY_WAIT_MS
        -- Let the selected companion settle back in after the visit.
        state.signature_at = math.max(state.signature_at, state.wall_clock + 6000)
        state.x = 160
    end
    state.action, state.elapsed = action, 0
    state.duration = durations[action] or random(6000, 14000)
    state.start_x = state.x
    if action == "run" then
        state.target_x = state.x >= 160 and random(82, 108) or random(212, 238)
    elseif action == signatures[state.pet] then
        state.signature_at = state.wall_clock + SIGNATURE_MS
        state.last_action = action
    elseif action == "party" then
        state.party_started, state.x = state.wall_clock, 160
    end
end
local function postpone_party()
    state.party_at = state.wall_clock + PARTY_WAIT_MS
end
function APP.select(delta)
    if not APP.running then return end
    local selected = ((state.pet - 1 + delta) % #pets) + 1
    if selected == state.pet then return end
    state.pet = selected
    state.x, state.last_action = 160, nil
    load_sprites()
    save_settings(APP.get_settings())
    begin("greet")
    state.signature_at = state.wall_clock + durations.greet
    postpone_party()
end
function APP.interact()
    if APP.running then postpone_party(); begin("love") end
end
function APP.feed()
    if APP.running then postpone_party(); begin(signatures[state.pet]) end
end
function APP.toggle_quiet()
    if not APP.running then return end
    state.quiet = not state.quiet
    save_settings(APP.get_settings())
    begin(state.quiet and "sleep" or "greet")
    state.signature_at = state.wall_clock + durations.greet
    postpone_party()
end
local function play_random()
    -- Uniformly select among the actions other than the previous one.
    local available = actions[state.pet]
    local index = random(1, state.last_action and #available - 1 or #available)
    for _, action in ipairs(available) do
        if action ~= state.last_action then
            index = index - 1
            if index == 0 then state.last_action = action; begin(action); return end
        end
    end
end
function APP.play()
    if not APP.running then return end
    postpone_party()
    play_random()
end
function APP.configure(value)
    if not APP.running then return nil, "app_stopped" end
    local index, err = validate_settings(value)
    if not index then return nil, err end
    if value.language == nil then value.language = language end -- v1.4 clients
    local current, changed = APP.get_settings(), false
    for name, old in pairs(current) do if value[name] ~= old then changed = true end end
    if not changed then return true end
    -- One validated write precedes applying a web form, so failures cannot partially apply it.
    local ok, save_error = save_settings(value)
    if not ok then return nil, save_error end
    local pet_changed, quiet_changed = state.pet ~= index, state.quiet ~= value.quiet
    local timing_changed = current.party_enabled ~= value.party_enabled or current.party_wait ~= value.party_wait
        or current.party_duration ~= value.party_duration or current.signature_interval ~= value.signature_interval
    state.pet, state.quiet = index, value.quiet
    apply_preferences(value)
    if pet_changed then
        state.x, state.last_action = 160, nil
        load_sprites()
    end
    if pet_changed or quiet_changed or timing_changed then
        begin(state.quiet and "sleep" or (pet_changed or quiet_changed) and "greet" or "idle")
        state.signature_at = state.wall_clock + ((pet_changed or quiet_changed) and durations.greet or SIGNATURE_MS)
        postpone_party()
    end
    return true
end
function APP.celebrate()
    if not APP.running then return nil, "app_stopped" end
    if state.quiet then return nil, "quiet_mode" end
    if not party_sprites then return nil, "artwork_missing" end
    begin("party")
    return true
end
function APP.update(dt)
    if not APP.running then return end
    -- Scheduling follows real elapsed time; motion never jumps after a stalled frame.
    dt = math.max(0, dt)
    state.wall_clock = state.wall_clock + dt
    dt = math.min(dt, 250)
    state.clock, state.elapsed = state.clock + dt, state.elapsed + dt
    if party_enabled and not state.quiet and state.action ~= "party" and party_sprites
        and state.wall_clock >= state.party_at then
        begin("party")
    end
    if state.action == "party" then
        state.elapsed = state.wall_clock - state.party_started
        if state.elapsed >= PARTY_MS then
            -- The concert also satisfies Hachiware's scheduled guitar performance.
            if state.pet == 2 then state.signature_at = state.wall_clock + SIGNATURE_MS end
            begin("idle")
        end
        return
    end
    if state.action == "run" then
        local p = math.min(1, state.elapsed / state.duration)
        local smooth = p * p * (3 - 2 * p)
        state.x = state.start_x + (state.target_x - state.start_x) * smooth
    elseif state.action == "idle" or state.action == "sleep" then
        state.x = state.x + (160 - state.x) * math.min(1, dt / 700)
    end
    if state.elapsed >= state.duration then
        if state.quiet and state.action == "sleep" then
            state.elapsed = state.elapsed % state.duration
        elseif not state.quiet and state.wall_clock >= state.signature_at then begin(signatures[state.pet])
        elseif state.action == "idle" then play_random()
        else begin("idle") end
    elseif not state.quiet and state.action == "idle" and state.wall_clock >= state.signature_at then
        begin(signatures[state.pet])
    end
    if state.clock >= state.blink_at then
        state.blink_end = state.clock + 160
        state.blink_at = state.clock + random(2500, 5500)
    end
end

local canvas, font
local function round(x) return math.floor(x + 0.5) end
-- Reuse descriptor tables to reduce Lua garbage during redraws.
local rect_dsc = { bg_opa = 255, border_color = C.ink, border_opa = 255 }
local text_dsc = { opa = 255 }
local function box(x, y, w, h, color, radius, border)
    rect_dsc.bg_color, rect_dsc.radius, rect_dsc.border_width = color, round(radius or 0), border or 0
    lv_canvas_draw_rect(canvas, round(x), round(y), round(w), round(h), rect_dsc)
end
local function line(x1, y1, x2, y2, color, width)
    lv_canvas_draw_line(canvas, round(x1), round(y1), round(x2), round(y2), color, 255, width or 2)
end
local function dot(x, y, radius, color)
    box(x - radius, y - radius, radius * 2, radius * 2, color, radius)
end
local function text(x, y, w, value, color, size, centered)
    text_dsc.color, text_dsc.font_size = color, size or 14
    text_dsc.align = centered and 1 or 0
    text_dsc.font_handle = (size or 14) == 14 and font or nil
    lv_canvas_draw_text(canvas, round(x), round(y), round(w), value, text_dsc)
end
local function chinese() return language == "zh-CN" and font ~= nil end
local function words(pair) return pair[chinese() and 1 or 2] end
local function heart(x, y, scale, color)
    dot(x - 3 * scale, y, 4 * scale, color)
    dot(x + 3 * scale, y, 4 * scale, color)
    for i = 0, 6 do
        line(x - (6 - i) * scale, y + (i + 1) * scale,
            x + (6 - i) * scale, y + (i + 1) * scale, color, 2)
    end
end
local function star(x, y, color, r)
    r = r or 3
    line(x - r, y, x + r, y, color, 2)
    line(x, y - r, x, y + r, color, 2)
end
local function flower(x, y, theme, color)
    line(x, y, x, y + 11, theme.leaf, 2)
    line(x, y + 8, x + 5, y + 5, theme.leaf, 2)
    dot(x - 3, y, 3, color); dot(x + 3, y, 3, color)
    dot(x, y - 3, 3, color); dot(x, y + 3, 3, color)
    dot(x, y, 2, theme.star)
end
local function scene(theme, dark)
    lv_canvas_fill_bg(canvas, theme.bg, 255)
    if dark then
        dot(267, 64, 15, theme.star)
        dot(273, 58, 13, theme.bg)
        star(44, 66, theme.star, 3); star(83, 103, theme.muted, 2)
        star(292, 113, theme.star, 2); star(229, 89, theme.muted, 2)
        dot(26, 118, 1, theme.muted); dot(245, 41, 1, theme.muted)
    else
        dot(266, 64, 18, 0xFAE2AA)
        box(26, 73, 54, 13, C.white, 7)
        box(35, 65, 22, 18, C.white, 10)
        box(50, 68, 19, 16, C.white, 8)
        box(233, 88, 59, 11, C.white, 6)
    end
    box(0, 173, 150, 48, theme.hill, 24)
    box(207, 165, 113, 53, theme.hill, 26)
    box(0, 189, 320, 51, theme.grass)
    box(65, 187, 190, 22, theme.hill, 11)
    flower(29, 183, theme, dark and theme.muted or C.white)
    flower(286, 183, theme, dark and theme.muted or C.pink)
    line(48, 201, 45, 195, theme.leaf, 2); line(48, 201, 52, 194, theme.leaf, 2)
    line(267, 199, 264, 194, theme.leaf, 2)
end

-- CSP1 contains only opaque RGB565 strips; the omitted pixels are transparent.
-- Decode outside the animation timer. The trio needs just six smaller poses.
local function decode_sprites(data, expected_width, expected_height, expected_count)
    assert(type(data) == "string" and #data >= 7 and #data <= 400000, "Bad sprite size")
    assert(data:sub(1, 4) == "CSP1", "Bad sprite header")
    local position = 5
    local function byte()
        local value = assert(data:byte(position), "Truncated sprite")
        position = position + 1
        return value
    end
    local width, height, count = byte(), byte(), byte()
    assert(width == expected_width and height == expected_height and count == expected_count, "Bad sprite dimensions")
    local poses, pixel_bytes, strip_count = {}, 0, 0
    for i = 1, count do
        local n = byte() + byte() * 256
        assert(n > 0 and n <= 1600, "Bad sprite strip count")
        local pose = {}
        for j = 1, n do
            local x, y, w, h = byte(), byte(), byte(), byte()
            assert(w > 0 and h > 0 and x + w <= width and y + h <= height, "Bad sprite bounds")
            local size = w * h * 2
            assert(position + size - 1 <= #data, "Truncated sprite pixels")
            pose[j] = { x, y, w, h, data:sub(position, position + size - 1) }
            position = position + size
            pixel_bytes, strip_count = pixel_bytes + size, strip_count + 1
        end
        poses[i] = pose
    end
    assert(position == #data + 1, "Unexpected sprite tail")
    return poses, pixel_bytes, strip_count
end
local function load_bank(name, width, height, count)
    local ok, poses, bytes, strips = pcall(function()
        assert(lv_canvas_blit_rgb565 and zlib and zlib.gunzip, "Sprite APIs unavailable")
        local packed = assert(file.getcontents(BASE .. "assets/" .. name .. ".csp.gz"), "Sprite missing")
        assert(#packed <= 100000, "Sprite file too large")
        local unpacked = assert(zlib.gunzip(packed), "Sprite decompression failed")
        return decode_sprites(unpacked, width, height, count)
    end)
    if ok then
        return poses, { pet = name, poses = #poses, pixel_bytes = bytes, strips = strips }
    end
    print("[chiikawa] Artwork load failed (" .. name .. "): " .. tostring(poses))
    return nil, { error = tostring(poses) }
end
load_sprites = function()
    sprites, APP.assets = nil, nil
    sprites, APP.assets = load_bank(pets[state.pet].id, 144, 160, 8)
end

local function draw_party(theme)
    if not party_sprites then return end
    local t = state.elapsed / 1000
    local arrival = math.min(1, state.elapsed / 1400, (PARTY_MS - state.elapsed) / 1400)
    arrival = math.max(0, arrival)
    arrival = arrival * arrival * (3 - 2 * arrival)
    text(45, 52, 230, chinese() and "草地小小音乐会" or "A little meadow concert", theme.text, 14, true)
    for i = 1, 3 do
        local center = 160 + (i - 2) * (112 - 14 * arrival)
        local bounce = i == 2 and math.sin(t * 4) or -math.abs(math.sin(t * 6 + i)) * 9
        local sway = math.sin(t * 4 + i) * (i == 2 and 2 or 3)
        local pose = (i - 1) * 2 + 1 + math.floor(state.elapsed / (i == 2 and 320 or 480)) % 2
        box(center - 25, 194, 50, 6, theme.shadow, 3)
        local x, y = round(center - 44 + sway), round(98 + bounce)
        for _, strip in ipairs(party_sprites[pose]) do
            lv_canvas_blit_rgb565(canvas, x + strip[1], y + strip[2], strip[3], strip[4], strip[5])
        end
    end
    for i = 1, 2 do
        local x, y = 103 + i * 37, 91 - ((t + i * 0.7) % 1.8) * 7
        dot(x, y, 3, pets[2].accent)
        line(x + 3, y, x + 3, y - 11, pets[2].accent, 2)
        line(x + 3, y - 11, x + 8, y - 8, pets[2].accent, 2)
    end
    star(83, 96 + math.sin(t * 5) * 3, pets[1].accent, 3)
    heart(237, 98 + math.sin(t * 4) * 3, 0.7, C.pink)
end

local function draw_pet(theme)
    if not sprites then
        text(20, 117, 280, chinese() and "角色素材读取失败" or "Character artwork unavailable", theme.text, 14, true)
        text(20, 139, 280, chinese() and "请重新安装完整应用包" or "Please reinstall the complete app", theme.muted, 14, true)
        return
    end
    local a, t = state.action, state.elapsed / 1000
    local pose, bounce, sway = 1, 0, 0
    if a == "idle" then
        pose = state.clock < state.blink_end and 2 or 1
    elseif a == "greet" then
        pose = math.floor(t * 3) % 2 == 0 and 3 or 1
    elseif a == "run" then
        pose = math.floor(t * 5) % 2 == 0 and 4 or 1
        bounce = -math.abs(math.sin(t * 13)) * 5
    elseif a == "jump" then
        pose = 4
        bounce = -math.abs(math.sin(t * math.pi * 2)) * (state.pet == 1 and 12 or 20)
    elseif a == "dance" then
        pose = math.floor(t * 3) % 2 == 0 and 4 or 7
        sway = math.sin(t * 7) * 7
    elseif a == "love" then
        pose = 7
        sway = math.sin(t * 4) * 2
    elseif a == "sleep" then
        pose = 8
    elseif a == "meal" or a == "feed" or a == "guitar" then
        pose = math.floor(state.elapsed / (a == "guitar" and 320 or 480)) % 2 == 0 and 5 or 6
        sway = math.sin(t * 4) * (a == "guitar" and 2 or 0)
    end
    local breathing = math.sin(state.clock / (a == "sleep" and 1100 or 750)) * 1.2
    local x, y = round(state.x - 72 + sway), round(40 + bounce + breathing)
    local shadow_w = 80 + bounce * 0.8
    box(state.x - shadow_w / 2, 194, shadow_w, 8, theme.shadow, 4)
    for _, strip in ipairs(sprites[pose]) do
        lv_canvas_blit_rgb565(canvas, x + strip[1], y + strip[2], strip[3], strip[4], strip[5])
    end
    local accent = pets[state.pet].accent
    if a == "love" then
        heart(state.x - 65, 113 - math.sin(t * 4) * 4, 0.8, C.pink)
        heart(state.x + 66, 91 + math.sin(t * 4) * 4, 0.7, C.pink)
    elseif a == "guitar" then
        local note_y = 102 - (t % 1.5) * 8
        dot(state.x + 65, note_y, 3, accent)
        line(state.x + 68, note_y, state.x + 68, note_y - 12, accent, 2)
        line(state.x + 68, note_y - 12, state.x + 74, note_y - 9, accent, 2)
    elseif a == "sleep" then
        text(state.x + 55, 104 - (t % 1) * 5, 24, "z", theme.muted, 14)
    elseif a == "jump" or a == "greet" then
        star(state.x - 64, 130 + bounce, accent, 3)
    end
end

local clock_text, clock_checked_at = "--:--", -1000
local function current_time()
    -- Read the firmware's local clock once per second without changing timezone or NTP.
    if state.wall_clock - clock_checked_at >= 1000 then
        clock_checked_at, clock_text = state.wall_clock, "--:--"
        if time and time.getlocal then
            local ok, value = pcall(time.getlocal)
            if ok and type(value) == "table" and type(value.hour) == "number" and type(value.min) == "number"
                and value.hour >= 0 and value.hour < 24 and value.min >= 0 and value.min < 60 then
                clock_text = string.format("%02d:%02d", math.floor(value.hour), math.floor(value.min))
            end
        end
    end
    return clock_text
end

function APP.render()
    if not APP.running or not canvas then return end
    local pet = pets[state.pet]
    local party = state.action == "party"
    local dark = state.quiet or state.action == "sleep"
    local theme = dark and night or day
    lv_canvas_frame_begin(canvas)
    scene(theme, dark)
    -- Compact header leaves the full center stage to the character.
    text(14, 13, 105, "chiikawa", theme.text, 16)
    box(124, 9, 111, 25, theme.panel, 12)
    dot(135, 21, 3, pet.accent)
    text(144, 14, 84, party and (chinese() and "伙伴时间" or "FRIENDS") or (chinese() and pet.name or pet.en), theme.text, 14, true)
    text(246, 14, 62, current_time(), theme.muted, 14, true)
    if party then draw_party(theme) else draw_pet(theme) end
    for i = 1, 3 do
        box(142 + (i - 1) * 14, 205, i == state.pet and 10 or 5, 4,
            i == state.pet and theme.text or theme.leaf, 2)
    end
    if show_caption then
        local message = state.action == "greet" and (chinese() and pet.hello or pet.hello_en)
            or words(captions[state.action])
        if state.action == "idle" then
            message = words(hints[math.floor(state.elapsed / 3200) % #hints + 1])
        elseif state.quiet and state.action == "sleep" then
            message = chinese() and "静静陪你，做一个软软的梦" or "Quiet company, soft little dreams"
        elseif party and state.elapsed >= PARTY_MS - 1600 then
            message = chinese() and "下次再一起玩吧！" or "Let's play together again soon!"
        end
        if state.clock < state.artwork_notice_until then
            message = chinese() and "合演素材缺失，请重新安装" or "Trio artwork missing. Reinstall app"
        end
        if state.clock < state.notice_until then
            message = chinese() and "未能保存，下次需重新选择" or "Save failed. Please select next time"
        end
        box(8, 214, 304, 23, theme.panel, 11)
        text(12, 218, 296, message, theme.text, 14, true)
    end
    lv_canvas_frame_end(canvas)
end

function APP.stop()
    if not APP.running then return end
    APP.running = false
    if APP.timer then APP.timer:unregister(); APP.timer = nil end
    for _, route in ipairs(APP.routes or {}) do pcall(httpd.unregister, route[1], route[2]) end
    APP.routes, APP.route_base = {}, nil
    for _, code in ipairs(APP.keys or {}) do key.off(code) end
    if canvas then lv_obj_del(canvas); canvas = nil end
    sprites, APP.assets, party_sprites, APP.party_assets = nil, nil, nil, nil
    if font then lv_font_free(font); font = nil end
    if _G.CHIIKAWA_APP == APP then _G.CHIIKAWA_APP = nil end
end
local function frame_interval()
    return (state.action == "idle" or state.action == "sleep") and REST_MS or FRAME_MS
end
local function start_web(after_change)
    if not (httpd and httpd.dynamic and httpd.unregister and app.route_base
        and sjson and sjson.encode and sjson.decode) then return end
    local ok, base = pcall(app.route_base)
    if not ok or type(base) ~= "string" or not base:match("^/[%w_/-]+$") then return end
    base = base:gsub("/+$", "")
    if base == "" then return end
    APP.routes = {}
    local function response(status, kind, body)
        return { status = status, type = kind, body = body,
            headers = { ["cache-control"] = "no-store", ["connection"] = "close" } }
    end
    local function json_response(status, value)
        return response(status, "application/json; charset=utf-8", sjson.encode(value))
    end
    local function snapshot()
        return { ok = true, settings = APP.get_settings(), version = APP.version,
            action = state.action, clock = current_time(), artwork_available = party_sprites ~= nil }
    end
    local function body(req)
        local chunks, size = {}, 0
        while true do
            local chunk = req.getbody()
            if not chunk or chunk == "" then break end
            size = size + #chunk
            if size > 1024 then error("request_too_large") end
            chunks[#chunks + 1] = chunk
        end
        return sjson.decode(table.concat(chunks))
    end
    local function route(method, path, handler)
        local err = httpd.dynamic(method, path, function(req)
            if not APP.running or app.exiting() then
                return json_response("503 Service Unavailable", { ok = false, error = "app_stopped" })
            end
            return handler(req)
        end)
        if err then error(tostring(err)) end
        APP.routes[#APP.routes + 1] = { method, path }
    end
    local function resource(name, kind)
        return function()
            local read_ok, value = pcall(file.getcontents, BASE .. name)
            if not read_ok or type(value) ~= "string" then
                return response("503 Service Unavailable", "text/plain; charset=utf-8", "Please reinstall the complete chiikawa app.")
            end
            return response("200 OK", kind, value)
        end
    end
    local registered, err = pcall(function()
        route(httpd.GET, base, function()
            local res = response("302 Found", "text/plain", "redirect")
            res.headers.location = base .. "/"
            return res
        end)
        route(httpd.GET, base .. "/", resource("settings.html", "text/html; charset=utf-8"))
        route(httpd.GET, base .. "/icon.png", resource("main.png", "image/png"))
        route(httpd.GET, base .. "/api/settings", function() return json_response("200 OK", snapshot()) end)
        route(httpd.POST, base .. "/api/settings", function(req)
            local parsed, value = pcall(body, req)
            if not parsed then return json_response("400 Bad Request", { ok = false, error = "invalid_settings" }) end
            local saved, why = APP.configure(value)
            if not saved then
                return json_response(why == "save_failed" and "500 Internal Server Error" or "400 Bad Request", { ok = false, error = why })
            end
            after_change()
            return json_response("200 OK", snapshot())
        end)
        route(httpd.POST, base .. "/api/action", function(req)
            local parsed, value = pcall(body, req)
            if not parsed or type(value) ~= "table" then
                return json_response("400 Bad Request", { ok = false, error = "invalid_action" })
            end
            if value.action == "party" then
                local performed, why = APP.celebrate()
                if not performed then return json_response("409 Conflict", { ok = false, error = why }) end
            elseif value.action == "signature" then APP.feed()
            elseif value.action == "love" then APP.interact()
            else return json_response("400 Bad Request", { ok = false, error = "invalid_action" }) end
            after_change()
            return json_response("200 OK", snapshot())
        end)
    end)
    if registered then APP.route_base = base
    else
        for _, entry in ipairs(APP.routes) do pcall(httpd.unregister, entry[1], entry[2]) end
        APP.routes = {}
        print("[chiikawa] Web settings unavailable: " .. tostring(err))
    end
end
local function start()
    restore()
    if lv_font_load then
        local ok, handle = pcall(lv_font_load, BASE .. "font/ui_14.bin")
        if ok and type(handle) == "number" and handle > 0 then font = handle end
    end
    lv_obj_clean(lv_scr_act())
    canvas = assert(lv_canvas_create(lv_scr_act(), 320, 240, LV_IMG_CF_TRUE_COLOR), "Canvas allocation failed")
    lv_obj_set_pos(canvas, 0, 0)
    load_sprites()
    party_sprites, APP.party_assets = load_bank("party", 88, 100, 6)
    if not party_sprites then state.artwork_notice_until = state.clock + 6000 end
    if state.quiet then begin("sleep") end
    APP.keys = {}
    local last_tick = millis()
    local interval = frame_interval()
    local function sync_interval()
        local next_interval = frame_interval()
        if APP.timer and interval ~= next_interval then
            interval = next_interval
            APP.timer:interval(interval)
        end
    end
    local function after_change()
        last_tick = millis()
        sync_interval()
        APP.render()
    end
    local function bind(code, short, long)
        if not code then return end
        APP.keys[#APP.keys + 1] = code
        key.on(code, function(event)
            if not APP.running then return end
            if app.exiting() then APP.stop(); return end
            local callback = event == key.SHORT and short or event == key.LONG_START and long
            if callback then
                callback()
                after_change()
            end
        end)
    end
    -- These are firmware direction events, not a claim that physical arrow keys exist.
    -- Keep the optional mappings; do not guess a raw IMU gesture implementation.
    bind(key.LEFT, function() APP.select(-1) end)
    bind(key.RIGHT, function() APP.select(1) end)
    bind(key.UP, APP.interact, APP.feed)
    bind(key.DOWN, APP.play, APP.toggle_quiet)
    -- HOME stays with the firmware. No global brightness/CPU changes.
    APP.render()
    APP.timer = assert(tmr.create(), "Timer allocation failed")
    assert(APP.timer:alarm(interval, tmr.ALARM_AUTO, function()
        if not APP.running then return end
        if app.exiting() then APP.stop(); return end
        local now = millis()
        local dt = (now - last_tick) % 4294967296
        last_tick = now
        APP.update(dt)
        sync_interval()
        APP.render()
    end), "Timer start failed")
    -- The firmware owns the shared HTTP server; only register this app's own routes.
    start_web(after_change)
end
local ok, err = pcall(start)
if not ok then APP.stop(); error(err) end
