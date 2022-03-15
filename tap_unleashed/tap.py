"""hotglue tap class."""

from typing import List

from singer_sdk import Tap, Stream
from singer_sdk import typing as th  # JSON schema typing helpers

# TODO: Import your custom stream types here:
from tap_unleashed.streams import (
    hotglueStream,
    ProductsStream,
    SalesOrdersStream,
    SuppliersStream,
    StockOnHandStream,
    PurchaseOrdersStream,
)

# TODO: Compile a list of custom stream types here
#       OR rewrite discover_streams() below with your custom logic.
STREAM_TYPES = [ProductsStream, SalesOrdersStream, SuppliersStream, StockOnHandStream, PurchaseOrdersStream]


class Taphotglue(Tap):
    """hotglue tap class."""

    name = "tap-unleashed"

    # TODO: Update this section with the actual config values you expect:
    config_jsonschema = th.PropertiesList(
        th.Property(
            "start_date",
            th.DateTimeType,
            description="The earliest record date to sync",
        )
    ).to_dict()

    def discover_streams(self) -> List[Stream]:
        """Return a list of discovered streams."""
        return [stream_class(tap=self) for stream_class in STREAM_TYPES]


if __name__ == "__main__":
    Taphotglue.cli()
