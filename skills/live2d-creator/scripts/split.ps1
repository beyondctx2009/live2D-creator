param(
 [Parameter(Mandatory)][string]$PhotoCraft,
 [Parameter(Mandatory)][string]$SourcePsd,
 [Parameter(Mandatory)][string]$Plan,
 [Parameter(Mandatory)][string]$Destination
)
$ErrorActionPreference = 'Stop'
if ((Test-Path -LiteralPath $Destination) -or ($Destination -notmatch '\.psd$')) {throw 'Choose a new PSD path'}
$parts = @(Get-Content -Raw -Encoding utf8 -LiteralPath $Plan | ConvertFrom-Json)
if (!$parts.Count) {throw 'Empty plan'}
$queue = @('run',(Resolve-Path -LiteralPath $SourcePsd).Path)
function Add-PhotoStep($id,$options){
 $script:queue += @('--cmd',$id,'--params',($options|ConvertTo-Json -Depth 12 -Compress))
}
$names = @{}
foreach($part in $parts){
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
 if($part.keepBase){continue}
 Add-PhotoStep layer.select @{name=$part.source}
 Add-PhotoStep select.lasso $mask
 if ($part.fill) {
  if($part.fill -notmatch '^#[0-9a-fA-F]{6}$'){throw 'Expected #RRGGBB'}
  Add-PhotoStep edit.fill @{contents='color';color=$part.fill;preserveTransparency=$true}
 } else {Add-PhotoStep edit.clear @{}}
 Add-PhotoStep select.deselect @{}
}
& $PhotoCraft @queue --out $Destination
if ($LASTEXITCODE -ne 0 -or !(Test-Path -LiteralPath $Destination -PathType Leaf)) {throw 'PhotoCraft export failed'}
