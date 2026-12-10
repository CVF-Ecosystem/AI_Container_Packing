param(
    [Parameter(Mandatory=$true)][string]$Workbook,
    [Parameter(Mandatory=$true)][string]$ReviewCopy
)

$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$inputPath = (Resolve-Path -LiteralPath $Workbook).Path
$outputPath = [IO.Path]::GetFullPath($ReviewCopy)
if (Test-Path -LiteralPath $outputPath) {
    throw 'Create a new review copy for the rehearsal.'
}
$book = $null
$excel = New-Object -ComObject Excel.Application
try {
    $excel.DisplayAlerts = $false
    $excel.AutomationSecurity = 3
    $book = $excel.Workbooks.Open($inputPath, 0, $true)
    $review = $book.Worksheets.Item('Review_hien_truong')
    $uid = 'CT-001-001'
    $row = 4..$review.UsedRange.Rows.Count | Where-Object { $review.Range("A$_").Value2 -eq $uid } | Select-Object -First 1
    if (!$row -or $review.Range("L$row").Value2 -ne 300) {
        throw 'Expected the DataMock required carton with width 300 mm.'
    }
    $run = $review.Range('A2').Value2
    $note = 'DataMock (synthetic): width_mm 300 -> 310'
    if ($null -ne $review.Range("T$row").Value2 -or $null -ne $review.Range("U$row").Value2) {
        throw 'Expected blank observation cells.'
    }
    $review.Range("T$row").Value2 = 'Review requested'
    $review.Range("U$row").Value2 = $note
    $review.Range("V$row").Value2 = 'DataMock'
    $review.Range("X$row").Value2 = 'Synthetic width-change scenario'
    $book.SaveAs($outputPath, 51)
    $book.Close($false)
    $book = $excel.Workbooks.Open($outputPath, 0, $true)
    $review = $book.Worksheets.Item('Review_hien_truong')
    if ($review.Range('A2').Value2 -ne $run -or
        $review.Range("A$row").Value2 -ne $uid -or
        $review.Range("L$row").Value2 -ne 300 -or
        $review.Range("U$row").Value2 -ne $note) {
        throw 'Review copy changed source data or lost the observation.'
    }
    @{excel_version=$excel.Version; uid=$uid; run_id=$run; observation=$review.Range("U$row").Value2} |
        ConvertTo-Json -Compress
} finally {
    if ($book) { $book.Close($false) }
    $excel.Quit()
}
