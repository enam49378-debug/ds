param([ValidateSet('Calidad','Fluidez','Compatibilidad')][string]$Perfil = 'Calidad')
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
try {
    if (Get-Process -Name azahar -ErrorAction SilentlyContinue) {
        [System.Windows.Forms.MessageBox]::Show('Cierra Azahar antes de cambiar el perfil. Tus partidas se conservaran.', '3DS') | Out-Null
        exit 0
    }
    $root = Join-Path $PSScriptRoot 'Azahar-2126.2'
    $config = Join-Path $root 'user\config\qt-config.ini'
    $content = [System.IO.File]::ReadAllText($config)
    $match = [regex]::Match($content, '(?ms)(^\[Renderer\]\r?\n)(.*?)(?=^\[|\z)')
    if (-not $match.Success) { throw 'No se encuentra la configuracion grafica.' }
    $factor = if ($Perfil -eq 'Fluidez') { '3' } else { '4' }
    $api = if ($Perfil -eq 'Compatibilidad') { '1' } else { '2' }
    $async = if ($Perfil -eq 'Compatibilidad') { 'false' } else { 'true' }
    $body = $match.Groups[2].Value
    foreach ($setting in @(@('resolution_factor',$factor),@('graphics_api',$api),@('async_shader_compilation',$async))) {
        foreach ($pair in @(@($setting[0],$setting[1]),@(($setting[0]+'\default'),'false'))) {
            $key = $pair[0]; $value = $pair[1]
            $pattern = '(?m)^' + [regex]::Escape($key) + '=.*$'
            if ([regex]::IsMatch($body,$pattern)) {
                $body = [regex]::Replace($body,$pattern,[System.Text.RegularExpressions.MatchEvaluator]{param($m) "$key=$value"})
            } else { $body = $body.TrimEnd() + "`r`n$key=$value`r`n" }
        }
    }
    $content = $content.Substring(0,$match.Index) + $match.Groups[1].Value + $body + $content.Substring($match.Index+$match.Length)
    [System.IO.File]::WriteAllText($config,$content,(New-Object System.Text.UTF8Encoding($false)))
    Start-Process -FilePath (Join-Path $root 'azahar.exe') -WorkingDirectory $root
} catch {
    [System.Windows.Forms.MessageBox]::Show($_.Exception.Message,'3DS') | Out-Null
    exit 1
}