$ErrorActionPreference = "Stop"

Write-Host "`n======================================================================" -ForegroundColor Cyan
Write-Host "  Vera checks" -ForegroundColor Cyan
Write-Host "======================================================================`n" -ForegroundColor Cyan

Write-Host "[1/6] Checking Python"
$pyCmd = "python"
$pyArgs = @()
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    $pyCmd = "py"
    $pyArgs = @("-3")
}
& $pyCmd $pyArgs --version
if ($LASTEXITCODE -ne 0) { throw "Python 3 is required" }

Write-Host "`n[2/6] Running HTTP contracts..." -ForegroundColor Cyan
& $pyCmd $pyArgs tools/check_contract_ran.py
if ($LASTEXITCODE -ne 0) { throw "Contract gate failed" }

Write-Host "`n[3/6] Running pytest..." -ForegroundColor Cyan
& $pyCmd $pyArgs -m pytest -q
if ($LASTEXITCODE -ne 0) { throw "Pytest suite failed" }

Write-Host "`n[4/6] Running Judge Doctor Diagnostic..." -ForegroundColor Cyan
& $pyCmd $pyArgs tools/judge_doctor.py
$doctorExit = $LASTEXITCODE
if ($doctorExit -eq 2) {
    Write-Host "[PENDING] Judge doctor: no judge API key configured - live probe skipped." -ForegroundColor Yellow
    Write-Host "          Set GEMINI_API_KEY / GROQ_API_KEY / OPENAI_API_KEY and re-run for the live probe." -ForegroundColor Yellow
} elseif ($doctorExit -ne 0) {
    throw "Judge doctor: judge models unreachable or scorecards unparseable (exit $doctorExit)"
} else {
    Write-Host "[PASS] Judge doctor: live probe healthy." -ForegroundColor Green
}

Write-Host "`n[5/6] Running E1 evaluation (--no-llm over E1)..." -ForegroundColor Cyan
& $pyCmd $pyArgs -m harness.runner --set E1 --no-llm
if ($LASTEXITCODE -ne 0) { throw "Runner CI gate failed" }

Write-Host "`n[6/6] Checking category guides and validation cases..." -ForegroundColor Cyan
& $pyCmd $pyArgs -c @"
import re, glob

required_voice = [
    'docs/voice/dentists.md',
    'docs/voice/pharmacies.md',
    'docs/voice/salons.md',
    'docs/voice/gyms.md',
    'docs/voice/restaurants.md',
]
for p in required_voice:
    with open(p, 'r', encoding='utf-8') as f:
        content = f.read()
    assert not re.search(r'https?://[^\s]+', content), f'URL found in {p}'
    assert not re.search(r'[\u0900-\u097F]', content), f'Devanagari found in {p}'
    assert len(content.split()) >= 3000, p
    print(f'  [PASS] {p}')

with open('docs/validation-cases.md', 'r', encoding='utf-8') as f:
    cases = f.read()
findings = re.findall(r'^## ', cases, re.MULTILINE)
assert len(findings) == 20, f'Expected 20 cases, found {len(findings)} in docs/validation-cases.md'
print(f'  [PASS] docs/validation-cases.md: {len(findings)} cases')

assert glob.glob('harness/local_judge.py'), 'harness/local_judge.py missing'
assert glob.glob('harness/providers.py'), 'harness/providers.py missing'
print('  [PASS] harness/local_judge.py & harness/providers.py verified')

for s in ['e1_canonical.json', 'e2_full.json', 'e3_adversarial.json', 'e4_replays.json']:
    assert glob.glob(f'harness/eval_sets/{s}'), f'harness/eval_sets/{s} missing'
print('  [PASS] harness/eval_sets/ (E1-E4) verified')
"@
if ($LASTEXITCODE -ne 0) { throw "Missing documentation or test data" }

Write-Host "`n======================================================================" -ForegroundColor Green
Write-Host "  Vera checks completed. See provider status above." -ForegroundColor Green
Write-Host "======================================================================`n" -ForegroundColor Green
