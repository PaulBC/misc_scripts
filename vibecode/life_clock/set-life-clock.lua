-- Sets a Life clock to a time you type, such as 04:12:36, and stops there.
-- Open one of the clock .rle files first, then run this script.
local g = golly()

if g.getgen() ~= "0" then g.reset() end      -- back to the starting pattern
local labeled = g.getrule():sub(1, 2) ~= "B3"  -- LifeHistory or LifeClock
local info = g.getinfo()

-- The comments in each clock file give its speed and the time it starts at.
local rate = tonumber(info:match("(%d+) generations per second"))
if not rate then
    if info:find("ne generation per second", 1, true) or info:find("1 gen/s", 1, true) then rate = 1
    else g.exit("Open one of the Life clock patterns first.") end
end
if info:find("[Nn]ot set to a") then g.exit("This clock isn't set to a time of day.") end

local offset = 0                              -- time at generation 0, in seconds after 12:00:00
local h0, m0, s0 = info:match("Generation 0 is (%d+):(%d%d):(%d%d)")
if not h0 then h0, m0, s0 = info:match("(%d+):(%d%d):(%d%d)") end
if h0 then offset = (h0 % 12) * 3600 + m0 * 60 + s0 end

local typed = g.getstring("Time to show (hh:mm or hh:mm:ss):", os.date("%I:%M:%S"), "Set the Life clock")
local h, m, s = typed:match("^%s*(%d+):(%d%d):(%d%d)%s*$")
if not h then
    h, m = typed:match("^%s*(%d+):(%d%d)%s*$")
    s = "0"
end
h, m, s = tonumber(h), tonumber(m), tonumber(s)
if not h or h > 23 or m > 59 or s > 59 then
    g.exit("Please type a time like 04:12:36.")
end

local gens = ((h % 12) * 3600 + m * 60 + s - offset) % 43200 * rate
g.show("Setting the clock...")
if not labeled then g.setalgo("HashLife") end
if gens > 0 then g.run(gens) end
g.fit()
g.update()
g.show(string.format("Set to %d:%02d:%02d (generation %d)", (h + 11) % 12 + 1, m, s, gens))
