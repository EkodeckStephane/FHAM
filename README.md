# FHAM — Bounded Intra-Cover Hash Assignment

FHAM (Flexible Hash-to-ASCII Mapping) is an assignment layer for mapping-based coverless image steganography. It assigns message symbols injectively to hash locations in a shared, unchanged reference image, subject to a bounded residual. An external authenticated record carries the location and residual information needed for reconstruction; the image alone does not contain the message.

The repository provides the FHAM implementation, tests, experiment configurations, and supporting evidence. The manuscript *Bounded Intra-Cover Hash Assignment for Coverless Image Steganography* is under review as a subscription article at *Signal Processing: Image Communication* (IMAGE-D-26-01586). Journal-submission files (article PDFs and LaTeX sources, reviewer responses, cover letters, marked comparisons, and supplementary documents) are not hosted in this public software repository.

## Scientific scope

FHAM studies the combinatorial assignment between message values and descriptor-derived hash locations. It does not modify image pixels. The descriptor, assignment method, authenticated record, and transmission channel have distinct responsibilities. Assignment feasibility on an original cover is reported separately from exact recovery after image or channel transformations.

## Main findings

- With `B = 2`, assignment feasibility at length 200 is 100% on the controlled covers and 74.4% on the stress corpus.
- At length 200, feasibility is 100% for uniform-byte and printable-ASCII messages, 12.5% for templated text, and 0% for repeated-byte messages.
- In a separate `B = 4`, `L = 12` recovery profile, exact recovery under JPEG quality 75 and Gaussian noise `σ = 2` is 94.00–98.75%; protected records are 2.5–2.6 times the size of direct AES-GCM message protection.
- Geometric transformations, especially cropping and rotation, reduce exact recovery and require reliable synchronization.
- A post hoc audit found a measurable cover-selection bias for one fixed catalogue and selection policy (catalogue-identity AUC 0.562). This exploratory result is not a general pixel-based steganalysis benchmark.
- Tested transport profiles remain distinguishable under some evaluated feature sets; the reported detection results apply to the specified local profiles and captured traffic.

The code, test suite, and experiment scripts are distributed through the [GitHub releases](https://github.com/EkodeckStephane/FHAM/releases). Journal-submission documents are kept outside this repository.

## Reproduction

Create a Python environment from `requirements.txt`, then run the documented test suite and experiment entry points. Experiment inputs and outputs retained in this repository are accompanied by provenance and SHA-256 evidence where available. BOSSBase, BOWS2, COCO, and packet-capture datasets remain subject to their original distributors' terms; acquisition instructions identify the applicable sources.

The latest software-only reproducibility artifact, FHAM v1.0.2, is archived at Zenodo ([10.5281/zenodo.24660588](https://doi.org/10.5281/zenodo.24660588)). Its deposit contains the software and reproducibility code; journal-submission documents remain outside the public software repository.

## Authors

Habibatou Mindja; Ibrahima Touré; Stéphane Gaël R. Ekodeck; Serge Alain Ebele; Leonel Moyou Metcheka; Daniel Tieudjo; René Ndoundam.

## License

See [LICENSE](LICENSE) for software licensing. Dataset and third-party material terms remain with their respective distributors.
