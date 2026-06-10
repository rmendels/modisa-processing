# makeChla1daynewMW.py

## Description

makeChla1daynewMW for modiswc  (MW datasets) combines swaths from the relevant netcdf
    files in dataDir based on year and doy.  
    The Chla related data are read from the L2 netcdf4 files, and then written in binary format to a file
    to be processed by the GMT command nearneighbor.

    The resulting .grd file is masked using /u00/chump/chump_apply_mask
    .grd files are converted to CF netcdf using roylib.grd2netcdf, and
    sent to the servers using roylib.send_to_servers

    Files are created for chla, k490, par0, and cflh.

## Usage

```bash
python makeChla1daynewMW.py  dataDir workDir year doy
```

## Arguments

| Argument | Description |
|----------|-------------|
| `dataDir` | Location of datasets to be processed |
| `workDir` | Directory for writing temporary files |
| `year` | year of data to be processed |
| `doy` | day of year of data to be processed |

## Dependencies

```
chain.from_iterable, datetime.datetime, datetime.date, datetime.timedelta,
    glob.glob, netCDF4.Dataset,
    numpy.add, numpy.divide,  numpy.hstack
    numpy.nanmax, numpy.nanmin,
    numpy.squeeze, , numpy.subtract,  numpy.zeros,
    numpy.ma.array,
    os.chdir,  os.system, pygmt.nearneighbor, re.search,
    roylib.grd2netcdf1, roy.lib.isleap, roylib.makeNetcdf, roylib.meanvar,
     roylib.myReshape, roylib.send_to_servers,
    shutil.copyfile, sys.argv
```
