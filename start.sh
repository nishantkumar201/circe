#!/usr/bin/env bash

set -e

cd "$(dirname "$0")"

if [[ "$(uname -s)" == "Linux" ]]; then

    echo "Linux detected. Configuring CUDA environment."

    ENV_PREFIX=$(python -c 'import sys; print(sys.prefix)')
    PYTHON_VERSION=$(python -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')

    CUBLAS_LIB="$ENV_PREFIX/lib/python$PYTHON_VERSION/site-packages/nvidia/cublas/lib"

    if [[ -d "$CUBLAS_LIB" ]]; then
        export LD_LIBRARY_PATH="$CUBLAS_LIB${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
        echo "cuBLAS library path configured."
    fi

elif [[ "$(uname -s)" == "Darwin" ]]; then

    echo "macOS detected. No CUDA setup required."

fi

echo "Starting CIRCE..."

exec python main.py "$@"