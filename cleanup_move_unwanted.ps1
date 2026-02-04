<#
Interactive cleanup script — moves selected candidate files/directories
into cleanup_backup/ (no permanent deletion).

Usage: Run from repository root in PowerShell:
  powershell -ExecutionPolicy Bypass -File .\cleanup_move_unwanted.ps1
#>

$repoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $repoRoot

$backupDir = Join-Path $repoRoot 'cleanup_backup'
if (-not (Test-Path $backupDir)) { New-Item -Path $backupDir -ItemType Directory | Out-Null }

# Candidate list (edit as needed)
$candidates = @(
    'dump.rdb',
    'celerybeat-schedule',
    'celerybeat-schedule.bak',
    'celerybeat-schedule.dir',
    'temp_packages',
    'ml_logs',
    'ml_models',
    'smoke_results.txt',
    'smoke_test.py',
    'smoke_results.txt',
    'test_out2.txt',
    'test_output.txt',
    'setup_complete.bat',
    'START_HERE.bat',
    'start-omnifair.bat',
    'start_omnifair_local.bat',
    'start_backend.bat',
    'start_celery.bat',
    'start_celery_beat.bat'
)

Write-Host "Candidate files/folders to move to 'cleanup_backup':`n" -ForegroundColor Cyan
for ($i=0; $i -lt $candidates.Count; $i++) {
    Write-Host ("[{0}] {1}" -f ($i+1), $candidates[$i])
}

$selection = Read-Host "Enter numbers to move (comma-separated), or 'all' to move all, or 'none' to cancel"
if ($selection -eq 'none') { Write-Host 'No changes made.'; exit 0 }

if ($selection -eq 'all') {
    $indexes = 1..$candidates.Count
} else {
    $indexes = $selection -split ',' | ForEach-Object { $_.Trim() } | Where-Object { $_ -match '^[0-9]+$' } | ForEach-Object { [int]$_ }
}

foreach ($idx in $indexes) {
    if ($idx -ge 1 -and $idx -le $candidates.Count) {
        $item = $candidates[$idx-1]
        $src = Join-Path $repoRoot $item
        if (Test-Path $src) {
            $dst = Join-Path $backupDir ($item -replace '[\\/:]','_')
            Write-Host "Moving $src -> $dst" -ForegroundColor Yellow
            try {
                Move-Item -Path $src -Destination $dst -Force -ErrorAction Stop
            } catch {
                Write-Host "Failed to move $src: $_" -ForegroundColor Red
            }
        } else {
            Write-Host "Not found: $src" -ForegroundColor DarkGray
        }
    } else {
        Write-Host "Invalid selection number: $idx" -ForegroundColor Red
    }
}

Write-Host "Cleanup complete. Review the 'cleanup_backup' folder and commit changes if desired." -ForegroundColor Green
