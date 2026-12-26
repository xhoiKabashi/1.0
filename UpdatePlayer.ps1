# Compile only the project's own scripts against the existing Windows Mono player.
param([string]$Player = 'Realms')
$ErrorActionPreference = 'Stop'
$managed = Join-Path $PSScriptRoot "$Player\MbroKrujen_Data\Managed"
$stream = Join-Path $PSScriptRoot "$Player\MbroKrujen_Data\StreamingAssets"
$sdk = 'C:\Program Files\Unity\Hub\Editor\6000.7.1f1\Editor\Data\DotNetSdk'
$csc = Get-ChildItem "$sdk\sdk\*\Roslyn\bincore\csc.dll" | Select-Object -First 1
$refs = Get-ChildItem -LiteralPath $managed -Filter '*.dll' | Where-Object { $_.Name -match '^(UnityEngine\.|Unity\.RenderPipelines\.|mscorlib\.|netstandard\.|System\.)' } | ForEach-Object { '-r:'+$_.FullName }
$sources = (Get-ChildItem "$PSScriptRoot\Assets\Scripts\*.cs").FullName
$stage = Join-Path $PSScriptRoot 'Library\PlayerScripts'
New-Item -ItemType Directory -Force -Path $stage,$stream | Out-Null
& "$sdk\dotnet.exe" $csc.FullName -noconfig -nostdlib -target:library -langversion:9 -optimize+ "-out:$stage\Assembly-CSharp.dll" @refs @sources
if ($LASTEXITCODE) {throw 'Compilation failed'}
Copy-Item -LiteralPath "$PSScriptRoot\Assets\Resources\Lancers.bytes" -Destination $stream
Copy-Item -LiteralPath "$PSScriptRoot\Assets\Resources\Legends.bytes" -Destination $stream
Copy-Item -LiteralPath "$PSScriptRoot\Assets\Resources\Armies.bytes" -Destination $stream
Copy-Item -LiteralPath "$PSScriptRoot\Assets\Resources\Landing.bytes" -Destination $stream
Copy-Item -LiteralPath "$PSScriptRoot\Assets\Resources\Works.bytes" -Destination $stream
Copy-Item -Recurse -Force -LiteralPath "$PSScriptRoot\Assets\StreamingAssets\Materials" -Destination $stream
Copy-Item -Recurse -Force -LiteralPath "$PSScriptRoot\Assets\StreamingAssets\Hero" -Destination $stream
Copy-Item -LiteralPath "$stage\Assembly-CSharp.dll" -Destination $managed
