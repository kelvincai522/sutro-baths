"""Validate the local coast survey before processing the point cloud."""
from pathlib import Path
import json
import rasterio

def inspect(directory):
    directory = Path(directory)
    tree = directory / "ept"
    info = json.loads((tree / "ept.json").read_text())
    if info["dataType"] != "laszip" or str(info["srs"]["horizontal"]) != "3857":
        raise ValueError("Expected LAZ and horizontal EPSG 3857")
    for folder, ext in (("ept-hierarchy", ".json"), ("ept-data", ".laz")):
        first = tree / folder / ("0-0-0-0" + ext)
        if not first.is_file() or not first.stat().st_size:
            raise FileNotFoundError(first)
    for name, epsg in (("nearshore.tif", 26910), ("N38W123.tif", 4269)):
        with rasterio.open(directory / name) as dem:
            if not dem.crs or dem.crs.to_epsg() != epsg:
                raise ValueError(f"{name} requires EPSG {epsg}")
            print(name, dem.shape, dem.res, dem.bounds)
    print("Survey inputs present")

if __name__ == "__main__":
    inspect(Path(__file__).resolve().parent / "ground")
