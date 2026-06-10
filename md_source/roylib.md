# roylib

Utility library used by the MODIS processing scripts.

## Functions

### `myReshape(dataArray)`

Reshapes the input array into a column vector.

**Arguments**

| Argument | Type | Description |
|----------|------|-------------|
| `dataArray` | ndarray | The input array to be reshaped. |

**Returns**

- ndarray: The reshaped array as a column vector.

### `url_lines(url)`

Downloads a file from a given URL and returns a list of lines from the downloaded file.

**Arguments**

| Argument | Type | Description |
|----------|------|-------------|
| `url` | str | The URL from which to download the file. |

**Returns**

list: A list of lines from the downloaded file.

**Examples**

```python
>>> url = 'https://example.com/file.txt'
>>> lines = url_lines(url)
>>> print(lines)
['Line 1', 'Line 2', 'Line 3']
```

### `url_lines1(url)`

Fetches a list of file names from a given URL.

**Arguments**

| Argument | Type | Description |
|----------|------|-------------|
| `url` | str | The URL to fetch the file names from. |

**Returns**

list: A list of file names fetched from the URL.

### `get_netcdfFile(fileName)`

Downloads a NetCDF file from a specified URL using wget command.

**Arguments**

| Argument | Type | Description |
|----------|------|-------------|
| `fileName` | str | The name of the file to be downloaded. |

**Returns**

None

### `safe_remove(fileName)`

Removes the specified file safely.

**Arguments**

| Argument | Type | Description |
|----------|------|-------------|
| `fileName` | str | The path of the file to be removed. |

**Returns**

bool: True if the file is successfully removed, False otherwise.

### `send_to_servers(ncFile, dataDir, interval)`

Sends the specified file to multiple servers using rsync.

**Arguments**

| Argument | Type | Description |
|----------|------|-------------|
| `ncFile` | str | The name of the file to be sent. |
| `dataDir` | str | The directory where the file is located. |
| `interval` | str | The interval for the file transfer. |

**Returns**

None

### `send_ncml_to_servers(ncmlFile, ncmlDir, dataDir)`

Sends the specified ncmlFile to multiple servers.

**Arguments**

| Argument | Type | Description |
|----------|------|-------------|
| `ncmlFile` | str | The name of the ncml file to be sent. |
| `ncmlDir` | str | The directory where the ncml file is located. |
| `dataDir` | str | The directory where the data files are located. |

**Returns**

None

### `retrieve_new_files(dataDir, param, myYear, doy, param_update_flag, lag)`

Retrieve new files based on the given parameters.

**Arguments**

| Argument | Type | Description |
|----------|------|-------------|
| `dataDir` | str | The directory where the files will be saved. |
| `param` | str | The parameter type. |
| `myYear` | str | The year. |
| `doy` | str | The day of year. |
| `param_update_flag` | list | A list of flags indicating whether the parameter needs to be updated. |
| `lag` | int | The lag value. |

**Returns**

None

### `retrieve_new_files1(dataDir, param, myYear, doy, param_update_flag, lag)`

Retrieve new files based on the given parameters.

**Arguments**

| Argument | Type | Description |
|----------|------|-------------|
| `dataDir` | str | The directory where the files will be saved. |
| `param` | str | The parameter type ('OC' or other). |
| `myYear` | str | The year of the files. |
| `doy` | str | The day of year of the files. |
| `param_update_flag` | list | A list of flags indicating if the parameter needs to be updated. |
| `lag` | int | The lag value. |

**Returns**

None

### `isleap(year)`

Check if a given year is a leap year.

**Arguments**

| Argument | Type | Description |
|----------|------|-------------|
| `year` | int | The year to be checked. |

**Returns**

- bool: True if the year is a leap year, False otherwise.

### `meanVar(mean, num, obs)`

Calculate the mean and update the count based on the given observations.

**Arguments**

| Argument | Type | Description |
|----------|------|-------------|
| `mean` | numpy.ndarray | The current mean values. |
| `num` | numpy.ndarray | The current count of observations. |
| `obs` | numpy.ndarray | The new observations. |

**Returns**

tuple: A tuple containing the updated mean values and count of observations.

### `mean_sumsq(mean, ss, num, obs)`

Cumulative Calculation of Mean and Sum of Squares

`A blend of dales mean_sumsq() and Roys meanVar1.

### `makeNetcdf(mean, nobs, interval, outFile, filesUsed, workDir)`

Generate a NetCDF file from input data.

**Arguments**

| Argument | Type | Description |
|----------|------|-------------|
| `mean` | ndarray | The mean data. |
| `nobs` | int | The number of observations. |
| `interval` | int | The interval in days. |
| `outFile` | str | The output file path. |
| `filesUsed` | list | List of files used. |
| `workDir` | str | The working directory. |

**Returns**

str: The path of the generated NetCDF file.

### `makeNetcdfmDay(mean, nobs, interval, outFile, filesUsed, workDir)`

Generate a NetCDF file with daily data.

**Arguments**

| Argument | Type | Description |
|----------|------|-------------|
| `mean` | ndarray | Array of mean values. |
| `nobs` | int | Number of observations. |
| `interval` | float | Time interval. |
| `outFile` | str | Output file path. |
| `filesUsed` | list | List of files used. |
| `workDir` | str | Working directory. |

**Returns**

str: Path of the generated NetCDF file.

### `grd2netcdf(grdFile, filesUsed, fType)`

Convert a GRD file to a NetCDF file.

**Arguments**

| Argument | Type | Description |
|----------|------|-------------|
| `grdFile` | str | Path to the GRD file. |
| `filesUsed` | str | Files used in the conversion process. |
| `fType` | str | Type of file ('MW' or other). |

**Returns**

str: Path to the generated NetCDF file.

### `grd2netcdf1(grdFile, fileOut, filesUsed, my_mask, fType)`

Convert a grid file to a netCDF file.

**Arguments**

| Argument | Type | Description |
|----------|------|-------------|
| `grdFile` | xarray.Dataset | The input grid file. |
| `fileOut` | str | The output netCDF file path. |
| `filesUsed` | str | The files used in the process. |
| `my_mask` | numpy.ndarray | The land mask. |
| `fType` | str | The file type. |

**Returns**

- str: The path of the generated netCDF file.

### `update_modis_1day(now, basedataDir, param, param_update_flag)`

Update MODIS 1-day data based on the given parameters.

**Arguments**

| Argument | Type | Description |
|----------|------|-------------|
| `now` | datetime | The current date and time. |
| `basedataDir` | str | The base data directory. |
| `param` | str | The parameter to update ('SST' or 'Chla'). |
| `param_update_flag` | list | A list of flags indicating whether to update the parameter for each lag. |

**Returns**

None

### `update_modis_composite(now, basedataDir, param, param_update_flag, composite)`

Update the MODIS composite for a given date and parameter.

**Arguments**

| Argument | Type | Description |
|----------|------|-------------|
| `now` | datetime | The current date. |
| `basedataDir` | str | The base data directory. |
| `param` | str | The parameter to update (SST or Chla). |
| `param_update_flag` | list | The parameter update flag. |
| `composite` | str | The composite type. |

**Returns**

None
