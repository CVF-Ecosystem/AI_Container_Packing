param(
    [Parameter(Mandatory=$true)][string]$Workbook
)

$ErrorActionPreference = 'Stop'
$inputPath = (Resolve-Path -LiteralPath $Workbook).Path
$outputPath = Join-Path (Split-Path -Parent $inputPath) ("feedback-check-" + [guid]::NewGuid().ToString("N") + ".xlsx")
$excel = New-Object -ComObject Excel.Application
try {
    $excel.DisplayAlerts = $false
    $inputHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $inputPath).Hash
    $book = $excel.Workbooks.Open($inputPath, 0, $true)
    $review = $book.Worksheets.Item('Review_hien_truong')
    $uid = $review.Range('A6').Value2
    $emptyFeedback = $null -eq $review.Range('T6').Value2
    $emptyPosition = $null -eq $review.Range('N6').Value2
    if ($uid -ne 'CT-001-003' -or !$emptyFeedback -or !$emptyPosition) {
        throw 'Expected the retained 2/3 partial scenario and its blank observation cells.'
    }
    $review.Range('T6').Value2 = 'Can xem lai'
    $review.Range('U6').Value2 = 'Ghi theo ma kien'
    $book.SaveAs($outputPath, 51)
    $book.Close($false)
    $book = $excel.Workbooks.Open($outputPath, 0, $true)
    $review = $book.Worksheets.Item('Review_hien_truong')
    $preserved = $review.Range('T6').Value2 -eq 'Can xem lai' -and $review.Range('A6').Value2 -eq $uid
    if (!$preserved -or $inputHash -ne (Get-FileHash -Algorithm SHA256 -LiteralPath $inputPath).Hash) {
        throw 'Saved observation mismatched its UID, or source workbook bytes changed.'
    }
    [ordered]@{
        Excel = $excel.Version
        UID = $uid
        WorkbookSHA256 = $inputHash
        OmittedCoordinatesBlank = $emptyPosition
        InitialObservationBlank = $emptyFeedback
        SavedObservationExact = $preserved
        OriginalBytesUnchanged = $true
    } | ConvertTo-Json
} finally {
    if ($book) { $book.Close($false) }
    $excel.Quit()
    if (Test-Path -LiteralPath $outputPath) { Remove-Item -LiteralPath $outputPath }
}
