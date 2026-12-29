#Requires -Version 5.1
# No device or network required. Exercise the same projection as inspect-host.
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/../../scripts/host/Inventory.ps1"
. "$PSScriptRoot/../../scripts/host/Providers.ps1"
$script:assertions = 0

function Assert-Inventory {
    param([bool] $Condition, [string] $Description)
    if (-not $Condition) { throw "Inventory regression: $Description" }
    $script:assertions++
}

function New-HostFixture {
    return @{
        time = '2026-10-17T01:02:03.2300000Z'
        os = @{Caption='Microsoft Windows 11 Pro'; BuildNumber='26200'; OSArchitecture='64-bit'
               TotalVisibleMemorySize=16000000; FreePhysicalMemory=8000000}
        revision = 123
        cpu = @(@{Name='AMD Ryzen 5 7000'; NumberOfCores=6; NumberOfLogicalProcessors=12})
        modules = @(@{Capacity=8GB}, @{Capacity=8GB})
        graphics = @(@{Name='NVIDIA Test 6GB'; AdapterRAM=4GB-1MB; DriverVersion='30.0.15.1000'})
        drivers = @(@{DriverDesc='NVIDIA Test 6GB'; 'HardwareInformation.qwMemorySize'=6GB})
        volumes = @{project=@{total=400GB; free=300GB}; system=@{total=100GB; free=80GB}}
        sameVolume = $false
        python = '3.12.10 AMD64 2.15.0+cpu'
        node = '26.13.1,x64'
        uv = 'uv 0.9.21 (build)'
        toolkit = 'Cuda compilation tools, release 13.4, V13.4.92'
        smi = "CUDA version : Deprecated`nCUDA UMD version : 13.4"
        gpus = '0, NVIDIA Test 6GB, 617.42, 6144, 3072, 45, 4.15, 0'
    }
}

$good = ConvertTo-SynapseInventory (New-HostFixture)
Assert-Inventory $good.complete 'single unambiguous adapter'
Assert-Inventory ($good.selected_device -eq 'gpu-0') 'default adapter'
Assert-Inventory ($good.adapters[0].dedicated_bytes -eq 6GB) 'prefer 64-bit memory'
Assert-Inventory ($good.notes -contains 'gpu-0.cim_adapter_ram_mismatch') 'flag truncated counter'
Assert-Inventory ($good.ram.installed_bytes -eq 16GB -and $good.ram.available_bytes -eq (8000000 * 1KB)) 'RAM units'
Assert-Inventory ($good.adapters[0].utilization_percent -eq 0) 'valid zero sensor'
Assert-Inventory ($good.tools.cuda_driver_capability -eq '13.4' -and $good.tools.cuda_toolkit -eq '13.4.92') 'toolkit and driver'
Assert-Inventory ($good.tools.torch_metadata -eq '2.15.0+cpu' -and $null -eq $good.tools.wheel_runtime) 'unprobed runtime'

$f = New-HostFixture
$f.gpus = '0, NVIDIA Test 6GB, 617.42, 6144, 0, [N/A], N/A, [Not Supported]'
$f.smi = 'CUDA Version : 12.6'
$f.node = $f.toolkit = $f.uv = $null
$f.python = '3.12.10 AMD64 -'
$r = ConvertTo-SynapseInventory $f
Assert-Inventory ($r.complete -and $r.notes -contains 'gpu-0.temperature_unavailable') 'missing optional sensors'
Assert-Inventory ($null -eq $r.adapters[0].power_w -and $null -eq $r.adapters[0].utilization_percent) 'unknown metrics stay null'
Assert-Inventory ($r.adapters[0].available_bytes -eq 0 -and $null -ne $r.adapters[0].available_bytes) 'zero free VRAM is measured'
Assert-Inventory ($r.tools.cuda_driver_capability -eq '12.6' -and $null -eq $r.tools.cuda_toolkit) 'older driver, absent toolkit'
Assert-Inventory ($null -eq $r.tools.torch_metadata -and $r.notes -contains 'tools.torch_metadata_unavailable') 'absent distribution'
Assert-Inventory ($r.tools.python -eq '3.12.10' -and $null -eq $r.tools.node) 'independent tools'

