-- One-shot native SD descriptor probe. Never included in the runtime package.
local files, lines = {}, {"firmware=" .. tostring(sys.version())}
for i=1,20 do
    local ok, fd = pcall(file.open,"/sd/apps/aquarium/assets/jelly_r.gif","r")
    lines[#lines+1] = "open " .. i .. "=" .. tostring(ok and fd ~= nil)
    if ok and fd then files[#files+1] = fd else break end
end
for _,fd in ipairs(files) do fd:close() end
local ok,usage=pcall(sys.usage)
if ok then lines[#lines+1] = "usage=" .. sjson.encode(usage) end
file.putcontents("/sd/apps/aquarium/file-probe.log",table.concat(lines,"\n"))
