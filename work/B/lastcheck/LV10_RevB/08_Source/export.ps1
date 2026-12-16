# Run with PowerShell 7 on Windows. Regenerates trial outputs for the current KiCad files.
$cli='C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'
Push-Location -LiteralPath (Split-Path (Split-Path $PSScriptRoot -Parent) -Parent)
try {
$ErrorActionPreference="Stop"
$PSNativeCommandUseErrorActionPreference = $true
$dir=Split-Path $PSScriptRoot -Parent
$pcb="$dir/01_KiCad/LV10_B.kicad_pcb";$sch="$dir/01_KiCad/LV10_B.kicad_sch";$qa="$dir/05_Kiem_tra"
$fab="$dir/06_San_xuat_thu"
& $cli sch erc $sch --severity-all --exit-code-violations -o "$qa/ERC.rpt"
if ($LASTEXITCODE){throw 'ERC'}
& $cli sch export netlist --format kicadxml -o "$qa/LV10.xml" $sch
if ($LASTEXITCODE){throw 'netlist'}
& $cli sch export pdf -o "$dir/02_Ho_so/LV10_B_Schematic.pdf" $sch
if ($LASTEXITCODE){throw 'schematic'}
& $cli pcb drc $pcb --refill-zones --all-track-errors --schematic-parity --severity-all --exit-code-violations -o "$qa/Parity.rpt"
if ($LASTEXITCODE){throw 'DRC refill'}
& $cli pcb drc $pcb --all-track-errors --schematic-parity --severity-all --exit-code-violations -o "$qa/As_saved.rpt"
if ($LASTEXITCODE){throw 'DRC'}
& $cli pcb export gerbers --check-zones -l 'F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts,F.Paste' -o "$fab/Gerber/" $pcb
& $cli pcb export drill --excellon-separate-th -o "$fab/Gerber/" $pcb
& $cli pcb export pos --format csv --units mm --side front -o "$fab/LV10_B_All.csv" $pcb
& $cli pcb export pdf --mode-multipage --layers 'F.Cu,In1.Cu,In2.Cu,B.Cu' --common-layers 'Edge.Cuts' -o "$dir/02_Ho_so/LV10_B_Copper.pdf" $pcb
& $cli pcb export pdf --layers 'F.Fab,F.Silkscreen,Edge.Cuts' -o "$dir/02_Ho_so/LV10_B_Assembly.pdf" $pcb
& $cli pcb render -w 2000 -h 1320 --side top --quality high --background opaque -o "$dir/07_3D/LV10_B_Top.png" $pcb | Select-Object -Last 2
& $cli pcb render -w 2000 -h 1320 --rotate '320,0,346' --quality high --background opaque -o "$dir/07_3D/LV10_B_3D.png" $pcb | Select-Object -Last 2
& $cli pcb export step --force --subst-models -o "$dir/07_3D/LV10_B.step" $pcb | Select-Object -Last 4
} finally { Pop-Location }
