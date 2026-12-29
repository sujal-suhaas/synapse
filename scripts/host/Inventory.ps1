# Raw providers are never copied into a report. Parse each allowed field independently.
function Get-SynapseText {
    param($Value, [string] $Pattern)
    $text = ([string]$Value).Trim()
    if ($text.Length -le 120 -and $text -match ('\A(?:' + $Pattern + ')\z')) { return $text }
    return $null
}

function Get-SynapseCount {
    param($Value, [long] $Factor = 1, [switch] $AllowZero)
    [long] $number = 0
    if ([string]$Value -notmatch '^\d+$' -or -not [long]::TryParse([string]$Value, [ref]$number)) { return $null }
    if ($number -eq 0 -and -not $AllowZero) { return $null }
    if ($number -gt [long]::MaxValue / $Factor) { return $null }
    return [long]($number * $Factor)
}

function Get-SynapseModel {
    param($Value)
    $name = Get-SynapseText $Value '(?:AMD|Intel|NVIDIA|Microsoft|Qualcomm|ARM)[a-zA-Z0-9 ()+._-]{2,100}'
    if ($name -and $name -notmatch '\d{10}|[a-f0-9]{8}-|(?:token|secret|serial|password|username|hostname)') {
        return $name
    }
}

function Get-SynapseNvidia {
    param([string] $Rows)
    foreach ($line in ($Rows -split '\r?\n')) {
        $parts = $line -split '\s*,\s*'
        if ($parts.Count -ne 8 -or $parts[0] -notmatch '^\d{1,3}$') { continue }
        $name = Get-SynapseModel $parts[1]
        if ($name -notlike 'NVIDIA *') { continue }
        $power = $null
        if ($parts[6] -match '^\d{1,4}(\.\d{1,3})?$') {
            $power = [double]::Parse($parts[6], [CultureInfo]::InvariantCulture)
        }
        $temp = Get-SynapseCount $parts[5] -AllowZero
        $util = Get-SynapseCount $parts[7] -AllowZero
        [pscustomobject]@{
            model = $name
            index = [int] $parts[0]
            driver = Get-SynapseText $parts[2] '\d{2,4}\.\d{1,4}(\.\d{1,4})?'
            total = Get-SynapseCount $parts[3] 1MB
            free = Get-SynapseCount $parts[4] 1MB -AllowZero
            temperature = $(if ($temp -le 150) { $temp })
            watts = $power
            utilization = $(if ($util -le 100) { $util })
        }
    }
}

function ConvertTo-SynapseAdapter {
    param($Gpu, [int] $Index, $Source, $Nvidia, $Notes)
    $id = 'gpu-' + $Index
    $name = Get-SynapseModel $Gpu.Name
    $legacy = Get-SynapseCount $Gpu.AdapterRAM
    $registry = $null
    $vendor = $null
    # A model name cannot disambiguate two identical physical boards.
    $peers = @($Source.graphics | Where-Object { $_.Name -eq $name })
    if ($name -and $peers.Count -eq 1) {
        $driver = @($Source.drivers | Where-Object { $_.DriverDesc -eq $name })
        if ($driver.Count -eq 1) {
            $registry = Get-SynapseCount $driver[0].'HardwareInformation.qwMemorySize'
        }
        $matchesByName = @($Nvidia | Where-Object { $_.model -eq $name })
        if ($matchesByName.Count -eq 1) { $vendor = $matchesByName[0] }
    } else { $Notes.Add("$id.model_unavailable_or_ambiguous") }

    $bytes = $registry
    $method = if ($registry) { 'windows_registry' }
    if ($vendor.total) {
        if ($registry -and [math]::Abs($registry - $vendor.total) -gt 1MB) {
            $Notes.Add("$id.dedicated_memory_conflict")
            $bytes = $method = $null
        } else {
            $bytes = $vendor.total
            $method = 'nvidia_smi'
        }
    }
    if ($legacy -and $bytes -and ($legacy -ne $bytes)) { $Notes.Add("$id.cim_adapter_ram_mismatch") }
    if (-not $bytes) { $Notes.Add("$id.dedicated_memory_unverified") }
    $free = $vendor.free
    if (-not $bytes -or $free -gt $bytes) { $free = $null }
    foreach ($metric in 'temperature','watts','utilization','driver') {
        if ($null -eq $vendor.$metric) { $Notes.Add("$id.$metric" + '_unavailable') }
    }
    if ($null -eq $free) { $Notes.Add("$id.free_memory_unavailable") }
    return [ordered]@{
        alias = $id
        model = $name
        windows_driver = Get-SynapseText $Gpu.DriverVersion '\d{1,6}(?:\.\d{1,6}){1,3}'
        dedicated_bytes = $bytes
        memory_source = $method
        windows_registry_bytes = $registry
        cim_adapter_ram_bytes = $legacy
        nvidia_index = $vendor.index
        nvidia_driver = $vendor.driver
        available_bytes = $free
        temperature_c = $vendor.temperature
        power_w = $vendor.watts
        utilization_percent = $vendor.utilization
    }
}

