
#!/usr/bin/env bash

set -euo pipefail # 'e' stops in case of regular commands failure, 'u' identify using undefined parameters, '-o pipefail' identify failures withincommand chain

cd "$(dirname "$0")"

source .venv-linux/bin/activate

mkdir -p output

echo "Generating synthetic data..."
python generate_data.py

echo "Analyzing displacement..."

if [[ "${1:-}" == "--gui" ]]; then
    python analyze.py | tee output/analysis.log # run and display graph if graphic environment is available
else
    MPLBACKEND=Agg python analyze.py | tee output/analysis.log #  run without display
fi

echo "Analysis completed."
