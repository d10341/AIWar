# GhepMap.bat starts this: it puts the finished maps together from their pieces in map_parts (written by mapparts.py),
# byte for byte, and checks each against its SHA-256. Needs nothing but Windows (PowerShell 5.1), no Python and no game.
#   -Parts <map_parts folder>   -Out <folder for the maps>      default: those of this repo
# The messages are Vietnamese without accents: a console does not show the accents on every PC.
param([string]$Parts = '', [string]$Out = '')
$ErrorActionPreference = 'Stop'
$repo = [IO.Path]::GetFullPath([IO.Path]::Combine((Split-Path -Parent $MyInvocation.MyCommand.Path), '..\..'))
if (-not $Parts) { $Parts = [IO.Path]::Combine($repo, 'map_parts') }
if (-not $Out) { $Out = $repo }
$Parts = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Parts)
$Out = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Out)

function Get-Sum([string]$path) {
    $sha = New-Object Security.Cryptography.SHA256CryptoServiceProvider
    $f = New-Object IO.FileStream($path, 'Open', 'Read', 'ReadWrite', 1048576)
    try { return [BitConverter]::ToString($sha.ComputeHash($f)).Replace('-', '').ToLower() } finally { $f.Close() }
}

$lists = @()
if ([IO.Directory]::Exists($Parts)) { $lists = @([IO.Directory]::GetFiles($Parts, '*.w3x.txt') | Sort-Object) }
if ($lists.Count -eq 0) {
    Write-Host "Khong thay danh sach map trong $Parts. Hay git pull (hoac tai lai repo) roi chay lai."
    exit 1
}
[void][IO.Directory]::CreateDirectory($Out)
Write-Host "Ghep $($lists.Count) map vao $Out"
$held = New-Object 'Collections.Generic.Dictionary[string,byte[]]'      # most pieces are in all the maps: read once
$bad = 0
$again = '. Hay chay lenh: git checkout -- map_parts'
foreach ($list in $lists) {
    $name = [IO.Path]::GetFileNameWithoutExtension($list)
    $map = [IO.Path]::Combine($Out, $name)
    $tmp = "$map.tmp"
    $to = $null
    try {
        $rows = [IO.File]::ReadAllLines($list)
        if ($rows[0] -ne 'AIWar map list 1') { throw "danh sach map khong dung dang$again" }
        $size, $sum = $rows[1].Split(' ')
        if ([IO.File]::Exists($map) -and (New-Object IO.FileInfo($map)).Length -eq [long]$size -and (Get-Sum $map) -eq $sum) {
            Write-Host ("  {0,-32} da la ban moi nhat" -f $name)
            continue
        }
        $sha = New-Object Security.Cryptography.SHA256CryptoServiceProvider
        $to = New-Object IO.FileStream($tmp, 'Create', 'Write', 'None', 1048576)
        for ($i = 2; $i -lt $rows.Length; $i++) {
            $key = $rows[$i].Substring(0, 40)
            $piece = $null
            if (-not $held.TryGetValue($key, [ref]$piece)) {
                $path = [IO.Path]::Combine([IO.Path]::Combine($Parts, $key.Substring(0, 2)), $key)
                if (-not [IO.File]::Exists($path)) { throw "thieu manh $key$again" }
                $piece = [IO.File]::ReadAllBytes($path)
                $held[$key] = $piece
            }
            $to.Write($piece, 0, $piece.Length)
            [void]$sha.TransformBlock($piece, 0, $piece.Length, $null, 0)
        }
        $to.Close()
        [void]$sha.TransformFinalBlock((New-Object byte[] 0), 0, 0)
        if ([BitConverter]::ToString($sha.Hash).Replace('-', '').ToLower() -ne $sum) { throw "ghep ra khong dung ban goc$again" }
        if ([IO.File]::Exists($map)) { [IO.File]::Delete($map) }
        [IO.File]::Move($tmp, $map)
        Write-Host ("  {0,-32} xong, {1:N1} MB" -f $name, ([long]$size / 1e6))
    }
    catch {
        $bad++
        if ($to) { $to.Close() }
        if ([IO.File]::Exists($tmp)) { [IO.File]::Delete($tmp) }
        $why = $_.Exception
        while ($why.InnerException) { $why = $why.InnerException }
        if ($why -is [IO.IOException] -or $why -is [UnauthorizedAccessException]) { $hint = ' (neu game dang mo map nay, hay thoat game roi chay lai)' } else { $hint = '' }
        Write-Host ("  {0,-32} LOI: {1}{2}" -f $name, $why.Message, $hint)
    }
}
if ($bad) { Write-Host "$bad map bi loi."; exit 1 }
Write-Host 'Xong, khong co loi.'
exit 0
