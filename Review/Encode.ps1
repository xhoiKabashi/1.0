param([string]$Dir = $PSScriptRoot)
$ErrorActionPreference = 'Stop'
$encoder = Get-ChildItem -ErrorAction SilentlyContinue -LiteralPath "$PSScriptRoot\..\Library\CaptureTools\imageio_ffmpeg\binaries" -Filter "ffmpeg*.exe" | Select-Object -First 1
if (!$encoder) { $encoder=Get-ChildItem "$PSScriptRoot\..\..\1.0\Library\CaptureTools\imageio_ffmpeg\binaries\ffmpeg*.exe" | Select-Object -First 1 }
if (!$encoder) { throw 'Install imageio-ffmpeg in Library/CaptureTools as described in README.md' }
$Dir = (Resolve-Path -LiteralPath $Dir).Path
& $encoder.FullName -loglevel error -y -framerate 30 -i "$Dir\f%03d.png" -frames:v 450 -c:v libx264 -preset medium -pix_fmt yuv420p -crf 15 -movflags +faststart "$Dir\MbroKrujen.mp4"
if ($LASTEXITCODE) {throw 'Video export failed'}
& $encoder.FullName -hide_banner -i "$Dir\MbroKrujen.mp4" -f null -
if (Test-Path "$Dir\r193.png") {
    & $encoder.FullName -loglevel error -y -framerate 24 -start_number 193 -i "$Dir\r%03d.png" -frames:v 158 -vf "fade=t=out:st=6.2:d=0.36" -c:v libx264 -preset medium -pix_fmt yuv420p -crf 15 -movflags +faststart "$Dir\Cavalry.mp4"
    if ($LASTEXITCODE) {throw 'Ride export failed'}
    & $encoder.FullName -hide_banner -i "$Dir\Cavalry.mp4" -f null -
}
if (Test-Path "$Dir\s562.png") {
    $audio = @()
    if (Test-Path "$Dir\Skenderbeu.wav") {
        $audio = @('-i', "$Dir\Skenderbeu.wav", '-c:a', 'aac', '-b:a', '144k')
    }
    & $encoder.FullName -loglevel error -y -framerate 30 -start_number 143 -i "$Dir\s%03d.png" @audio -t 14 -c:v libx264 -preset medium -pix_fmt yuv420p -crf 15 -movflags +faststart "$Dir\Skenderbeu.mp4"
    if ($LASTEXITCODE) {throw 'Hero export failed'}
    & $encoder.FullName -hide_banner -i "$Dir\Skenderbeu.mp4" -f null -
}
if (Test-Path "$Dir\Qeni\q000.png") {
    & $encoder.FullName -loglevel error -y -framerate 30 -i "$Dir\Qeni\q%03d.png" -frames:v 720 -c:v libx264 -preset medium -pix_fmt yuv420p -crf 15 -movflags +faststart "$Dir\Qeni\Qeni.mp4"
    if ($LASTEXITCODE) {throw 'Qeni export failed'}
    & $encoder.FullName -hide_banner -i "$Dir\Qeni\Qeni.mp4" -f null -
}
