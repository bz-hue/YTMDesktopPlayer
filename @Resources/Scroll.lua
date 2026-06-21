local ScrollX = 0
local State = "WaitStart" -- "WaitStart", "Scroll", "WaitEnd"
local WaitCounter = 0
local ContainerWidth = 400
local Speed = 2.0 -- pixels per step (running every 20ms)
local StartDelay = 150 -- in steps (150 * 20ms = 3 seconds)
local EndDelay = 150 -- in steps (3 seconds)
local Padding = 60 -- pixels of padding at the end of the text before looping
local LastTrack = ""

function Initialize()
    ContainerWidth = tonumber(SELF:GetOption('Width', '400'))
    Speed = tonumber(SELF:GetOption('Speed', '2.0'))
    StartDelay = tonumber(SELF:GetOption('StartDelay', '150'))
    EndDelay = tonumber(SELF:GetOption('EndDelay', '150'))
    Padding = tonumber(SELF:GetOption('Padding', '60'))
    
    ScrollX = 0
    State = "WaitStart"
    WaitCounter = 0
    LastTrack = ""
end

function Update()
    local track = SKIN:GetVariable('TrackName', '')
    if track ~= LastTrack then
        LastTrack = track
        ScrollX = 0
        State = "WaitStart"
        WaitCounter = 0
        SKIN:Bang('!SetVariable', 'ScrollX', 0)
        SKIN:Bang('!UpdateMeter', 'MeterTrackName')
        SKIN:Bang('!Redraw')
    end
    return ScrollX
end

function ScrollStep()
    local meter = SKIN:GetMeter('MeterTrackName')
    if not meter then return end
    
    local textWidth = meter:GetW()
    local track = SKIN:GetVariable('TrackName', '')
    if textWidth <= ContainerWidth or track == "YTMDesktop 未起動" or track == "YTMDesktopが起動していません" then
        if ScrollX ~= 0 then
            ScrollX = 0
            SKIN:Bang('!SetVariable', 'ScrollX', 0)
            SKIN:Bang('!UpdateMeter', 'MeterTrackName')
            SKIN:Bang('!Redraw')
        end
        return
    end
    
    local limit = textWidth - ContainerWidth + Padding

    if State == "WaitStart" then
        WaitCounter = WaitCounter + 1
        if WaitCounter >= StartDelay then
            State = "Scroll"
            WaitCounter = 0
        end
    elseif State == "Scroll" then
        ScrollX = ScrollX - Speed
        if -ScrollX >= limit then
            ScrollX = -limit
            State = "WaitEnd"
            WaitCounter = 0
        end
        SKIN:Bang('!SetVariable', 'ScrollX', math.floor(ScrollX))
        SKIN:Bang('!UpdateMeter', 'MeterTrackName')
        SKIN:Bang('!Redraw')
    elseif State == "WaitEnd" then
        WaitCounter = WaitCounter + 1
        if WaitCounter >= EndDelay then
            ScrollX = 0
            State = "WaitStart"
            WaitCounter = 0
            SKIN:Bang('!SetVariable', 'ScrollX', 0)
            SKIN:Bang('!UpdateMeter', 'MeterTrackName')
            SKIN:Bang('!Redraw')
        end
    end
end
