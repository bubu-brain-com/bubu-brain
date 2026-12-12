param([ValidateSet('install','start','status')][string]$Command = 'status')
$ErrorActionPreference = 'Stop'
switch ($Command) {
    'install' {
        & {
            $ErrorActionPreference = 'Stop'
            $root = Join-Path $HOME 'bubu-microstack'
            $zip = 'BUBU-CTL-0.3.0-kernel-2.5.49-windows-x86_64-docs-r1.zip'
            $expected = '24e3c84644bc8c9c37d32c580fc3d861aec65ffe165344346f212d9cf546c74c'
            if (Test-Path $root) { throw 'Directory exists. Use step 2 to restart.' }
            New-Item -ItemType Directory -Path $root | Out-Null
            gh release download v2.5.49-ctl.0.3.0-docs-r1 -R bubu-brain-com/bubu-brain -p $zip -D $root
            if ($LASTEXITCODE) { throw 'Download failed' }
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
                .\bubu-ctl.exe init --port 18920 --json | Out-Null
                if ($LASTEXITCODE) { throw 'Initialization failed' }
            }
            $line = @(Get-Content $env:BUBU_CTL_CONFIG | Where-Object { $_ -match '^BUBU_CTL_TOKEN=.+' })
            if ($line.Count -ne 1) { throw 'Invalid ctl.env' }
            try {
                $env:UMEM_INTERNAL_TOKEN = $line[0].Split('=', 2)[1]
                .\umem-core.exe
            } finally {
                Remove-Item Env:UMEM_INTERNAL_TOKEN -ErrorAction SilentlyContinue
            }
        }
        if ($LASTEXITCODE) { exit $LASTEXITCODE }
    }
    'status' {
        Set-Location (Join-Path $HOME 'bubu-microstack') -ErrorAction Stop
        $env:BUBU_CTL_CONFIG = Join-Path $PWD 'ctl.env'
        .\bubu-ctl.exe doctor --json
        if ($LASTEXITCODE) { exit $LASTEXITCODE }
        .\bubu-ctl.exe info --json
        exit $LASTEXITCODE
    }
}
