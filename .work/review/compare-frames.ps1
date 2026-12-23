param(
    [string]$Left = 'reference-small',
    [string]$Right = 'warm-print',
    [string]$Output = 'reference-vs-current.png',
    [string]$LeftTitle = 'ORIGINAL',
    [string]$RightTitle = 'CURRENT'
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$player = Join-Path $PSScriptRoot '..\player'
$shots = @(Get-ChildItem -LiteralPath (Join-Path $player $Left) -File -Filter '*.png' |
    Where-Object { $_.BaseName -match '^\d+\.\d+$' } | Sort-Object Name)
$rows = [math]::Ceiling($shots.Count / 2)
$sheet = [Drawing.Bitmap]::new(550, (24 + 116 * $rows))
$g = [Drawing.Graphics]::FromImage($sheet)
$font = [Drawing.Font]::new('Consolas', 9)
$g.Clear([Drawing.Color]::FromArgb(22,21,27))
try {
    foreach ($side in 0,1) {
        $x = 8 + 274 * $side
        $g.DrawString($LeftTitle,$font,[Drawing.Brushes]::White,$x,4)
        $g.DrawString($RightTitle,$font,[Drawing.Brushes]::White,($x+132),4)
    }
    for ($i=0; $i -lt $shots.Count; $i++) {
        $x = 8 + 274 * ($i % 2)
        $y = 22 + 116 * [math]::Floor($i / 2)
        foreach ($dir in $Left,$Right) {
            $img = [Drawing.Image]::FromFile((Join-Path (Join-Path $player $dir) $shots[$i].Name))
            try {
                if ($img.Width -ne 128 -or $img.Height -ne 96) { throw 'Expected 128x96 thumbnails' }
                $g.DrawImageUnscaled($img,[int]$x,[int]$y)
            } finally { $img.Dispose() }
            $x += 132
        }
        $g.DrawString(($shots[$i].BaseName+' s'),$font,[Drawing.Brushes]::LightGray,($x-168),($y+96))
    }
    $sheet.Save((Join-Path $PSScriptRoot $Output),[Drawing.Imaging.ImageFormat]::Png)
} finally {
    $font.Dispose()
    $g.Dispose()
    $sheet.Dispose()
}
