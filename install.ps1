param([string]$Folder, [ValidateSet('1','2')][string]$Mode)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Web.Extensions
Add-Type -AssemblyName System.IO.Compression.FileSystem
$utf = New-Object System.Text.UTF8Encoding($false)
$json = New-Object System.Web.Script.Serialization.JavaScriptSerializer
$json.MaxJsonLength = 16777216
function Read-QuestFile($path) {
    $s = [IO.File]::ReadAllText($path) -replace ',\s*(?=[\]}])',''
    return $json.DeserializeObject($s)
}
function Read-EntryText($entry) {
    $reader = [IO.StreamReader]::new($entry.Open(), $utf)
    try { return $reader.ReadToEnd() } finally { $reader.Dispose() }
}
function Get-RussianText([string]$s) {
    return $s.Replace('цертусового кварца','истинного кварца').Replace('Цертусовый кварц','Истинный кварц').Replace('цертусовый кварц','истинный кварц').Replace('цертусовому кварцу','истинному кварцу').Replace('цертусовым кварцем','истинным кварцем').Replace('зарождающиеся блоки цертуса','зарождающихся блоков истинного кварца')
}
function Write-GuidePack($source,$path) {
    $zip = [IO.Compression.ZipFile]::Open($path,'Create')
    try {
        foreach ($entry in $source.Entries) {
            $n = $entry.FullName
            if ($n.EndsWith('/') -or $n.EndsWith('/pack.png')) { continue }
            if ($n.StartsWith('resourcepacks/russian/')) {
                $n = $n.Substring('resourcepacks/russian/'.Length)
            } elseif ($n -notmatch '^(META-INF/ftbevo2ru/licenses/|THIRD-PARTY-NOTICES\.md$|ftbevo2ru/source-attribution\.json$)') { continue }
            $stream = $zip.CreateEntry($n).Open()
            try {
                if ($n -match '^META-INF/|^THIRD-PARTY|^ftbevo2ru/') {
                    $inputStream = $entry.Open()
                    try { $inputStream.CopyTo($stream) } finally { $inputStream.Dispose() }
                    continue
                }
                $s = (Read-EntryText $entry).Replace("`r`n","`n")
                if ($n -eq 'pack.mcmeta') {
                    $meta = $json.DeserializeObject($s)
                    $meta['pack']['description'] = 'FTB Evolution 2 • Русские справочники и интерфейсы • адаптация trickititit 1.9.0'
                    $s = $json.Serialize($meta)
                }
                if ($n -match '/ae2guide/|/ae2/lang/') { $s = Get-RussianText $s }
                if ($n.EndsWith('certus_quartz_crystal_charged.md')) {
                    $s = $s.Substring(0,$s.IndexOf('<ItemLink')) + 'Поместите <ItemLink id="certus_quartz_crystal" /> в <ItemLink id="charger" />, чтобы зарядить его.\n\nИз заряженного кристалла можно получить <ItemLink id="fluix_crystal" /> и [зарождающиеся блоки истинного кварца](../items-blocks-machines/budding_certus.md).\n\n'.Replace('\n',[string][char]10) + $s.Substring($s.IndexOf('## '))
                }
                $bytes = $utf.GetBytes($s)
                $stream.Write($bytes,0,$bytes.Length)
            } finally { $stream.Dispose() }
        }
    } finally { $zip.Dispose() }
}
Write-Host 'FTB Evolution 2 RU'
if (!$Mode) { $Mode = Read-Host '1 — игрок, 2 — сервер. Введите номер' }
if ($Mode -notin '1','2') { throw 'Выберите 1 или 2.' }
if (!$Folder) {
    $Folder = (Read-Host 'Вставьте путь к папке с config и mods или нажмите Enter для выбора мышью').Trim().Trim('"')
}
if (!$Folder) {
    Add-Type -AssemblyName System.Windows.Forms
    $dialog = New-Object System.Windows.Forms.FolderBrowserDialog
    $dialog.Description = 'Выберите папку FTB Evolution 2 или сервера, где лежат config и mods'
    $dialog.ShowNewFolderButton = $false
    if ($dialog.ShowDialog() -ne 'OK') { exit 0 }
    $Folder = $dialog.SelectedPath
    $dialog.Dispose()
}
$Folder = (Get-Item -LiteralPath $Folder).FullName.TrimEnd('\')
$lang = 'config\ftbquests\quests\lang'
$root = Join-Path $Folder $lang
$en = Join-Path $root 'en_us'
if (!(Test-Path -LiteralPath $en)) { throw 'Не найдены квесты. Выберите папку с config и mods.' }
[string[]]$names = @(Get-ChildItem -LiteralPath $en -Recurse -Filter '*.json5' -File | ForEach-Object { $_.FullName.Substring($en.Length+1).Replace('\','/') })
[Array]::Sort($names,[StringComparer]::Ordinal)
$all = New-Object Text.StringBuilder
foreach ($n in $names) {
    $s = [IO.File]::ReadAllText((Join-Path $en $n)) -replace '\r\n?', [string][char]10
    [void]$all.Append($n).Append([char]0).Append($s).Append([char]0)
}
$hash = [BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash($utf.GetBytes($all.ToString()))).Replace('-','')
switch ($hash) {
    '94d47436afae3d256b40ef054ac659ab0016cb8dce9ef3e5e3d8651fe79fa54f' { $bm = $false }
    'b0118847fef3e9ce1eedd0cbca64a9777432a0b47852c887686b5d27cd41209f' { $bm = $true }
    default { throw 'Неизвестная версия квестов. Проверьте сборку. Файлы игры не изменены.' }
}
$fix = $json.DeserializeObject([IO.File]::ReadAllText((Join-Path $PSScriptRoot 'fixes.json')))
$jar = Join-Path $PSScriptRoot 'translation.jar'
$temp = $null
try {
    if (!(Test-Path -LiteralPath $jar)) {
        Write-Host 'Загружаю перевод с ForgeCDN...'
        $temp = [IO.Path]::GetTempFileName()
        $jar = $temp
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        (New-Object Net.WebClient).DownloadFile('https://mediafilez.forgecdn.net/files/10421/160/ftb-evolution-2-russian-neoforge-26.1.2-1.9.0.jar',$jar)
    }
    if ([BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash([IO.File]::ReadAllBytes($jar))).Replace('-','') -ne 'cc718512d896c713b23ad01104b4f7f4409a7d61ded3de46ceae7ff2534e1a51') { throw 'Неверный файл перевода 1.9.0.' }
    $source = [IO.Compression.ZipFile]::OpenRead($jar)
    try {
        $translations = $json.DeserializeObject((Read-EntryText ($source.GetEntry('ftbevo2ru/quests.json'))))
        $dest = Join-Path $PSScriptRoot ('FTB-RU-' + [guid]::NewGuid().ToString('N').Substring(0,8))
        foreach ($n in $names) {
            $chapter = Read-QuestFile (Join-Path $en $n)
            $rel = Join-Path 'ru_ru' $n
            $old = Join-Path $root $rel
            $ru = @{}
            if (Test-Path -LiteralPath $old) { $ru = Read-QuestFile $old }
            foreach ($k in $chapter.Keys) {
                $v = $chapter[$k]
                if ($ru.ContainsKey($k) -and ($v -is [array]) -eq ($ru[$k] -is [array]) -and ($ru[$k] -join '') -match '[а-яё]') { continue }
                $id = $k.Substring(6,6)
                if ($fix['extra'].ContainsKey($k)) { $ru[$k] = $fix['extra'][$k] }
                elseif ($v -is [array] -and $fix['custom'].ContainsKey($id) -and ($bm -or $id -in '1A850E','1B20BE')) { $ru[$k] = $fix['custom'][$id] }
                else {
                    $x = $translations[$k]['text']
                    if ($x -is [array]) { $ru[$k] = @(foreach ($line in $x) { Get-RussianText $line }) }
                    else { $ru[$k] = Get-RussianText $x }
                }
            }
            $target = Join-Path (Join-Path $dest $lang) $rel
            [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($target))
            [IO.File]::WriteAllText($target,$json.Serialize($ru),$utf)
        }
        $copy = 'config'
        if ($Mode -eq '1') {
            Write-Host 'Собираю ресурспак...'
            $packs = Join-Path $dest 'resourcepacks'
            [void][IO.Directory]::CreateDirectory($packs)
            Write-GuidePack $source (Join-Path $packs 'FTB-Evolution-2-RU-Local.zip')
            $copy = 'config и resourcepacks'
        }
        Write-Host "Готово! Перенесите $copy из $dest в $Folder" -ForegroundColor Green
    } finally { $source.Dispose() }
} finally { if ($temp) { Remove-Item -LiteralPath $temp } }
