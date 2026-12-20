$ErrorActionPreference = 'Stop'
$encoder = Get-ChildItem -ErrorAction SilentlyContinue -LiteralPath "$PSScriptRoot\..\Library\CaptureTools\imageio_ffmpeg\binaries" -Filter "ffmpeg*.exe" | Select-Object -First 1
if (!$encoder) { $encoder=Get-ChildItem "$PSScriptRoot\..\..\1.0\Library\CaptureTools\imageio_ffmpeg\binaries\ffmpeg*.exe" | Select-Object -First 1 }
if (!$encoder) { throw 'Install imageio-ffmpeg in Library/CaptureTools as described in README.md' }
& $encoder.FullName -loglevel error -y -framerate 30 -i "$PSScriptRoot\f%03d.png" -frames:v 450 -c:v libx264 -preset medium -pix_fmt yuv420p -crf 15 -movflags +faststart "$PSScriptRoot\MbroKrujen.mp4"
if ($LASTEXITCODE) {throw 'Video export failed'}
& $encoder.FullName -hide_banner -i "$PSScriptRoot\MbroKrujen.mp4" -f null -
if (Test-Path "$PSScriptRoot\r193.png") {
    & $encoder.FullName -loglevel error -y -framerate 24 -start_number 193 -i "$PSScriptRoot\r%03d.png" -frames:v 158 -vf "fade=t=out:st=6.2:d=0.36" -c:v libx264 -preset medium -pix_fmt yuv420p -crf 15 -movflags +faststart "$PSScriptRoot\Cavalry.mp4"
    if ($LASTEXITCODE) {throw 'Ride export failed'}
    & $encoder.FullName -hide_banner -i "$PSScriptRoot\Cavalry.mp4" -f null -
}
if (Test-Path "$PSScriptRoot\s416.png") {
    & $encoder.FullName -loglevel error -y -framerate 30 -start_number 143 -i "$PSScriptRoot\s%03d.png" -frames:v 274 -c:v libx264 -preset medium -pix_fmt yuv420p -crf 15 -movflags +faststart "$PSScriptRoot\Skenderbeu.mp4"
    if ($LASTEXITCODE) {throw 'Hero export failed'}
    & $encoder.FullName -hide_banner -i "$PSScriptRoot\Skenderbeu.mp4" -f null -
}