$f = New-HostFixture
$f.graphics += @{Name='Intel UHD Graphics'; AdapterRAM=1GB}
$r = ConvertTo-SynapseInventory $f
Assert-Inventory (-not $r.complete -and $null -eq $r.selected_device) 'require explicit selection on two adapters'
Assert-Inventory ((ConvertTo-SynapseInventory $f 'gpu-0').complete) 'explicit verified device'
Assert-Inventory (-not (ConvertTo-SynapseInventory $f 'gpu-1').complete) 'unverified adapter memory'
Assert-Inventory (-not (ConvertTo-SynapseInventory $f 'gpu-17').complete) 'invalid device'
Assert-Inventory ((ConvertTo-SynapseInventory $f 'cpu').complete) 'explicit CPU'
$f.graphics[1].Name = 'NVIDIA Test 6GB'
Assert-Inventory (-not (ConvertTo-SynapseInventory $f 'gpu-0').complete) 'ambiguous duplicate model'

$f = New-HostFixture
$f.drivers[0].'HardwareInformation.qwMemorySize' = 8GB
$r = ConvertTo-SynapseInventory $f
Assert-Inventory (-not $r.complete -and $null -eq $r.adapters[0].dedicated_bytes) 'conflicting independent readings'
$f.gpus = $null
Assert-Inventory ((ConvertTo-SynapseInventory $f).adapters[0].memory_source -eq 'windows_registry') 'registry fallback'
$f.drivers = @()
Assert-Inventory (-not (ConvertTo-SynapseInventory $f).complete) 'never infer physical capacity from narrow CIM'
$f.graphics = @()
Assert-Inventory ((ConvertTo-SynapseInventory $f 'cpu').complete) 'no adapters, explicit CPU'

$f = New-HostFixture
$f.volumes.project = $null
$r = ConvertTo-SynapseInventory $f
Assert-Inventory (-not $r.complete -and $null -eq $r.volumes.project.available_bytes) 'permission denied'
$f.volumes.project = @{total=80GB; free=81GB}
Assert-Inventory (-not (ConvertTo-SynapseInventory $f).complete) 'impossible storage'
$f.volumes.project.free = 0
$f.sameVolume = $true
$r = ConvertTo-SynapseInventory $f
Assert-Inventory ($r.volumes.Count -eq 1 -and $r.system_volume -eq 'project') 'deduplicate shared volume'
Assert-Inventory ($r.complete -and $r.volumes.project.available_bytes -eq 0) 'inventory is separate from admission'
$f.modules[1].Capacity = $null
Assert-Inventory (-not (ConvertTo-SynapseInventory $f).complete) 'partial installed memory'
Assert-Inventory (-not (ConvertTo-SynapseInventory @{}).complete) 'all providers missing'
Assert-Inventory ($null -eq (Read-SynapseVolume 'not-a-volume')) 'unsupported storage route'

$f = New-HostFixture
$f.extra = 'PRIVATE_CANARY'
$f.cpu[0].Name = 'AMD X:\PRIVATE_CANARY'
$f.os.Caption = 'Microsoft Windows 11 <PRIVATE_CANARY>'
$f.os.SerialNumber = 'PRIVATE_CANARY'
$f.graphics[0].Name = 'NVIDIA secret PRIVATE_CANARY'
$f.volumes.system.path = 'PRIVATE_CANARY'
$f.node = '26.0.0,x64,PRIVATE_CANARY'
$f.uv = 'uv 0.9.21 (PRIVATE_CANARY)'
$f.python = '3.12.10 AMD64 PRIVATE_CANARY'
$f.time = 'PRIVATE_CANARY'
$f.gpus = 'PRIVATE_CANARY'
$r = ConvertTo-SynapseInventory $f 'PRIVATE_CANARY'
$json = $r | ConvertTo-Json -Depth 10 -Compress
Assert-Inventory (-not $r.complete -and $json -notmatch 'PRIVATE_CANARY|SerialNumber|X:\\') 'never copy paths, identifiers, errors, arguments or free text'
Assert-Inventory (($json | ConvertFrom-Json).adapters -is [array]) 'one-item array round trip'
Assert-Inventory ((ConvertTo-SynapseInventory (New-HostFixture)).complete) 'provider recovery'
Write-Output "Passed $script:assertions inventory assertions."
