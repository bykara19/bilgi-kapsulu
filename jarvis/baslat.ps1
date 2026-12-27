# Jarvis'i baslatir. Yeni telefon icin: .\baslat.ps1 -Eslestir
param([switch]$Eslestir)
Set-Location $PSScriptRoot
$ek = @()
if ($Eslestir) { $ek += '--eslestir' }
& .\.venv\Scripts\python.exe sunucu.py @ek
