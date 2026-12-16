param([ValidateSet('install','start','status')][string]$Command = 'status')
$ErrorActionPreference = 'Stop'
switch ($Command) {
    'install' {
        & {
            $ErrorActionPreference = 'Stop'
            $root = Join-Path $HOME 'bubu-microstack'
            $zip = 'BUBU-CTL-0.3.0-kernel-2.5.53-windows-x86_64.zip'
            $expected = '66238e9acc4a6eb521d73db7530f66da70d4a6e08a8537b4d9903fa0fb437d69'
            if (Test-Path $root) { throw 'Directory exists. Use start to restart.' }
            New-Item -ItemType Directory -Path $root | Out-Null
            Invoke-WebRequest -Uri "https://download.bubu-brain.com/releases/bubu_ctl/windows-x86_64/$zip" -OutFile (Join-Path $root $zip)
            $file = Join-Path $root $zip
            if ((Get-FileHash $file -Algorithm SHA256).Hash -ne $expected) { throw 'SHA-256 mismatch' }
            Expand-Archive -LiteralPath $file -DestinationPath $root
        }
    }
    'start' {
        & {
            $ErrorActionPreference = 'Stop'
            Set-Location (Join-Path $HOME 'bubu-microstack')
            $env:BUBU_CTL_CONFIG = Join-Path $PWD 'ctl.env'
            $env:UMEM_BASE_DIR = Join-Path $PWD 'data'
            $env:UMEM_HOST = '127.0.0.1'
            $env:UMEM_PORT = '18920'
            if (!(Test-Path $env:BUBU_CTL_CONFIG)) {
                if (Test-Path $env:UMEM_BASE_DIR) { throw 'Restore the original ctl.env first' }
                .\microstack\bubu-ctl.exe init --port 18920 --json | Out-Null
                if ($LASTEXITCODE) { throw 'Initialization failed' }
            }
            $line = @(Get-Content $env:BUBU_CTL_CONFIG | Where-Object { $_ -match '^BUBU_CTL_TOKEN=.+' })
            if ($line.Count -ne 1) { throw 'Invalid ctl.env' }
            try {
                $env:UMEM_INTERNAL_TOKEN = $line[0].Split('=', 2)[1]
                .\microstack\umem-core.exe
            } finally {
                Remove-Item Env:UMEM_INTERNAL_TOKEN -ErrorAction SilentlyContinue
            }
        }
        if ($LASTEXITCODE) { exit $LASTEXITCODE }
    }
    'status' {
        Set-Location (Join-Path $HOME 'bubu-microstack') -ErrorAction Stop
        $env:BUBU_CTL_CONFIG = Join-Path $PWD 'ctl.env'
        .\microstack\bubu-ctl.exe doctor --json
        if ($LASTEXITCODE) { exit $LASTEXITCODE }
        .\microstack\bubu-ctl.exe info --json
        exit $LASTEXITCODE
    }
}
