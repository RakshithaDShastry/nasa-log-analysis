try {
    $word = New-Object -ComObject Word.Application
    $version = $word.Version
    $word.Quit()
    Write-Output "Word version: $version"
} catch {
    Write-Output "Word COM not available: $_"
}

