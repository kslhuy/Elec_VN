# Interactive USB serial console. No auto-enable. The board always times out without commands.
param([Parameter(Mandatory=$true)][ValidatePattern('^COM[0-9]+$')][string]$Port)
$ErrorActionPreference='Stop'
$link=[System.IO.Ports.SerialPort]::new($Port,115200,[System.IO.Ports.Parity]::None,8,[System.IO.Ports.StopBits]::One)
$link.ReadTimeout=1200
$link.WriteTimeout=500
$link.NewLine="`n"
try {
    $link.Open()
    Start-Sleep -Milliseconds 500
    $link.DiscardInBuffer()
    $link.WriteLine('OFF')
    $reply=$link.ReadLine().Trim()
    if ($reply -ne 'OFF FB=0') { throw "Check board and relay: $reply" }
    Write-Output 'LV10 | DC <uV> [range] | AC <Hz> <uV> [range] | ON | OFF | STATUS | PING | EXIT'
    Write-Output '30 s timeout. Check status after any pause. Use only with the LV10 board.'
    while ($true){
        $cmd=(Read-Host 'LV10').Trim().ToUpperInvariant()
        if ($cmd -eq 'EXIT') { break }
        if ($cmd -eq 'ON' -and (Read-Host 'Confirm rails, load and level. Type GO') -cne 'GO') { $cmd='OFF' }
        if ($cmd -notmatch '^(DC -?[0-9]{1,8}( [0123])?|AC (50|400|1000) [0-9]{1,8}( [0123])?|ON|OFF|PING|STATUS)$') {
            Write-Warning 'Invalid request. Sending OFF.'
            $cmd='OFF'
        }
        $link.WriteLine($cmd)
        Write-Output ($link.ReadLine().Trim())
    }
} finally {
    if ($link.IsOpen){try{$link.WriteLine('OFF')}finally{$link.Close()}}
    $link.Dispose()
}
