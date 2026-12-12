$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
if (!(Test-Path .venv/Scripts/python.exe) -or !(Test-Path app/streamlit_app.py)) {
    throw 'Prepare the local Python environment and app as described in README.md.'
}
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
& .venv/Scripts/python.exe -m streamlit run app/streamlit_app.py --server.address 127.0.0.1 --browser.gatherUsageStats false @args
exit $LASTEXITCODE
