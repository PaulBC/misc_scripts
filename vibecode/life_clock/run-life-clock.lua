-- Runs any of the Life clocks in Golly at the right speed, set to the current time.
-- Open one of the clock .rle files first, then run this script. Press Escape to stop.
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

local function run(n) if n > 0 then g.run(n) end end

-- jump to the current time with HashLife
local d = os.date("*t")
local began = g.millisecs()
g.show("Setting the clock...")
if not labeled then g.setalgo("HashLife") end
run((d.hour * 3600 + d.min * 60 + d.sec - offset) % day * rate)
if not labeled then g.setalgo("QuickLife") end
g.fit()

-- keep pace with real time, including the time the jump took
local done = 0
while true do
    local due = math.floor((g.millisecs() - began) / 1000 * rate)
    if due > done then
        run(due - done)
        done = due
        g.show(os.date("%I:%M:%S"))
        g.update()
    end
    g.sleep(5)
end
