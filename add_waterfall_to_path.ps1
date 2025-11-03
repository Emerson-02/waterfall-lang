# add_waterfall_to_path.ps1
# Script para adicionar Waterfall ao PATH automaticamente

$waterfallPath = "G:\Users\Windows\Downloads\codes\myLang"

# Verifica se já está no PATH
$currentPath = [Environment]::GetEnvironmentVariable("Path", "User")

if ($currentPath -notlike "*$waterfallPath*") {
    # Adiciona ao PATH do usuário
    $newPath = $currentPath + ";" + $waterfallPath
    [Environment]::SetEnvironmentVariable("Path", $newPath, "User")
    
    Write-Host "✅ Waterfall adicionado ao PATH com sucesso!" -ForegroundColor Green
    Write-Host "📋 Reinicie o PowerShell e execute: waterfall scripts\exemplo.wt" -ForegroundColor Yellow
} else {
    Write-Host "ℹ️  Waterfall já está no PATH" -ForegroundColor Blue
}

Write-Host "🔄 Atualizando PATH na sessão atual..." -ForegroundColor Cyan
$env:Path = [Environment]::GetEnvironmentVariable("Path", "User") + ";" + [Environment]::GetEnvironmentVariable("Path", "Machine")
