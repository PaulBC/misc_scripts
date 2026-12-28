-- Sets a Life clock to a time you type, such as 04:12:36, and stops there.
-- Open one of the clock .rle files first, then run this script.
local g = golly()

if g.getgen() ~= "0" then g.reset() end      -- back to the starting pattern
local pop = tonumber(g.getpop())
local labeled = g.getrule():sub(1, 11) == "LifeHistory"
local info = g.getinfo()

local rate                                    -- generations per second
if labeled or pop == 479 or pop == 468 or pop == 482 or pop == 489 then rate = 1
elseif pop == 725 then rate = 120             -- hours, minutes and seconds clock
else g.exit("Open one of the Life clock patterns first.") end

-- time shown at generation 0, in seconds after 12:00:00
local offset = 0
if info:find("11:55:12", 1, true) then offset = 42912
elseif info:find("12:04:12", 1, true) then offset = 252 end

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
