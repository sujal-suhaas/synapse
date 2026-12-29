#Requires -Version 5.1
<#
.SYNOPSIS
Print an allowlisted Windows inventory as JSON. No files or settings are changed.
.PARAMETER Adapter
Use cpu or a gpu-N alias from this snapshot. Auto selects only a single adapter.
.PARAMETER RequireComplete
Exit 2 when essential inventory fields or a requested device are unavailable.
#>
[CmdletBinding()]
param(
    [string] $Adapter = 'auto',
    [switch] $RequireComplete
)

$ErrorActionPreference = 'Stop'
try {
    . "$PSScriptRoot/host/Providers.ps1"
    . "$PSScriptRoot/host/Inventory.ps1"
    $data = Get-SynapseHostSources -ProjectRoot (Split-Path -Parent $PSScriptRoot)
    $report = ConvertTo-SynapseInventory -Source $data -Adapter $Adapter
    $report | ConvertTo-Json -Depth 10
    if ($RequireComplete -and -not $report.complete) { exit 2 }
} catch {
    # Provider exception messages can include host or user identifiers.
    [Console]::Error.WriteLine('Inventory failed. Check PowerShell support and the installation of the host scripts.')
    exit 1
}
