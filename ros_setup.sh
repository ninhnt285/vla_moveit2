#!/usr/bin/env bash
set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VLA_WS="${PROJECT_ROOT}/vla_ws"
BASHRC="${HOME}/.bashrc"

mkdir -p "${VLA_WS}/src"

if ! grep -Fq "source /opt/ros/jazzy/setup.bash" "${BASHRC}"; then
  echo "source /opt/ros/jazzy/setup.bash" >> "${BASHRC}"
fi

if ! grep -Fq "source ${VLA_WS}/install/setup.bash" "${BASHRC}"; then
  cat >> "${BASHRC}" <<EOF

if [ -f "${VLA_WS}/install/setup.bash" ]; then
  source "${VLA_WS}/install/setup.bash"
fi
EOF
fi

echo "ROS setup finished."
echo "Workspace prepared at: ${VLA_WS}"
echo "Open a new terminal, or run: source ~/.bashrc"