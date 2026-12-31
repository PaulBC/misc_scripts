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

local ampm = info:find(string.format("eriod %d,", 86400 * rate), 1, true)  -- a 24-hour clock, with an AM/PM box
local day = ampm and 86400 or 43200

local offset = 0                              -- time at generation 0, in seconds after midnight or 12:00:00
local h0, m0, s0, half = info:match("Generation 0 is (%d+):(%d%d):(%d%d) ?([AP]?)")
if not h0 then h0, m0, s0 = info:match("(%d+):(%d%d):(%d%d)") end
if h0 then offset = (h0 % 12) * 3600 + m0 * 60 + s0 end
if ampm and half == "P" then offset = offset + 43200 end

local typed = g.getstring("Time to show, such as 4:12:36 PM or 16:12:36:", os.date("%I:%M:%S %p"), "Set the Life clock")
local h, m, rest = typed:match("^%s*(%d+):(%d%d)(.*)$")
local s, pm = (rest or ""):upper():match("^:(%d%d)%s*([AP]?)M?%s*$")
if not s then s = "0"; pm = (rest or "?"):upper():match("^%s*([AP]?)M?%s*$") end
h, m, s = tonumber(h), tonumber(m), tonumber(s)
if not h or not pm or m > 59 or s > 59 or h > 23 or (pm ~= "" and (h < 1 or h > 12)) then
    g.exit("Please type a time like 4:12:36 PM or 16:12:36.")
end
if pm ~= "" then h = h % 12 + (pm == "P" and 12 or 0) end

local gens = (h * 3600 + m * 60 + s - offset) % day * rate
g.show("Setting the clock...")
if not labeled then g.setalgo("HashLife") end
if gens > 0 then g.run(gens) end
g.fit()
g.update()
g.show(string.format("Set to %d:%02d:%02d%s (generation %d)", (h + 11) % 12 + 1, m, s, ampm and (h < 12 and " AM" or " PM") or "", gens))
