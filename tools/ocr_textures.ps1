param(
    [Parameter(Mandatory)] [string] $InputDirectory,
    [string] $Output
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Globalization.Language,Windows.Globalization,ContentType=WindowsRuntime]
$null = [Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime]
$null = [Windows.Storage.Streams.IRandomAccessStreamWithContentType,Windows.Storage.Streams,ContentType=WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics.Imaging,ContentType=WindowsRuntime]
$null = [Windows.Graphics.Imaging.SoftwareBitmap,Windows.Graphics.Imaging,ContentType=WindowsRuntime]
$null = [Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime]
$null = [Windows.Media.Ocr.OcrResult,Windows.Foundation,ContentType=WindowsRuntime]

$asTask = [System.WindowsRuntimeSystemExtensions].GetMethods() |
    Where-Object {
        $_.Name -eq 'AsTask' -and $_.IsGenericMethodDefinition -and
        $_.GetGenericArguments().Count -eq 1 -and $_.GetParameters().Count -eq 1 -and
        $_.GetParameters()[0].ParameterType.Name -eq ('IAsyncOperation' + [char]96 + '1')
    } | Select-Object -First 1
if (!$asTask) { throw 'Could not find the Windows Runtime async operation adapter.' }

function Receive-WinRt($Operation, [Type] $ResultType) {
    $task = $asTask.MakeGenericMethod($ResultType).Invoke($null, @($Operation))
    $task.GetAwaiter().GetResult()
}

$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new('ja'))
if (!$engine) { throw 'The local Windows Japanese OCR recognizer is unavailable.' }
$files = @(Get-ChildItem -LiteralPath $InputDirectory -File -Filter '*.png' | Sort-Object Name)
if (!$files.Count) { throw 'No PNG pages found.' }
$result = foreach ($file in $files) {
    $opening = [Windows.Storage.StorageFile]::GetFileFromPathAsync($file.FullName)
    $storageFile = Receive-WinRt $opening ([Windows.Storage.StorageFile])
    $stream = Receive-WinRt ($storageFile.OpenReadAsync()) ([Windows.Storage.Streams.IRandomAccessStreamWithContentType])
    try {
        $decoding = [Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)
        $decoder = Receive-WinRt $decoding ([Windows.Graphics.Imaging.BitmapDecoder])
        $bitmap = Receive-WinRt ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
        try {
            $recognized = Receive-WinRt ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
            $hits = foreach ($line in $recognized.Lines) {
                if ($line.Text -notmatch '[\u3041-\u30ff\u3400-\u9fff\uff66-\uff9f]') { continue }
                [ordered]@{
                    text = $line.Text
                    words = @($line.Words | ForEach-Object {
                        [ordered]@{
                            text = $_.Text
                            x = $_.BoundingRect.X
                            y = $_.BoundingRect.Y
                            width = $_.BoundingRect.Width
                            height = $_.BoundingRect.Height
                        }
                    })
                }
            }
            [ordered]@{ page = $file.Name; candidates = @($hits) }
        } finally {
            $bitmap.Dispose()
        }
    } finally {
        $stream.Dispose()
    }
}
$found = @($result | Where-Object { $_.candidates.Count }).Count
Write-Output "OCR inspected $($files.Count) pages and flagged $found for Japanese text review."
if ($Output) {
    $path = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Output)
    [System.IO.File]::WriteAllText($path, (ConvertTo-Json -InputObject @($result) -Depth 6), [System.Text.Encoding]::UTF8)
}
