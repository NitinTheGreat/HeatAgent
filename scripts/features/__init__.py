"""Phase 2 feature-engineering modules.

Each module exposes ``extract(points_df) -> (DataFrame, ModuleResult)``:

* the DataFrame is indexed the same as the input points, one column per feature;
* the ModuleResult carries the column list, any failures, and provenance
  (scene ids, dates, URLs) for the report.

Modules never raise on a missing tile or an uncovered point — they record the
problem and return NaN for the affected rows, so one bad source cannot take
down the whole run.
"""

from . import config  # noqa: F401
