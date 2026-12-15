local API_URL = "https://YOUR-API-NAME.onrender.com"
local SCRIPT_URL = "https://raw.githubusercontent.com/jaycedoll/vaut/refs/heads/main/s"

local Players = game:GetService("Players")
local HttpService = game:GetService("HttpService")
local player = Players.LocalPlayer

local function getRequest()
    if typeof(request) == "function" then return request end
    if syn and typeof(syn.request) == "function" then return syn.request end
    if http and typeof(http.request) == "function" then return http.request end
    error("This environment does not expose an HTTP request function.")
end

local function getDeviceId()
    local filename = "gjrls_install_id.txt"
    if type(isfile) == "function" and type(readfile) == "function"
       and type(writefile) == "function" then
        if isfile(filename) then
            local saved = readfile(filename)
            if type(saved) == "string" and #saved >= 8 then
                return saved
            end
        end
        local newId = HttpService:GenerateGUID(false)
        writefile(filename, newId)
        return newId
    end

    if type(getgenv) == "function" then
        local env = getgenv()
        if env.GJRL_DEVICE_ID then return env.GJRL_DEVICE_ID end
        env.GJRL_DEVICE_ID = HttpService:GenerateGUID(false)
        return env.GJRL_DEVICE_ID
    end

    return HttpService:GenerateGUID(false)
end

local function showKeyPrompt()
    local gui = Instance.new("ScreenGui")
    gui.Name = "GjrlsKeyPrompt"
    gui.ResetOnSpawn = false

    local frame = Instance.new("Frame")
    frame.Size = UDim2.fromOffset(330, 190)
    frame.Position = UDim2.new(0.5, -165, 0.5, -95)
    frame.BackgroundColor3 = Color3.fromRGB(30, 20, 38)
    frame.Parent = gui
    Instance.new("UICorner", frame).CornerRadius = UDim.new(0, 12)

    local title = Instance.new("TextLabel")
    title.Size = UDim2.new(1, -20, 0, 36)
    title.Position = UDim2.fromOffset(10, 8)
    title.BackgroundTransparency = 1
    title.Text = "KEY SYSTEM"
    title.TextColor3 = Color3.fromRGB(245, 205, 255)
    title.TextSize = 18
    title.Font = Enum.Font.GothamBold
    title.Parent = frame

    local input = Instance.new("TextBox")
    input.Size = UDim2.new(1, -30, 0, 38)
    input.Position = UDim2.fromOffset(15, 58)
    input.BackgroundColor3 = Color3.fromRGB(48, 37, 57)
    input.PlaceholderText = "Enter your key"
    input.Text = ""
    input.TextColor3 = Color3.new(1, 1, 1)
    input.PlaceholderColor3 = Color3.fromRGB(180, 165, 190)
    input.TextSize = 14
    input.Font = Enum.Font.Gotham
    input.ClearTextOnFocus = false
    input.Parent = frame
    Instance.new("UICorner", input).CornerRadius = UDim.new(0, 8)

    local status = Instance.new("TextLabel")
    status.Size = UDim2.new(1, -30, 0, 24)
    status.Position = UDim2.fromOffset(15, 102)
    status.BackgroundTransparency = 1
    status.Text = "Enter your Discord key to continue."
    status.TextColor3 = Color3.fromRGB(205, 190, 215)
    status.TextSize = 12
    status.Font = Enum.Font.Gotham
    status.Parent = frame

    local button = Instance.new("TextButton")
    button.Size = UDim2.new(1, -30, 0, 38)
    button.Position = UDim2.fromOffset(15, 137)
    button.BackgroundColor3 = Color3.fromRGB(175, 90, 220)
    button.Text = "VERIFY KEY"
    button.TextColor3 = Color3.new(1, 1, 1)
    button.TextSize = 14
    button.Font = Enum.Font.GothamBold
    button.Parent = frame
    Instance.new("UICorner", button).CornerRadius = UDim.new(0, 8)

    gui.Parent = player:WaitForChild("PlayerGui")

    local finished, enteredKey = false, nil
    button.MouseButton1Click:Connect(function()
        local candidate = input.Text:gsub("%s+", "")
        if #candidate < 8 then
            status.Text = "Please enter a valid-looking key."
            return
        end
        enteredKey = candidate
        finished = true
        button.Text = "CHECKING..."
    end)

    repeat task.wait() until finished
    gui:Destroy()
    return enteredKey
end

local key = showKeyPrompt()
local deviceId = getDeviceId()
local httpRequest = getRequest()

local verifyResponse = httpRequest({
    Url = API_URL .. "/v1/verify",
    Method = "POST",
    Headers = { ["Content-Type"] = "application/json" },
    Body = HttpService:JSONEncode({
        key = key,
        device_id = deviceId
    })
})

if not verifyResponse or verifyResponse.StatusCode ~= 200 then
    error("Gjrls verification service is unavailable.")
end

local verifyResult = HttpService:JSONDecode(verifyResponse.Body)
if not verifyResult.authorized then
    error("Gjrls: " .. tostring(verifyResult.message))
end

-- IMPORTANT: This GitHub raw URL is public. Anyone who knows it can fetch
-- the script directly, bypassing this loader. For stronger protection,
-- serve script content from an authenticated API endpoint instead.
local sourceResponse = httpRequest({ Url = SCRIPT_URL, Method = "GET" })
if not sourceResponse or sourceResponse.StatusCode ~= 200 then
    error("Unable to retrieve the script.")
end

local execute = loadstring or load
if not execute then error("Lua compilation is unavailable in this environment.") end
local chunk, err = execute(sourceResponse.Body)
if not chunk then error(err) end
chunk()
