# Amendment — Phase 7 cover-selection leakage audit

Date: 28 November 2026  
Status: post-output methodological correction; analysis remains exploratory and non-confirmatory.

The first diagnostic run showed that the percentile bootstrap interval for the high-dimensional total-variation norm was centered well above its observed value. The norm is upward-biased under resampling across 100 catalogue categories, so that interval is not reported as an uncertainty interval for population TV. The first-pass files are preserved under `results/phase7_security/initial_diagnostic/` for traceability; their TV point estimates and paired-randomization p-values remain unchanged.

The corrected analysis keeps the predeclared TV statistic and within-pair randomization test as its primary effect and test. It reports percentile bootstrap intervals only for the scalar cover0 selection rate, resampling unique message SHA-256 clusters within each family and retaining both segment choices within each sampled cluster. This scalar interval describes the share of segment choices taking the first endpoint in the frozen pair; it is not a confidence interval for TV or for image-classifier performance.

No data, family, catalogue, pair, selection, threshold, or randomization rule is changed. The correction prevents interpretation of the first-pass TV bootstrap intervals as valid inferential bounds. Outputs are overwritten only after the original first-pass outputs have been copied to the preservation directory.
