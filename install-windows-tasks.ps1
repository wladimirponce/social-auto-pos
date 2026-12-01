# Instala 2 tareas programadas en Windows (alternativa local a GitHub Actions)
# Ejecutar en PowerShell: .\install-windows-tasks.ps1

$ProjectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Python = (Get-Command python).Source

$Tasks = @(
    @{ Name = "SocialAuto_SoloVende_2030"; Brand = "solovende"; Time = "20:30" },
    @{ Name = "SocialAuto_MyPOS_2100";     Brand = "mypos";     Time = "21:00" }
)

foreach ($t in $Tasks) {
    $Cmd = "cd /d `"$ProjectDir`" && `"$Python`" scripts\generate_post.py --brand $($t.Brand) && `"$Python`" scripts\publish_meta.py --brand $($t.Brand)"
    $Action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c $Cmd"
    $Trigger = New-ScheduledTaskTrigger -Daily -At $t.Time
    $Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
    Register-ScheduledTask -TaskName $t.Name -Action $Action -Trigger $Trigger -Settings $Settings -Force | Out-Null
    Write-Host "[OK] Tarea instalada: $($t.Name) -> todos los días a las $($t.Time) hrs" -ForegroundColor Green
}
