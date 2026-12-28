-- Runs any of the Life clocks in Golly at the right speed, set to the current time.
-- Open one of the clock .rle files first, then run this script. Press Escape to stop.
local g = golly()

if g.getgen() ~= "0" then g.reset() end      -- back to the starting pattern
local pop = tonumber(g.getpop())
local rate                                    -- generations per second
local labeled = g.getrule():sub(1, 11) == "LifeHistory"
if labeled then rate = 1                      -- compact clock with labels
elseif pop == 725 then rate = 120                 -- hours, minutes and seconds clock
elseif pop == 479 then rate = 1               -- quarter-hour track clock
elseif pop == 468 or pop == 489 or pop == 482 then rate = 1 -- compact clock
else g.exit("Open one of the Life clock patterns at generation 0 first.") end

-- seconds after 12:00:00 at generation 0
local offset = 0
if g.getinfo():find("11:55:12", 1, true) then offset = 42912
elseif g.getinfo():find("12:04:12", 1, true) then offset = 252 end

local function run(n) if n > 0 then g.run(n) end end

-- jump to the current time with HashLife
local d = os.date("*t")
local began = g.millisecs()
g.show("Setting the clock...")
if not labeled then g.setalgo("HashLife") end
run(((d.hour % 12) * 3600 + d.min * 60 + d.sec - offset) % 43200 * rate)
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
