# CompMWSSTmday.py

## Description

CompMWSSTmday calculates monthly composites for the MW  (modiswc) dataset, from the 1 day files
    for SST.

## Usage

```bash
python CompMWSSTmday.py dataDir workDir endYear endDoy interval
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
sys.arg, os.system, os.chdir, glob.glob, chain.from_iterable,
   datetime.datetime, datetime.date, datetime.timedelta,
   numpy.zeros, numpy.squeeze, numpy.add, numpy.subtract, numpy.divide, numpy.ma.array,
   netCDF4.Dataset, makeNetcdf.makeNetcdf
```
