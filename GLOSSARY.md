# CorridorLens

Terms for the independent railway corridor inspection demonstration and its evidence.

## Source and geometry

**Source point cloud**: A set of measured or synthetic spatial observations in a source coordinate system, with associated metadata and attributes.

**Embedded CRS**: The coordinate reference system encoded in a source point cloud's file metadata, when present.

**External CRS**: A coordinate reference system documented independently of the file itself, with traceable provenance.

**Reference alignment**: A directed spatial path representing the track centreline used as the reference for track-relative observations.

**Track-relative observation**: A spatial observation expressed as distance along a **Reference alignment**, signed lateral offset and height relative to a stated track reference.

**Coverage**: The extent of the track region supported by observations adequate for a stated analysis.

## Inspection and evidence

**Demonstration envelope**: A configurable geometric region relative to a **Reference alignment**, used to illustrate potential infringement detection.

**Infringement candidate**: An observation or group of observations meeting a configured geometric criterion against a **Demonstration envelope**, for inspection and review.

**Boundary uncertainty**: A valid projected observation within the configured distance of the **Demonstration envelope** boundary, on either side.

**Unknown**: An analysis state where the available evidence is insufficient, ambiguous or invalid for the intended conclusion.

**Synthetic ground truth**: Known, independently specified reference geometry or observations generated for evaluating the demonstration.

**Inspection run**: An identified analysis of source data with recorded inputs, configuration, results, limitations and provenance.
