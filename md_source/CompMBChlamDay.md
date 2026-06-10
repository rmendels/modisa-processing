# CompMBChlamday.py

## Description

CompMBChlamday calculates monthly composites for the MB  (modisgf) dataset, from the 1 day files
    for Chla.

## Usage

```bash
python CompMBChlamday.py dataDir workDir endYear endDoy startDoy
```

## Arguments

| Argument | Description |
|----------|-------------|
| `dataDir` | location of the 1day netcdf files. |
| `workDir` | location for intermediate files |
| `endYear` | year of the last day of the composite |
| `endDoy` | day of year of the last day of the composite |
| `startDoy` | day of year of the first day of the composite |

## Dependencies

```
chain.from_iterable, datetime.datetime, datetime.date, datetime.timedelta,
    glob.glob, netCDF4.Dataset,
    numpy.add, numpy.divide,  numpy.squeeze, , numpy.subtract,  numpy.zeros,
    numpy.ma.array,
    os.chdir,  os.system,
    roylib.isleap, roylib.makeNetcdfmDay, roylib.meanvar, roylib.send_to_servers,
    sys.argv
```
