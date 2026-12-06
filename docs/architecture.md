# System Architecture

## Data flow

1. **Input adapter** validates image readability, shape and color convention (OpenCV BGR).
2. **Detector** returns plate bounding boxes and confidence values.
3. **Cropper** clips coordinates to image bounds and rejects invalid boxes.
4. **Quality assessment** estimates brightness, contrast and sharpness; these are heuristic indicators, not universal perceptual-quality scores.
5. **Preprocessor** applies exactly one configured transform or a transparent adaptive selection rule.
6. **OCR adapter** returns raw text regions and confidence values.
7. **Normalizer** stores raw output separately from normalized output; normalization is not legal validation.
8. **Evaluator/exporter** reports OCR-conditional and source-image end-to-end results separately.

## Interfaces

Model wrappers are lazy-loaded so data utilities and unit tests do not require heavyweight model packages. Detection and OCR dependencies are optional extras. All image arrays passed into the pipeline must be documented as BGR or grayscale.

## Failure handling

- unreadable image: raise a descriptive input error;
- no detection: return an empty prediction and count it as an end-to-end miss;
- invalid crop: discard the detection and log the reason;
- OCR empty output: retain an empty prediction rather than inventing text;
- missing weights/dependency: raise an actionable error before inference.

## Reproducibility

Persist model/config versions, commit SHA, data manifest hash, package versions, hardware, random seed and timing protocol with every experiment.
