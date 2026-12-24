# Installs or updates the program for the current user.
# Only the program files (the .exe and _internal) are replaced: anything else in
# the folder, such as saved measurements, stays where it is.
param(
    [Parameter(Mandatory = $true)][string]$Zip,
    [string]$AppName = "ImpedanceAnalyzer4294A-IEB-UFSC",
    [string]$TargetRoot = (Join-Path $env:LOCALAPPDATA "Programs"),
    [switch]$FilesOnly
)

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"

$Target = Join-Path $TargetRoot $AppName
$Stamp = Get-Date -Format "yyyyMMddHHmmssfff"
$New = Join-Path $TargetRoot "$AppName.new-$Stamp"
$Old = Join-Path $TargetRoot "$AppName.old-$Stamp"
$ProgramFiles = "_internal", "$AppName.exe"
$Saved = @()
$Placed = @()

try {
    # The new version is complete on the disk before the installed one is touched.
    New-Item -ItemType Directory -Force -Path $New, $Target | Out-Null
    Expand-Archive -LiteralPath $Zip -DestinationPath $New -Force
    $Source = Join-Path $New $AppName
    foreach ($Name in $ProgramFiles) {
        if (!(Test-Path -LiteralPath (Join-Path $Source $Name))) {
            throw "The package is incomplete: $Name is missing."
        }
    }

    New-Item -ItemType Directory -Force -Path $Old | Out-Null
    foreach ($Name in $ProgramFiles) {
        $Installed = Join-Path $Target $Name
        if (Test-Path -LiteralPath $Installed) {
            # Fails when the program is open; the catch below puts everything back.
            [IO.Directory]::Move($Installed, (Join-Path $Old $Name))
            $Saved += $Name
        }
    }
    foreach ($Name in $ProgramFiles) {
        [IO.Directory]::Move((Join-Path $Source $Name), (Join-Path $Target $Name))
        $Placed += $Name
    }
} catch {
    $Reason = $_.Exception.Message
    foreach ($Name in $Placed) {
        Remove-Item -LiteralPath (Join-Path $Target $Name) -Recurse -Force -ErrorAction SilentlyContinue
    }
    foreach ($Name in $Saved) {
        [IO.Directory]::Move((Join-Path $Old $Name), (Join-Path $Target $Name))
    }
    Remove-Item -LiteralPath $New, $Old -Recurse -Force -ErrorAction SilentlyContinue
    Write-Host "Not installed: $Reason"
    Write-Host "Close the program, if it is open, and try again. The installed version was kept."
    exit 1
}
Remove-Item -LiteralPath $New, $Old -Recurse -Force -ErrorAction SilentlyContinue

$Exe = Join-Path $Target "$AppName.exe"
Write-Host "Installed $AppName to $Target"
if ($FilesOnly) { exit 0 }

$Documents = [Environment]::GetFolderPath("MyDocuments")
$Shell = New-Object -ComObject WScript.Shell
$Shortcut = $Shell.CreateShortcut((Join-Path ([Environment]::GetFolderPath("Desktop")) "$AppName.lnk"))
$Shortcut.TargetPath = $Exe
# Not the program folder: it is where the "save in" window opens.
$Shortcut.WorkingDirectory = $Documents
$Shortcut.Save()
Start-Process -FilePath $Exe -WorkingDirectory $Documents
