# meta2fdp

[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-blue.svg)](pyproject.toml)

**Extract metadata from source systems, transform it to RDF, and publish it to a [FAIR Data Point](https://specs.fairdatapoint.org/) (FDP).**

`meta2fdp` is a Python framework made and mainted by the LUMC as a starting point for onboarding dataset metadata to the [Health-RI](https://www.health-ri.nl/) health-data catalogue.

> **Status:** Beta (v1.0.0). The API may still change between releases.

## Why meta2fdp?

meta2fdp lets you push your metadata to a FAIR Data Point by keeping source-specific logic separate from FDP publishing logic. You describe how your source columns map to schema fields, and it handles validation, RDF serialization and publishing, using the existing Health-RI schema support. Pipelines are built from reusable connector, extractor, transformer and publishing components, so a new source, schema or FDP client means adding or changing one component, not rewriting the pipeline.

It is meant for **data stewards** who publish catalogue and dataset metadata to an FDP, and for **developers** who extend it with new connectors, schemas or FDP clients.

## How it works

```mermaid
flowchart LR
    A[(Source system)] --> B[Connector]
    B --> C[Extractor]
    C --> D[Transformer]
    D --> E[FDP client]
    E --> F[(FAIR Data Point)]
```

| Stage | Responsibility |
|---|---|
| **Connector** | Connects to the source and reads the raw data. |
| **Extractor** | Applies your field mappings and produces a DataFrame. |
| **Transformer** | Adds schema defaults, validates against the schema, and serializes to RDF. |
| **FDP client** | Publishes the catalogues and datasets to the FDP. |

Field **mappings** and institution **defaults** are plain YAML files, so changing them needs no code changes.

| Supported | |
|---|---|
| Connectors | CSV |
| Schemas | Health-RI core v2 |
| FDP | v2 client, integration tested against FDP 1.16.x |
| SEMPyRO | `==2.0.0` |

## Installation

Requires Python 3.12 or newer.

```bash
git clone --recurse-submodules https://github.com/LUMC-DCC/meta2fdp.git
cd meta2fdp
uv sync                      # recommended
# or: python -m pip install -e .
```

Check the installation with `meta2fdp`. This only prints a confirmation. Pipelines are run through the Python API.

## Quick start

This assembles a pipeline that publishes a catalogue and its datasets from two CSV files to a local FDP. The input and mapping files are the ones used by the test suite.

```python
from pathlib import Path

import yaml

from meta2fdp.bootstrap import register_modules, register_transformer_configs
from meta2fdp.config.connector.csvconnector import CSVConnectorConfig
from meta2fdp.config.extractor.extractor import ExtractorConfig
from meta2fdp.config.fdp.fdpconfig import FDPConfig
from meta2fdp.pipeline.publish_catalogs_datasets_metadata import (
    PublishCatalogsDatasetsMetadataPipeline,
)


# Register the available meta2fdp modules
registries = register_modules()


# Configure the CSV input
connector_config = CSVConnectorConfig(
    name="csv_connector",
    connector_name="CSVConnector",
    connector_type="csv",
    separator=";",
    header=0,
    catalog_input_file=Path(
        "tests/data/input/Health-RI_LUMC_catalogue.csv"
    ),
    dataset_input_file=Path(
        "tests/data/input/Health-RI_LUMC_datasets.csv"
    ),
)


# Load the field mappings from YAML
# (mapping_file is not read anywhere internally, so we load it ourselves
# and pass the parsed dict in as `mappings`)
with open("tests/config/mappings_test.yaml") as f:
    mappings = yaml.safe_load(f)["mappings"]


# Configure metadata extraction
extractor_config = ExtractorConfig(
    name="df_extractor",
    config_type="extractor",
    extractor_name="DFExtractor",
    extractor_type="df",
    mappings=mappings,
)


# Get the Health-RI v2 schema
transformer_configs = register_transformer_configs()
schema_config = transformer_configs["HRIcore_v2_LUMC"]


# Load LUMC default metadata
schema_config.get_default_values(
    "config/defaults/default_values_lumc.yaml"
)

# Configure the local FAIR Data Point
fdp_config = FDPConfig(
    name="FDPClient",
    fdp_version="v2",
    URL="http://localhost",
    environmentprovider=registries["secrets"]["env"](),
    keyringprovider=registries["secrets"]["keyring"](),
)


# Create the pipeline
pipeline = PublishCatalogsDatasetsMetadataPipeline(
    connector_config=connector_config,
    extractor_config=extractor_config,
    schema_config=schema_config,
    FDP_config=fdp_config,
    registries=registries,
)


# Run the pipeline
pipeline.run()
```

Building the configs only assembles the pipeline. `pipeline.run()` publishes, so it needs a reachable FDP and credentials. The username comes from the `FDP_USERNAME` environment variable. The API key comes from the system keyring, which must contain an entry for the FDP URL (the same `URL` you pass to `FDPConfig`) and the username, holding the associated API key. Add it once with:
 
```bash
keyring set <FDP URL> <username>
```
 
**Known issue:** if the keyring has no matching entry, publishing fails with a `TypeError` about concatenating `None` and a string, without mentioning the keyring. If you see that error, check that the entry exists for this exact URL and username.
 
`HRIcore_v2_LUMC` and `default_values_lumc.yaml` hold LUMC-specific defaults. The [user guide](docs/source/user_guide.md) explains how to configure the FDP endpoint and credentials, and the [pipeline usage guide](docs/source/pipeline_usage.md) has more pipeline examples
## Documentation

The full guides are in [`docs/source/`](docs/source/):

- [`user_guide.md`](docs/source/user_guide.md): using meta2fdp
- [`pipeline_usage.md`](docs/source/pipeline_usage.md): configuring and running pipelines
- [`dev_guide.md`](docs/source/dev_guide.md): development setup, tests and the local test FDP
- [`extension_guide.md`](docs/source/extension_guide.md): adding connectors, extractors, transformers and FDP clients

Build them locally with `cd docs && sphinx-build -M html source build`, then open `docs/build/html/index.html`.

## Development

Development setup, running the tests, the local test FDP in Docker, and the Bash and PowerShell versions of each command are described in the [development guide](docs/source/dev_guide.md). In short:

```bash
uv sync
python -m pytest
```

Integration tests need a local FDP. Its Docker Compose setup is a git submodule, which is why the installation step clones with `--recurse-submodules` (or run `git submodule update --init` afterwards). Unit tests do not need Docker.

## Roadmap

Planned work includes semantic validation beyond schema checks, an updater that decides when to create, update or delete FDP records, and more connectors. See the [issues](https://github.com/LUMC-DCC/meta2fdp/issues) for details.

## Contributing

Please read [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md) first. Pull requests created with the help of an LLM must say so in the description.

## License

[Apache License 2.0](LICENSE). 
Maintained by Karolis Cremers, Linda Hendriks and Anna Niehues (LUMC).
