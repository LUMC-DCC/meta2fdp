"""Base class for SQL connector configurations."""

from typing import Dict, Any
from pydantic import ConfigDict, Field
from meta2fdp.config.base import BaseConfig
from meta2fdp.secrets.environmentprovider import EnvSecretsProvider
from meta2fdp.secrets.keyringprovider import KeyringSecretsProvider


class SQLConnectorConfig(BaseConfig):
    """To be implemented.
    Configuration class for SQL connectors in meta2fdp. This class defines the parameters required to configure a SQL connector, including the connector name and any additional parameters needed for the specific connector implementation. The validate_config method can be used to ensure that the provided configuration parameters are valid for the specified connector, while the public_dict method can be used to return a dictionary of the configuration parameters that are safe to expose publicly (e.g., for logging or error messages). The parse_yaml method can be overridden by subclasses if they require custom parsing logic for their configuration parameters."""

    name: str
    config_type: str = "connector"
    connector_name: str
    connector_type: str
    model_config = ConfigDict(arbitrary_types_allowed=True)
    environmentprovider: EnvSecretsProvider = Field(default_factory=EnvSecretsProvider)
    keyringprovider: KeyringSecretsProvider = Field(
        default_factory=KeyringSecretsProvider
    )
    tds_version: str = "7.4"  # default tds version for mssql
    catalog_id: str = "catalog"  # default catalog table name
    dataset_id: str = "dataset"  # default dataset table name

    def public_dict(self) -> Dict[str, Any]:
        """Return a dictionary of the configuration parameters that are safe to expose publicly (e.g., for logging or error messages). Must be implemented by subclasses."""
        return {
            "name": self.name,
            "config_type": self.config_type,
            "connector_name": self.connector_name,
            "connector_type": self.connector_type,
        }

    def validate_config(self) -> bool:
        type(self).model_validate(self.model_dump())
        return True
