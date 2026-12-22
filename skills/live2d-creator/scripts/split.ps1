#Requires -Version 7.3
# PowerShell 7.3 passes the JSON quotes to PhotoCraft intact. Older versions drop them.
param(
 [Parameter(Mandatory)][string]$PhotoCraft,
 [Parameter(Mandatory)][string]$SourcePsd,
 [Parameter(Mandatory)][string]$Plan,
 [Parameter(Mandatory)][string]$Destination,
 # Windows rejects command lines over 32767 characters. Longer plans run in several passes.
 [ValidateRange(1000,32000)][int]$MaxCommandLength = 30000
)
$ErrorActionPreference = 'Stop'
if ((Test-Path -LiteralPath $Destination) -or ($Destination -notmatch '\.psd$')) {throw 'Choose a new PSD path'}
$parts = @(Get-Content -Raw -Encoding utf8 -LiteralPath $Plan | ConvertFrom-Json)
if (!$parts.Count) {throw 'Empty plan'}
$source = (Resolve-Path -LiteralPath $SourcePsd).Path
$final = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Destination)
$work = Join-Path ([IO.Path]::GetTempPath()) ('live2d-split-' + [guid]::NewGuid().ToString('N'))
function Add-PhotoStep($id,$options){
 $script:steps += @('--cmd',$id,'--params',($options|ConvertTo-Json -Depth 12 -Compress))
}
function Measure-Arguments($items){
 # Each argument may gain a space, two quotes and one backslash per inner quote.
 $sum = 0
 foreach($item in $items){$sum += $item.Length + 3 + ($item.Split('"').Count - 1)}
 $sum
}
$fixed = (Measure-Arguments @($PhotoCraft,'run','--out')) + 2 * (Measure-Arguments @((($source,$final,"$work/0000.psd") | Sort-Object Length)[-1]))
$passes = [Collections.Generic.List[object]]::new()
$queue = @()
$size = $fixed
$names = @{}
foreach($part in $parts){
 $steps = @()
 if (!$part.source -or !$part.name -or $part.source -eq $part.name -or $names[$part.name]) {throw 'Invalid layer names'}
 $names[$part.name]=$true
 if ($part.points.Count -lt 3) {throw 'A polygon needs at least three points'}
 foreach($point in $part.points){
  if($point.Count -ne 2 -or $point[0] -lt 0 -or $point[1] -lt 0){throw 'Expected nonnegative pixel pairs'}
 }
 $mask = @{points=$part.points;polygonal=$true;antiAlias=$false}
 Add-PhotoStep layer.select @{name=$part.source}
 Add-PhotoStep select.lasso $mask
 if($part.overlap -gt 0){Add-PhotoStep select.modify.expand @{radius=[int]$part.overlap}}
 if($part.feather -and !$part.keepBase){throw 'Feathered overlays require keepBase'}
 if($part.keepBase -and $part.fill){throw 'Choose keepBase or fill'}
 if($part.feather -gt 0){Add-PhotoStep select.modify.feather @{radius=[int]$part.feather}}
 Add-PhotoStep layer.new.layerViaCopy @{}
 Add-PhotoStep layer.setProps @{name=$part.name}
 Add-PhotoStep select.deselect @{}
 if(!$part.keepBase){
  Add-PhotoStep layer.select @{name=$part.source}
  Add-PhotoStep select.lasso $mask
  if ($part.fill) {
   if($part.fill -notmatch '^#[0-9a-fA-F]{6}$'){throw 'Expected #RRGGBB'}
   Add-PhotoStep edit.fill @{contents='color';color=$part.fill;preserveTransparency=$true}
  } else {Add-PhotoStep edit.clear @{}}
  Add-PhotoStep select.deselect @{}
 }
 # Keep every step of a part in one pass. Selections are not saved in the PSD.
 $cost = Measure-Arguments $steps
 if ($fixed + $cost -gt $MaxCommandLength) {throw "Too many points in $($part.name). Simplify the polygon."}
 if ($size + $cost -gt $MaxCommandLength) {
  $passes.Add($queue)
  $queue = @()
  $size = $fixed
 }
 $queue += $steps
 $size += $cost
}
$passes.Add($queue)
try {
 if ($passes.Count -gt 1) {New-Item -ItemType Directory -Path $work | Out-Null}
 $current = $source
 for ($i = 0; $i -lt $passes.Count; $i++) {
  $target = if ($i -eq $passes.Count - 1) {$final} else {Join-Path $work ('{0:d4}.psd' -f $i)}
  $command = @('run',$current) + $passes[$i] + @('--out',$target)
  & $PhotoCraft @command
  if ($LASTEXITCODE -ne 0 -or !(Test-Path -LiteralPath $target -PathType Leaf)) {
   throw "PhotoCraft export failed in pass $($i+1) of $($passes.Count)"
  }
  $current = $target
 }
} finally {
 if (Test-Path -LiteralPath $work) {Remove-Item -LiteralPath $work -Recurse -Force}
}
