param(
    [Parameter(Mandatory=$true)]
    [string]$FilePath,

    [ValidateSet('US', 'UK')]
    [string]$Dialect = 'US',

    [switch]$AllowWe,

    [int]$MinWords = 0,
    [int]$MaxWords = 0
)

$ErrorActionPreference = 'Stop'
$text = Get-Content -LiteralPath $FilePath -Raw -Encoding UTF8
$words = @($text -split '\s+' | Where-Object { $_ -ne '' })
$wordCount = $words.Count
$charCount = $text.Length
$paras = @($text -split '(\r?\n){2,}' | Where-Object { $_.Trim() -ne '' })

$protected = $text -replace '\bet al\.', 'et_al' -replace '\bpp?\.\s*(\d)', 'p_$1'
$sentences = @([regex]::Split($protected.Trim(), '(?<=[.!?])\s+(?=[A-Z\u201C"])') | Where-Object { $_.Trim() -ne '' })
$sentLens = @($sentences | ForEach-Object { ($_ -split '\s+' | Where-Object { $_ -ne '' }).Count })
$meanLen = if ($sentLens.Count -gt 0) { ($sentLens | Measure-Object -Average).Average } else { 0 }
$variance = if ($sentLens.Count -gt 0) { ($sentLens | ForEach-Object { [Math]::Pow($_ - $meanLen, 2) } | Measure-Object -Average).Average } else { 0 }
$sdLen = [Math]::Sqrt($variance)
$cvLen = if ($meanLen -gt 0) { $sdLen / $meanLen } else { 0 }

$errors = @()
$warnings = @()

if ($MinWords -gt 0 -and $wordCount -lt $MinWords) { $errors += "Word count ($wordCount) below minimum ($MinWords)." }
if ($MaxWords -gt 0 -and $wordCount -gt $MaxWords) { $errors += "Word count ($wordCount) exceeds maximum ($MaxWords)." }
if ($cvLen -lt 0.25 -and $sentences.Count -ge 8) {
    $warnings += ("Low sentence-length variation (CV={0:N2}, SD={1:N1}w). Mix concise 14-18w sentences with 32-45w analytical sentences." -f $cvLen, $sdLen)
}

$ukPatterns = @(
    '\bprioritise\w*\b', '\brealise\w*\b', '\banalyse\w*\b', '\bmaximise\w*\b', '\bminimise\w*\b',
    '\borganise\w*\b', '\brecognise\w*\b', '\bemphasise\w*\b', '\bsummarise\w*\b', '\bcategorise\w*\b',
    '\bidealise\w*\b', '\bcriticise\w*\b', '\bbehaviour\w*\b', '\bfavour\w*\b', '\bunfavourable\b',
    '\bcolour\w*\b', '\bneighbour\w*\b', '\blabour\w*\b', '\bhonour\w*\b', '\bhumour\w*\b',
    '\bcentre\w*\b', '\btheatre\w*\b', '\bmetre\w*\b', '\bfibre\w*\b',
    '\btravell(ed|ing|er|ers)\b', '\bcancell(ed|ing)\b', '\blabell(ed|ing)\b', '\bmodell(ed|ing)\b',
    '\bdefence\b', '\boffence\b', '\blicence\b', '\bpractise\b',
    '\bcatalogue\w*\b', '\bdialogue\w*\b', '\bprogramme\w*\b', '\bgrey\b', '\bsceptic\w*\b',
    '\bjewellery\b', '\bwhilst\b', '\bamongst\b', '\btowards\b', '\bafterwards\b',
    '\bqueue\w*\b', '\bholiday photos\b'
)

$usPatterns = @(
    '\bprioritize\w*\b', '\brealize\w*\b', '\banalyze\w*\b', '\bmaximize\w*\b', '\bminimize\w*\b',
    '\borganize\w*\b', '\brecognize\w*\b', '\bemphasize\w*\b', '\bsummarize\w*\b', '\bcategorize\w*\b',
    '\bidealize\w*\b', '\bcriticize\w*\b', '\bbehavior\w*\b', '\bfavor\b', '\bfavorable\b', '\bfavorably\b',
    '\bunfavorable\b', '\bcolor\w*\b', '\bneighbor\w*\b', '\blabor\b', '\bhonor\w*\b', '\bhumor\w*\b',
    '\bcenter\w*\b', '\btheater\w*\b', '\bfiber\w*\b',
    '\btravel(ed|ing|er|ers)\b', '\bcancel(ed|ing)\b', '\blabel(ed|ing)\b', '\bmodel(ed|ing)\b',
    '\bdefense\b', '\boffense\b', '\bgray\b', '\bskeptic\w*\b', '\bjewelry\b',
    '\bvacation\w*\b', '\bwaiting lines\b', '\bcoworker\w*\b'
)

$dialectBlacklist = if ($Dialect -eq 'US') { $ukPatterns } else { $usPatterns }
foreach ($pat in $dialectBlacklist) {
    $m = [regex]::Matches($text, $pat, 'IgnoreCase')
    if ($m.Count -gt 0) {
        $vals = ($m | ForEach-Object { $_.Value } | Select-Object -Unique) -join ', '
        $errors += "Dialect mismatch ($pat): $vals"
    }
}

