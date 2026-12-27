@echo off
chcp 65001 >nul
set "MOI=%~f0"
powershell -NoProfile -ExecutionPolicy Bypass -Command "iex ((Get-Content -LiteralPath $env:MOI -Raw -Encoding UTF8) -split '(?m)^#SUITE#\r?$',2)[1]"
pause
exit /b
#SUITE#
# Récupère les vrais modèles 3D de Violet et de Paradox dans TON jeu installé, pour tes images privées.
# Rien n'est envoyé nulle part. Il faut Deadlock installé par Steam, rien d'autre.
# L'outil Source 2 Viewer (gratuit, licence MIT) vient de son dépôt officiel. Les modèles appartiennent à Valve : garde-les pour toi.
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
$ici = Split-Path -Parent $env:MOI
$outils = Join-Path $ici 'outils-modeles'; $sortie = Join-Path $ici 'modeles'
$exe = Join-Path $outils 'Source2Viewer-CLI.exe'
$jeu = 'steam:1422450/game/citadel/pak01_dir.vpk'  # Steam sait où le jeu est installé, même sur un autre disque
$heros = @(@('violet', 'hero_artist'), @('paradox', 'hero_chrono'))

function Lancer {
    $ErrorActionPreference = 'Continue'  # l'outil écrit aussi de simples remarques dans la sortie d'erreur
    $texte = & $exe -i $jeu @args 2>&1 | Out-String
    if ($LASTEXITCODE -ne 0) { throw ("L'outil n'a pas pu lire le jeu. Vérifie que Deadlock est installé en entier, puis relance.`n" + $texte.Substring([Math]::Max(0, $texte.Length - 700))) }
}
# Le modèle d'un héros est écrit dans les fiches du jeu : les dossiers ne portent pas toujours son nom.
function Modele($fiches, $nom) {
    $bloc = [regex]::Match($fiches, ('(?ms)^\t' + $nom + ' *=\s*$(.*?)(?=^\t\w+ *=\s*$|\z)')).Groups[1].Value
    $m = [regex]::Match($bloc, 'm_strModelName\s*=\s*(?:\w+:)?"([^"]+)\.vmdl"')
    if (-not $m.Success) { throw "Je ne trouve pas le modèle de $nom : le jeu a dû changer." }
    $m.Groups[1].Value + '.vmdl_c'
}
try {
    New-Item -ItemType Directory -Force $outils, $sortie | Out-Null
    if (-not (Test-Path $exe)) {
        Write-Host "1. Je télécharge l'outil (une seule fois)..."
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        $zip = Join-Path $outils 'outil.zip'
        Invoke-WebRequest -UseBasicParsing 'https://github.com/ValveResourceFormat/ValveResourceFormat/releases/latest/download/cli-windows-x64.zip' -OutFile $zip
        Expand-Archive -Force $zip $outils; Remove-Item $zip
    }
    Write-Host '2. Je cherche les modèles dans le jeu...'
    $fiche = Join-Path $outils 'heroes.vdata'
    Lancer -f 'scripts/heroes.vdata_c' -d -o $fiche
    $fiches = (Get-Content -LiteralPath $fiche -Raw -Encoding UTF8) -replace "`r", ''
    Write-Host '3. Je les exporte. Compte plusieurs minutes, laisse la fenêtre ouverte.'
    foreach ($suite in '', '-animations') {  # d'abord sans les animations : plus léger à envoyer
        foreach ($h in $heros) {
            $nom = $h[0] + $suite; $dossier = Join-Path $sortie $nom
            New-Item -ItemType Directory -Force $dossier | Out-Null
            $options = @('--gltf_export_format', 'glb', '--gltf_textures_adapt'); if ($suite) { $options += '--gltf_export_animations' }
            Lancer -f (Modele $fiches $h[1]) -o (Join-Path $dossier "$nom.glb") @options
            if (-not (Test-Path (Join-Path $dossier "$nom.glb"))) { throw "L'outil n'a rien écrit pour $nom." }
            $zip = Join-Path $sortie "$nom.zip"; if (Test-Path $zip) { Remove-Item $zip }
            Add-Type -AssemblyName System.IO.Compression.FileSystem; [IO.Compression.ZipFile]::CreateFromDirectory($dossier, $zip)
            Write-Host ('   {0}.zip : {1:N0} Mo' -f $nom, ((Get-Item $zip).Length / 1MB))
        }
    }
    Write-Host "`nC'est prêt, dans le dossier : $sortie"
    if ($env:OS -eq 'Windows_NT') { explorer.exe $sortie }
} catch { Write-Host "`nÇa a bloqué : $($_.Exception.Message)" -ForegroundColor Yellow; Write-Host 'Envoie une photo de cette fenêtre.' }
