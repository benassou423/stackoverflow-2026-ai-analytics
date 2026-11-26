"""Run the main() of every checks/check_*.py module: uv run python -m checks
A failed check stops the run with the assert that failed."""
import importlib
import pkgutil

import checks

for module_info in sorted(pkgutil.iter_modules(checks.__path__), key=lambda m: m.name):
    if module_info.name.startswith("check_"):
        module = importlib.import_module(f"checks.{module_info.name}")
        print(f"{module_info.name}")
        n_checks = module.main()
        print(f"{module_info.name}: {n_checks} checks passed")