$syntheticPatterns = @(
    '\bdelve\w*\b', '\bunderscore\w*\b', '\bpivotal\b', '\btapestry\b',
    '\btestament to\b', '\blandscape of\b', '\bmultifaceted\b', '\binterplay\b',
    '\bintricacies\b', '\bbolster\w*\b', '\bgarner\w*\b', '\bparamount\b',
    '\bindelible\b', '\bbeacon of\b', '\brealm of\b', '\bcatalyst for\b',
    '\bnot only\b[\s\S]{1,80}?\bbut also\b',
    '\bplays? a (crucial|vital|pivotal|key|central) role\b',
    '\bserves? as a (reminder|testament|cornerstone|catalyst)\b',
    '\bdoes not automatically\b', '\bdoes automatically\b',
    '\bpaving the way\b', '\bshedding light on\b'
)

foreach ($pat in $syntheticPatterns) {
    $m = [regex]::Matches($text, $pat, 'IgnoreCase')
    if ($m.Count -gt 0) {
        $vals = ($m | ForEach-Object { $_.Value } | Select-Object -Unique) -join ', '
        $errors += "Synthetic lexicon / bigram hit ($pat): $vals"
    }
}

$informalPatterns = @(
    '\bcheck if\b', '\bchecked if\b', '\bfind out\b', '\bfound out\b',
    '\bpoint out\b', '\bpointed out\b', '\blook into\b', '\blooked into\b',
    '\bcome up with\b', '\bcame up with\b', '\bbring about\b', '\bbrought about\b',
    '\bdue to the fact\b', '\bgiven the fact\b', '\bhave a tendency to\b', '\bhas a tendency to\b',
    '\bquite (fast|fine|good|big|small)\b', '\blooking back\b',
    '\bdid (note|show|find|observe|demonstrate)\b'
)

foreach ($pat in $informalPatterns) {
    $m = [regex]::Matches($text, $pat, 'IgnoreCase')
    if ($m.Count -gt 0) {
        $vals = ($m | ForEach-Object { $_.Value } | Select-Object -Unique) -join ', '
        $errors += "Informal / phrasal construction ($pat): $vals"
    }
}

$pronounPat = if ($AllowWe) {
    '\b(I|me|my|mine|myself|you|your|yours|yourself)\b'
} else {
    '\b(we|us|our|ourselves|I|me|my|mine|myself|you|your|yours|yourself)\b'
}
$pMatches = [regex]::Matches($text, $pronounPat)
if ($pMatches.Count -gt 0) {
    $vals = ($pMatches | ForEach-Object { $_.Value } | Select-Object -Unique) -join ', '
    $errors += "Disallowed personal pronoun(s): $vals"
}

$badWhereas = [regex]::Matches($text, '(?<![,;])\s+\bwhereas\b', 'IgnoreCase')
if ($badWhereas.Count -gt 0) {
    $errors += "Missing comma or semicolon before 'whereas' ($($badWhereas.Count)x)."
}

$emDashes = ([regex]::Matches($text, '\u2014|--')).Count
if ($emDashes -gt 0) {
    $errors += "Em-dash detected ($emDashes x); replace with commas, parentheses, or semicolons."
}

$textNoParens = [regex]::Replace($text, '\([^)]*\)', '()')
$clauseSemicolons = ([regex]::Matches($textNoParens, ';')).Count
$textNoTime = [regex]::Replace($textNoParens, '\b\d+:\d+\b', '0_0')
$proseColons = ([regex]::Matches($textNoTime, ':')).Count
if ($proseColons -gt 0) {
    $errors += "Prose colon outside citations detected ($proseColons x); rewrite as complete clause."
}

$partTails = ([regex]::Matches($text, ',\s*(noting|observing|highlighting|underscoring|emphasizing|showcasing|demonstrating)\s+that\b', 'IgnoreCase')).Count
$tailCap = [Math]::Max(3, [int][Math]::Round(3.0 * ($wordCount / 2000.0)))
if ($partTails -gt $tailCap) {
    $errors += "Participial commentary tails ($partTails) exceed cap (<= $tailCap)."
}

Write-Host "=== ACADEMIC PROSE AUDIT: $FilePath ==="
Write-Host ("Words: {0} | Chars: {1} | Paragraphs: {2} | Sentences: {3} (mean={4:N1}w, SD={5:N1}w, CV={6:N2})" -f $wordCount, $charCount, $paras.Count, $sentences.Count, $meanLen, $sdLen, $cvLen)
Write-Host ("Clause semicolons: {0} | Prose colons: {1} | Participial tails: {2}" -f $clauseSemicolons, $proseColons, $partTails)

$warnings | ForEach-Object { Write-Host "  [WARN] $_" -ForegroundColor Yellow }
if ($errors.Count -gt 0) {
    Write-Host "AUDIT FAILED:" -ForegroundColor Red
    $errors | ForEach-Object { Write-Host "  [FAIL] $_" -ForegroundColor Red }
    exit 1
} else {
    Write-Host "AUDIT PASSED (0 errors)." -ForegroundColor Green
    exit 0
}