function ConvertTo-SynapseTools {
    param($Source, $Notes)
    $python = $arch = $torch = $node = $nodeArch = $uv = $cuda = $toolkit = $null
    if ($Source.python -match '\A(\d+\.\d+\.\d+) (AMD64|x86|ARM64) (-|[0-9]+\.[0-9]+\.[0-9]+(?:\+(?:cpu|cu\d+))?)\z') {
        $python = $Matches[1]
        $arch = $Matches[2]
        if ($Matches[3] -ne '-') { $torch = $Matches[3] }
    }
    if ($Source.node -match '\A(\d+\.\d+\.\d+),(x64|ia32|arm64)\z') {
        $node = $Matches[1]
        $nodeArch = $Matches[2]
    }
    if ($Source.uv -match '^uv (\d+\.\d+\.\d+)\b') { $uv = $Matches[1] }
    if ($Source.smi -match '(?m)^\s*CUDA (?:UMD )?version\s*:\s*(\d+\.\d+)\s*$') { $cuda = $Matches[1] }
    if ($Source.toolkit -match '(?m)^Cuda compilation tools, release [0-9.]+, V(\d+\.\d+\.\d+)\s*$') { $toolkit = $Matches[1] }
    $tools = [ordered]@{
        python = $python
        python_arch = $arch
        node = $node
        node_arch = $nodeArch
        uv = $uv
        cuda_driver_capability = $cuda
        cuda_toolkit = $toolkit
        torch_metadata = $torch
        wheel_runtime = $null
        framework_probe = 'not_run'
    }
    foreach ($key in $tools.Keys) {
        if ($null -eq $tools[$key]) {
            if ($key -eq 'wheel_runtime') { $Notes.Add('wheel_runtime.not_probed') }
            else { $Notes.Add("tools.$key" + '_unavailable') }
        }
    }
    return $tools
}

function ConvertTo-SynapseInventory {
    param([hashtable] $Source, [string] $Adapter = 'auto')
    $notes = [Collections.Generic.List[string]]::new()
    $missing = [Collections.Generic.List[string]]::new()
    $os = [ordered]@{
        edition = Get-SynapseText $Source.os.Caption 'Microsoft Windows (?:10|11) [A-Za-z0-9 ()-]{1,45}'
        build = Get-SynapseCount $Source.os.BuildNumber
        revision = Get-SynapseCount $Source.revision -AllowZero
        architecture = Get-SynapseText $Source.os.OSArchitecture '(?:32|64)-bit|ARM64'
    }
    if (-not $os.edition -or -not $os.build -or -not $os.architecture) { $missing.Add('os.incomplete') }
    if ($null -eq $os.revision) { $notes.Add('os.revision_unavailable') }
    $cpus = @(foreach ($chip in $Source.cpu) {
        if ($null -eq $chip) { continue }
        $item = [ordered]@{
            model = Get-SynapseModel $chip.Name
            physical_cores = Get-SynapseCount $chip.NumberOfCores
            logical_cores = Get-SynapseCount $chip.NumberOfLogicalProcessors
        }
        if (-not $item.model -or -not $item.physical_cores -or $item.logical_cores -lt $item.physical_cores) {
            $missing.Add('cpu.incomplete')
        }
        $item
    })
    if (-not $cpus.Count) { $missing.Add('cpu.unavailable') }

    $installed = $null
    foreach ($module in $Source.modules) {
        $size = Get-SynapseCount $module.Capacity
        if (-not $size) { $installed = $null; break }
        $installed = [long]$installed + $size
    }
    $visible = Get-SynapseCount $Source.os.TotalVisibleMemorySize 1KB
    $available = Get-SynapseCount $Source.os.FreePhysicalMemory 1KB -AllowZero
    if ($available -gt $visible -or $visible -gt $installed) {
        $notes.Add('ram.conflicting_counters')
        $available = $null
    }
    if (-not $installed -or -not $visible -or $null -eq $available) { $missing.Add('ram.incomplete') }
    $volumes = [ordered]@{}
    foreach ($alias in 'project','system') {
        if ($alias -eq 'system' -and $Source.sameVolume -eq $true) { continue }
        $volume = $Source.volumes.$alias
        $total = Get-SynapseCount $volume.total
        $free = Get-SynapseCount $volume.free -AllowZero
        if (-not $total -or $null -eq $free -or $free -gt $total) {
            $missing.Add("$alias.volume_unavailable_or_inconsistent")
            $free = $null
        }
        $volumes[$alias] = [ordered]@{total_bytes = $total; available_bytes = $free}
    }

    $nvidia = @(Get-SynapseNvidia $Source.gpus)
    $index = 0
    $adapters = @(foreach ($gpu in $Source.graphics) {
        if ($null -eq $gpu) { continue }
        ConvertTo-SynapseAdapter $gpu $index $Source $nvidia $notes
        $index++
    })
    $selection = $null
    if ($Adapter -eq 'cpu') { $selection = 'cpu' }
    elseif ($Adapter -eq 'auto' -and $adapters.Count -eq 1) { $selection = $adapters[0].alias }
    elseif ($Adapter -match '^gpu-\d{1,3}$' -and $Adapter -in $adapters.alias) {
        $selection = $Adapter.ToLowerInvariant()
    }
    if (-not $selection) { $missing.Add('adapter.explicit_selection_required') }
    foreach ($gpu in $adapters) {
        if ($selection -eq $gpu.alias -and (-not $gpu.model -or -not $gpu.dedicated_bytes)) {
            $missing.Add('adapter.selected_device_unverified')
        }
    }
    if (-not $adapters.Count) { $notes.Add('graphics.unavailable') }
    $tools = ConvertTo-SynapseTools $Source $notes
    $timestamp = Get-SynapseText $Source.time '\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,7})?Z'
    if (-not $timestamp) { $missing.Add('timestamp.unavailable') }
    return [ordered]@{
        schema = 1
        captured_utc = $timestamp
        complete = ($missing.Count -eq 0)
        missing = $missing.ToArray()
        notes = $notes.ToArray()
        os = $os
        cpus = $cpus
        ram = [ordered]@{installed_bytes = $installed; visible_bytes = $visible; available_bytes = $available}
        adapters = $adapters
        selected_device = $selection
        volumes = $volumes
        system_volume = $(if ($Source.sameVolume -eq $true) { 'project' } else { 'system' })
        tools = $tools
    }
}
