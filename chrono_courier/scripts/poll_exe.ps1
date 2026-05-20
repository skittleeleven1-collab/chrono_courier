$max = 60
for ($i=0; $i -lt $max; $i++) {
    if (Test-Path 'C:\Users\leesam197\chrono_courier\dist\ChronoCourierClient.exe') {
        Write-Output 'FOUND'
        exit 0
    } else {
        Start-Sleep -Seconds 2
        Write-Output "WAIT:$i"
    }
}
Write-Output 'TIMEOUT'
exit 1
