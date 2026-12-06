# Statistical Analysis Plan

## Primary outcome
Exact-match plate accuracy on the fixed OCR-only test crop set. Report corpus CER as a complementary character-level metric.

## Unit of resampling
Frames from the same vehicle, plate identity or recording sequence may be correlated. Prefer cluster/ group bootstrap, sampling independent groups with replacement and retaining all rows belonging to each sampled group.

## Paired comparison
Compare two preprocessing methods on exactly the same test examples and OCR configuration. Report the observed paired accuracy difference and a 95% group-bootstrap interval. The included helper reports this interval; verify that the grouping column represents independent sampling units.

## Additional tests
McNemar's test may be used for paired binary correctness outcomes when its assumptions are suitable. Report sample size, discordant-pair counts and the exact test configuration. Do not choose a statistical test solely because it produces a small p-value.

## Interpretation
An interval crossing zero does not establish equivalence. Statistical significance does not establish practical value. Discuss effect size, runtime, subgroup sample counts and dataset representativeness.
