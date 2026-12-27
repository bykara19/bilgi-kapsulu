# Jarvis kurulumu. Yalniz bu klasore kurar, yonetici izni istemez.
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
py -3.13 -m venv .venv
if ($LASTEXITCODE -ne 0) { throw 'Python 3.13 bulunamadi. KURULUM.md adim 1.' }
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Paketler kurulamadi.' }
if (-not (Test-Path ayarlar.json)) { Copy-Item ayarlar.ornek.json ayarlar.json }
Write-Host 'Kurulum tamam. Sirada: .\baslat.ps1'
