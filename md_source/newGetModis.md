# getModisgf.py

## Description

getModisgf  queries the nasa ocean color server at http://oceandata.sci.gsfc.nasa.gov
    for files available (SST and Chla).  The exact query is of the form:

    http://oceandata.sci.gsfc.nasa.gov/search/file_search.cgi?subID=30&addurl=0&results_as_file=1

    It will return the latest roughly 600 files of the form
    A2015058005500.L2_LAC_OC.bz2
    A2015058005500.L2_LAC_SST.bz2

    That list of files is compared with the files at:
    /u00/modisgf/data/thisYear/hdf/

    and any file in the list but not in the directory will be downloaded.

## Usage

```bash
python getModisgf.py
```

## Dependencies

```
os.path.isfile, os.chdir, roylib.url_lines, roylib.get_hdfFile
```
