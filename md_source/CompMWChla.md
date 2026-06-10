# CompMWChla.py

## Description

CompMWChla calculates multiday composites for the MW  (modiswc) dataset, from the 1 day files
    for Chla,  k490, par0, cflh.

## Usage

```bash
python CompMWChla.py dataDir workDir endYear endDoy interval
```

## Arguments

| Argument | Description |
|----------|-------------|
| `dataDir` | location of the 1day netcdf files. |
| `workDir` | location for intermediate filesh |
| `endYear` | year of the last day of the composite |
| `endDoy` | day of year of the last day of the composite |
| `interval` | how many days to include in the composite  (3, 5, 8, or 14) |

## Dependencies

```
chain.from_iterable, datetime.datetime, datetime.date, datetime.timedelta,
    glob.glob, netCDF4.Dataset,
    numpy.add, numpy.divide,  numpy.squeeze, , numpy.subtract,  numpy.zeros,
    numpy.ma.array,
    os.chdir,  os.system,
    roy.lib.isleap, roylib.makeNetcdf, roylib.meanvar, roylib.send_to_servers,
    sys.argv
```
