# Narrow, read-only providers. Nothing in this file is serialized directly.
function Read-SynapseCim {
    param([string] $Class, [string[]] $Fields)
    try {
        Get-CimInstance -ClassName $Class -Property $Fields -OperationTimeoutSec 5 -ErrorAction Stop |
            Select-Object -Property $Fields
    } catch { return $null }
}

function Read-SynapseVolume {
    param([string] $Root)
    if ($Root -notmatch '^[A-Za-z]:\\$') { return $null }
    try {
        $drive = [IO.DriveInfo]::new($Root)
        if ($drive.DriveType -ne 'Fixed' -or -not $drive.IsReady) { return $null }
        return @{ total = $drive.TotalSize; free = $drive.AvailableFreeSpace }
    } catch { return $null }
}

function Read-SynapseTool {
    param(
        [ValidateSet('python.exe', 'node.exe', 'nvcc.exe', 'nvidia-smi.exe', 'uv.exe')]
        [string] $Name,
        [string] $Arguments
    )
    $process = $null
    try {
        $bin = Get-Command -Name $Name -CommandType Application -ErrorAction Stop |
            Select-Object -First 1 -ExpandProperty Source
        # Do not launch app execution aliases, UNC paths or binaries from the checkout.
        $repo = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')) + '\'
        if ($bin -notmatch '^[A-Za-z]:\\' -or $bin -match '\\Microsoft\\WindowsApps\\' -or
            $bin.StartsWith($repo, [StringComparison]::OrdinalIgnoreCase)) { return $null }

        $process = [Diagnostics.Process]::new()
        $start = $process.StartInfo
        $start.FileName = $bin
        $start.Arguments = $Arguments
        $start.WorkingDirectory = [Environment]::SystemDirectory
        $start.UseShellExecute = $false
        $start.CreateNoWindow = $true
        $start.RedirectStandardOutput = $true
        $start.RedirectStandardError = $true
        $start.EnvironmentVariables.Remove('NODE_OPTIONS')
        $start.EnvironmentVariables.Remove('NODE_COMPILE_CACHE')
        if (-not $process.Start()) { return $null }
        $output = $process.StandardOutput.ReadToEndAsync()
        $discard = $process.StandardError.ReadToEndAsync()
        if (-not $process.WaitForExit(6000)) {
            $process.Kill()
            return $null
        }
        if ($process.ExitCode -ne 0 -or -not $output.Wait(1000)) { return $null }
        return $output.Result.Trim()
    } catch { return $null }
    finally { if ($null -ne $process) { $process.Dispose() } }
}

function Get-SynapseHostSources {
    param([string] $ProjectRoot)

    $project = [IO.Path]::GetPathRoot($ProjectRoot)
    $system = [IO.Path]::GetPathRoot([Environment]::SystemDirectory)
    $volumes = @{ project = Read-SynapseVolume $project }
    if ($system -ne $project) { $volumes.system = Read-SynapseVolume $system }

    $class = 'HKLM:\SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}'
    $drivers = @()
    try {
        $drivers = @(Get-ChildItem -LiteralPath $class -ErrorAction SilentlyContinue |
            Where-Object PSChildName -Match '^\d{4}$' | ForEach-Object {
                Get-ItemProperty -LiteralPath $_.PSPath -Name DriverDesc,'HardwareInformation.qwMemorySize' -ErrorAction SilentlyContinue |
                    Select-Object DriverDesc,'HardwareInformation.qwMemorySize'
            })
    } catch { $drivers = @() }
    $versionKey = 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion'
    $revision = Get-ItemPropertyValue -LiteralPath $versionKey -Name UBR -ErrorAction SilentlyContinue
    # Metadata only. No torch import, environment creation, package install or CUDA allocation.
    $python = "-I -B -c `"import sys,platform,importlib.metadata as m; print(sys.version.split()[0],platform.machine(),next((p.version for p in m.distributions() if p.name=='torch'),'-'))`""
    $gpuQuery = '--query-gpu=index,name,driver_version,memory.total,memory.free,temperature.gpu,power.draw,utilization.gpu --format=csv,noheader,nounits'
    return @{
        time = [DateTime]::UtcNow.ToString('o')
        os = Read-SynapseCim Win32_OperatingSystem Caption,BuildNumber,OSArchitecture,TotalVisibleMemorySize,FreePhysicalMemory
        revision = $revision
        cpu = @(Read-SynapseCim Win32_Processor Name,NumberOfCores,NumberOfLogicalProcessors)
        modules = @(Read-SynapseCim Win32_PhysicalMemory Capacity)
        graphics = @(Read-SynapseCim Win32_VideoController Name,AdapterRAM,DriverVersion)
        drivers = $drivers
        volumes = $volumes
        sameVolume = ($system -eq $project)
        python = Read-SynapseTool 'python.exe' $python
        node = Read-SynapseTool 'node.exe' '-p [process.versions.node,process.arch].join()'
        uv = Read-SynapseTool 'uv.exe' '--version'
        toolkit = Read-SynapseTool 'nvcc.exe' '--version'
        smi = Read-SynapseTool 'nvidia-smi.exe' '--version'
        gpus = Read-SynapseTool 'nvidia-smi.exe' $gpuQuery
    }
}
