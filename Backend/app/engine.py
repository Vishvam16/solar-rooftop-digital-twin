"""Simulation engines.

PySDEngine (default) executes the ORIGINAL Vensim .mdl through PySD.
Every run starts from a freshly loaded model object with the model's own initial
conditions, so no state carries over between runs.

ReferenceEngine (only with SOLAR_ENGINE=reference) is the validation oracle; see
validation/reference_model.py. It exists as a documented fallback if PySD cannot
translate a construct, and must be validated against PySD/Vensim first.
"""
import shutil
import threading
from abc import ABC, abstractmethod
import pandas as pd
from .config import MDL_PATH, CACHE_DIR, SERIES_VARS


class Engine(ABC):
    name = "abstract"

    @abstractmethod
    def run(self, params: dict) -> pd.DataFrame:
        """Return a DataFrame indexed by time with one column per name in SERIES_VARS."""


class PySDEngine(Engine):
    name = "pysd"

    def __init__(self):
        import pysd  # imported here so the package can be inspected without PySD installed
        self._pysd = pysd
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        local_mdl = CACHE_DIR / MDL_PATH.name
        shutil.copyfile(MDL_PATH, local_mdl)
        # Translate once; fresh model objects are then loaded from the translated file per run.
        self._py_file = local_mdl.with_suffix(".py")
        pysd.read_vensim(str(local_mdl))  # writes the .py file next to the .mdl
        self._lock = threading.Lock()
        self.version = getattr(pysd, "__version__", "unknown")

    def run(self, params: dict) -> pd.DataFrame:
        with self._lock:
            model = self._pysd.load(str(self._py_file))  # fresh object => original initial conditions
            df = model.run(params=params or None, return_columns=SERIES_VARS,
                           initial_condition="original")
            df = self._restore_names(model, df)
        missing = [c for c in SERIES_VARS if c not in df.columns]
        if missing:
            raise RuntimeError(f"PySD output is missing variables: {missing}")
        return df[SERIES_VARS]

    @staticmethod
    def _restore_names(model, df: pd.DataFrame) -> pd.DataFrame:
        """PySD may return python-style names; map them back to the original Vensim names."""
        if all(c in df.columns for c in SERIES_VARS):
            return df
        ns = getattr(model, "namespace", {})  # original name -> python name
        rev = {py: orig for orig, py in ns.items()}
        return df.rename(columns=rev)


class ReferenceEngine(Engine):
    name = "reference"

    def run(self, params: dict) -> pd.DataFrame:
        from validation.reference_model import simulate
        return simulate(params)


def make_engine(kind: str = "pysd") -> Engine:
    return ReferenceEngine() if kind == "reference" else PySDEngine()
