# The flags every uv call in the hooks takes. `gate.sh` and `setup.sh` source it.
#
# A hook runs uv inside the project of the user, so the venv, the pinned Python
# and the uv config of that project would reach the hook. One check and one
# run with the same flags agree on whether the hooks can run.
# `--no-config` skips the user config too, so all three read the same settings.

unset VIRTUAL_ENV
python='>=3.12'
isolated="--no-config --no-python-downloads --python $python"
