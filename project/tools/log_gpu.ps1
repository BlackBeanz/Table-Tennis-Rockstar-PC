param([int]$IntervalSeconds=2,[string]$Output="")
$ErrorActionPreference='Stop'
if($IntervalSeconds -lt 1){throw 'Interval must be at least one second.'}
if(!$Output){$Output=Join-Path (Join-Path $PSScriptRoot '..\..\dist') ('gpu-'+(Get-Date -Format 'yyyyMMdd-HHmmss')+'.csv')}
Write-Host 'Waiting for tabletennis.exe. Launch the game normally.'
do { $games=@(Get-Process -Name tabletennis -ErrorAction SilentlyContinue); if(!$games.Count){Start-Sleep -Seconds 1} } until($games.Count)
if($games.Count -ne 1){throw 'Close extra game instances before logging.'}
$game=$games[0]
$gameId=$game.Id
$pattern="^pid_${gameId}_"
$paths=@('\GPU Engine(*)\Utilization Percentage','\GPU Process Memory(*)\Dedicated Usage','\GPU Process Memory(*)\Shared Usage')
$detail=[IO.Path]::ChangeExtension($Output,'engines.csv')
$start=$game.StartTime.ToUniversalTime()
Write-Host "Logging PID $gameId to $Output and $detail"
try {
 while(!$game.HasExited){
  $samples=(Get-Counter -Counter $paths).CounterSamples
  $own=@($samples | Where-Object {$_.InstanceName -match $pattern -and $_.Status -eq 0})
  $engines=@($own | Where-Object {$_.Path -like '*\utilization percentage'})
  $ded=@($own | Where-Object {$_.Path -like '*\dedicated usage'})
  $shared=@($own | Where-Object {$_.Path -like '*\shared usage'})
  $peak=$null; $dedMiB=$null; $sharedMiB=$null
  if($engines.Count){$peak=[math]::Round(($engines | Measure-Object CookedValue -Maximum).Maximum,2)}
  if($ded.Count){$dedMiB=[math]::Round(($ded | Measure-Object CookedValue -Sum).Sum/1MB,2)}
  if($shared.Count){$sharedMiB=[math]::Round(($shared | Measure-Object CookedValue -Sum).Sum/1MB,2)}
  $game.Refresh()
  $now=[DateTime]::UtcNow
  $elapsed=[math]::Round(($now-$start).TotalSeconds,3)
  $own | ForEach-Object { [pscustomobject]@{utc=$now.ToString('o');elapsed_s=$elapsed;pid=$gameId;instance=$_.InstanceName;counter=($_.Path -split '\\')[-1];value=$_.CookedValue} } | Export-Csv -LiteralPath $detail -Append -NoTypeInformation
  [pscustomobject]@{utc=$now.ToString('o');elapsed_s=$elapsed;pid=$gameId;private_mib=[math]::Round($game.PrivateMemorySize64/1MB,2);working_set_mib=[math]::Round($game.WorkingSet64/1MB,2);peak_engine_pct=$peak;dedicated_mib=$dedMiB;shared_mib=$sharedMiB;engine_samples=$engines.Count} | Export-Csv -LiteralPath $Output -Append -NoTypeInformation
  Start-Sleep -Seconds $IntervalSeconds
 }
} catch {Write-Warning "GPU counters unavailable or sampling failed: $_"}
finally {$game.Dispose()}
Write-Host 'GPU logging finished.'
