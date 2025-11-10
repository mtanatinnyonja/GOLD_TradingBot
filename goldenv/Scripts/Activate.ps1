function global:deactivate ([switch]$NonDestructive) {
    # Revert to original values
    if (Test-Path variable:_OLD_VIRTUAL_PATH) {
        $env:PATH = $variable:_OLD_VIRTUAL_PATH
        Remove-Variable "_OLD_VIRTUAL_PATH" -ErrorAction SilentlyContinue
    }

    if (Test-Path variable:_OLD_VIRTUAL_PYTHONHOME) {
        $env:PYTHONHOME = $variable:_OLD_VIRTUAL_PYTHONHOME
        Remove-Variable "_OLD_VIRTUAL_PYTHONHOME" -ErrorAction SilentlyContinue
    }

    if (Test-Path variable:_OLD_VIRTUAL_PROMPT) {
        $function:prompt = $variable:_OLD_VIRTUAL_PROMPT
        Remove-Variable "_OLD_VIRTUAL_PROMPT" -ErrorAction SilentlyContinue
    }

    if ($env:VIRTUAL_ENV) {
        Remove-Item env:VIRTUAL_ENV -ErrorAction SilentlyContinue
    }

    if (!$NonDestructive) {
        # Self destruct!
        Remove-Item function:deactivate -ErrorAction SilentlyContinue
    }
}

deactivate -nondestructive

$env:VIRTUAL_ENV="C:\GOLD_TradingBot\goldenv"

if (! $env:VIRTUAL_ENV_DISABLE_PROMPT) {
    # Set the prompt to include the env name
    # Make sure _OLD_VIRTUAL_PROMPT is global
    $global:_OLD_VIRTUAL_PROMPT = $function:prompt
    function global:prompt {
        # Add the braced environment name to the front of the default prompt
        Write-Host -NoNewline -ForegroundColor Green "(goldenv) "
        & $global:_OLD_VIRTUAL_PROMPT
    }
}

# Add the venv to the PATH
$global:_OLD_VIRTUAL_PATH = $env:PATH
$env:PATH = "$env:VIRTUAL_ENV\Scripts;" + $env:PATH