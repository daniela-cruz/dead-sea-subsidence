
#!/usr/bin/env bash

set -euo pipefail # 'e' stops in case of regular commands failure, 'u' identify using undefined parameters, '-o pipefail' identify failures withincommand chain

cd "$(dirname "$0")"

if [ -n "$VIRTUAL_ENV" ]; then
    echo "Using active virtual environment: $VIRTUAL_ENV"

elif [ -f ".venv-linux/bin/activate" ]; then
    source .venv-linux/bin/activate

elif [ -f "$HOME/.venvs/dead_sea_subsidence/bin/activate" ]; then
    source "$HOME/.venvs/dead_sea_subsidence/bin/activate"

else
    echo "Error: Virtual environment not found."
    exit 1
fi

mkdir -p output

echo "Generating synthetic data..."
python generate_data.py

echo "Analyzing displacement..."

if [[ "${1:-}" == "--gui" ]]; then
    python analyze.py | tee output/analysis.log # GUI mode: run and display graph if graphic environment is available (bash run.sh --gui)
else
    MPLBACKEND=Agg python analyze.py | tee output/analysis.log #  Headless mode: run without display (bash run.sh)
fi

echo "Analysis completed."
