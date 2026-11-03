$filePath = "\\wsl.localhost\Ubuntu-22.04\home\rakshitha\project\NASA_Log_Analysis_Report.docx"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    $doc = $word.Documents.Open($filePath)
    $pageCount = $doc.ComputeStatistics([Microsoft.Office.Interop.Word.WdStatistic]::wdStatisticPages)
    $doc.Close([Microsoft.Office.Interop.Word.WdSaveOptions]::wdDoNotSaveChanges)
    Write-Output "PAGE_COUNT: $pageCount"
} catch {
    Write-Output "ERROR: $_"
} finally {
    $word.Quit()
}

