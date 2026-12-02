# December 2, 2026 (Beijing): correct a mixed bibliography row

The previous scheduled deployment, run 46702097145, linked 2606.18100 (Arnav and Hazra) to an unrelated paper via a malformed Exoplanet.eu row. One unmatched closing anchor caused multiple rows to be interpreted as one. Remove only the mixed archived row, prevent recurrence with a regression-tested parser guard, and attach the verified MNRAS publisher record https://doi.org/10.1093/mnras/stag2126 (published online November 6). Retain the original preprint, work identity, first-seen date, and existing source scope. The unrelated DOI stag2133 belongs to a different work and is not an alias. No source cutoffs or workflow changes.

Keep the verified publisher result as a DOI-keyed record in the bibliography archive that discovered it, with journal and publisher provenance. The publisher record is not overwritten by a future scrape of the same bibliography row.
