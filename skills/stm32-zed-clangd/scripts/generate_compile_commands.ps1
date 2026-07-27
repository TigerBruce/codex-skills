param(
    [string]$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path,
    [string]$OutputPath = ''
)

$ErrorActionPreference = 'Stop'

if ([string]::IsNullOrWhiteSpace($OutputPath)) {
    $OutputPath = Join-Path $ProjectRoot 'compile_commands.json'
}

$projectRootPath = (Resolve-Path -LiteralPath $ProjectRoot).Path

$includeDirs = @(
    'Core/Inc',
    'Drivers/STM32G4xx_HAL_Driver/Inc',
    'Drivers/STM32G4xx_HAL_Driver/Inc/Legacy',
    'Drivers/CMSIS/Device/ST/STM32G4xx/Include',
    'Drivers/CMSIS/Include'
)

$defines = @(
    'DEBUG',
    'USE_HAL_DRIVER',
    'STM32G474xx',
    'USE_FULL_LL_DRIVER'
)

$commonArgs = @(
    'clang',
    '--target=arm-none-eabi',
    '-mcpu=cortex-m4',
    '-mthumb',
    '-mfpu=fpv4-sp-d16',
    '-mfloat-abi=hard',
    '-std=gnu11',
    '-g3',
    '-Og',
    '-Wall'
)

foreach ($define in $defines) {
    $commonArgs += "-D$define"
}

foreach ($include in $includeDirs) {
    $commonArgs += '-I' + (Join-Path $projectRootPath $include)
}

$sourceRoots = @(
    'Core/Src',
    'Drivers/STM32G4xx_HAL_Driver/Src',
    'Bootloader'
)

$sources = foreach ($sourceRoot in $sourceRoots) {
    $path = Join-Path $projectRootPath $sourceRoot
    if (Test-Path -LiteralPath $path) {
        Get-ChildItem -LiteralPath $path -Recurse -File -Filter '*.c'
    }
}

$entries = @()
foreach ($source in ($sources | Sort-Object FullName -Unique)) {
    $filePath = $source.FullName
    $args = @($commonArgs)
    $args += $filePath

    $entries += [ordered]@{
        directory = $projectRootPath
        file = $filePath
        arguments = $args
    }
}

$json = $entries | ConvertTo-Json -Depth 8
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($OutputPath, $json + [Environment]::NewLine, $utf8NoBom)

Write-Host ("Generated {0} entries:" -f $entries.Count)
Write-Host ("  {0}" -f $OutputPath)
