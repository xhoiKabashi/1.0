$ErrorActionPreference='Stop'
$ref="$PSScriptRoot\..\..\1.0\Review"
$encoder=Get-ChildItem "$ref\..\Library\CaptureTools\imageio_ffmpeg\binaries\ffmpeg*.exe" | Select-Object -First 1
$images=@{}
foreach($file in 'Start','Battle','Ride209','Skenderbeu','Gatehouse'){
    $left="$ref\$file.png"
    $right="$PSScriptRoot\$file.png"
    $images[$file]=@(("data:image/png;base64,"+[Convert]::ToBase64String([IO.File]::ReadAllBytes($left))), ("data:image/png;base64,"+[Convert]::ToBase64String([IO.File]::ReadAllBytes($right))))
    & $encoder.FullName -loglevel error -y -i $left -i $right -filter_complex "[0]scale=450:800[a];[1]scale=450:800[b];[a][b]hstack" -frames:v 1 "$PSScriptRoot\${file}Compare.png"
    if($LASTEXITCODE){throw 'Comparison failed'}
}
$source=Get-Content "$PSScriptRoot\Compare.html" -Raw -Encoding UTF8
$payload=ConvertTo-Json -InputObject $images -Compress
[IO.File]::WriteAllText("$PSScriptRoot\Color-vs-Realism.html",$source.Replace('/*CAPTURES*/null',$payload))
