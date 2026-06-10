from __future__ import print_function
from __future__ import division
from future import standard_library
standard_library.install_aliases()
from builtins import str
from past.utils import old_div
from datetime import date, datetime, timedelta
from netCDF4 import Dataset, num2date, date2num
import numpy as np
import numpy.ma as ma
import os
import shutil
import subprocess
import time
import urllib.request, urllib.parse, urllib.error
import urllib.request, urllib.error, urllib.parse



def myReshape(dataArray):
    """
    Reshapes the input array into a column vector.

    Parameters:
    - dataArray (ndarray): The input array to be reshaped.

    Returns:
    - ndarray: The reshaped array as a column vector.
    """

    dataArray = dataArray.reshape(dataArray.size, 1)
    dataArray = np.asarray(dataArray, np.float32)
    return dataArray

# Get text URL as a list of lines.
# If fileName already exists, it will be overwritten.
# This succeeds or throws an Exception.
def url_lines(url):
    """
    Downloads a file from a given URL and returns a list of lines from the downloaded file.

    Args:
        url (str): The URL from which to download the file.

    Returns:
        list: A list of lines from the downloaded file.

    Raises:
        None

    Examples:
        >>> url = 'https://example.com/file.txt'
        >>> lines = url_lines(url)
        >>> print(lines)
        ['Line 1', 'Line 2', 'Line 3']
    """

    myList = []
    print(url)
    # wgetCmd = 'wget --no-check-certificate -O fileNames.txt ' + url
    no_tries = 1
    while no_tries < 25:
        # wgetCmd = '/usr/bin/wget --no-check-certificate --post-data="' + url + '" -O /home/cwatch/newPython/modisa/fileNames.txt https://oceandata.sci.gsfc.nasa.gov/api/file_search 2>&1 | tee -a /home/cwatch/wget.out'
        wgetCmd = "/usr/bin/wget -O /home/cwatch/newPython/modisa/fileNames.txt --no-check-certificate 'https://oceandata.sci.gsfc.nasa.gov/api/file_search?" + url + "'"
        print(wgetCmd)
        #os.system(wgetCmd)
        returnCode = subprocess.call(wgetCmd, shell = True)
        print('return code: ' + str(returnCode))
        #os.system(wgetCmd)
        file_size = os.path.getsize('/home/cwatch/newPython/modisa/fileNames.txt')
        print('search file size: ' + str(file_size))
        if (file_size > 0):
            break
        else:
            no_tries = no_tries + 1
            time.sleep(5)
    f = open('/home/cwatch/newPython/modisa/fileNames.txt', 'r')
    for line in f:
        myList.append(line.rstrip())
    f.close()
    print('myList: ' + str(myList[0:2]))
    return myList


def url_lines1(url):
    """
    Fetches a list of file names from a given URL.
    Args:
        url (str): The URL to fetch the file names from.
    Returns:
        list: A list of file names fetched from the URL.
    """
    # Rest of the code...
    
    myList = []
    print(url)
    # wgetCmd = 'wget --no-check-certificate -O fileNames.txt ' + url
    url_new = 'https://oceandata.sci.gsfc.nasa.gov/api/file_search?' +  url
    #url_new = "'" + url_new + "'"
    print(url_new)
    no_tries = 1
    while no_tries < 25:
        with urllib.request.urlopen(url_new) as response:
            flist = response.readlines()
        print('filelist length: ' + str(len(flist)))
        if (len(flist) > 0):
            break
        else:
            no_tries = no_tries + 1
            time.sleep(5)
    for line in flist:
        junk = line.decode('UTF-8')
        myList.append(junk.rstrip())
    return myList



def get_netcdfFile(fileName):
    """
    Downloads a NetCDF file from a specified URL using wget command.
    Args:
        fileName (str): The name of the file to be downloaded.
    Returns:
        None
    """

    baseURL='"https://oceandata.sci.gsfc.nasa.gov/ob/getfile/'
    wgetCommand = '/usr/bin/wget -4 --load-cookies ~/.urs_cookies --save-cookies ~/.urs_cookies --auth-no-challenge=on --keep-session-cookies --content-disposition --no-check-certificate '+ baseURL + fileName + '"'
    print(wgetCommand)
#    urllib.urlretrieve(baseURL+fileName,fileName)
    os.system(wgetCommand)

def safe_remove(fileName):
    """
    Removes the specified file safely.
    Args:
        fileName (str): The path of the file to be removed.
    Returns:
        bool: True if the file is successfully removed, False otherwise.
    """
    try:
        if os.path.isfile(fileName):
            os.remove(fileName)
            if os.name == "nt":
                time.sleep(1) # seconds
            return true
        else:
            return false
    except:
        return False

def send_to_servers(ncFile, dataDir, interval):
    """
    Sends the specified file to multiple servers using rsync.
    
    Args:
        ncFile (str): The name of the file to be sent.
        dataDir (str): The directory where the file is located.
        interval (str): The interval for the file transfer.
        
    Returns:
        None
    """

    intervalDay = interval + 'day'
    if (interval == '0'):
         remote_file =  dataDir + '/' + ncFile
    else:
         remote_file =  dataDir + intervalDay + '/' + ncFile
    myCmd = 'rsync -tvh ' + ncFile + ' cwatch@192.168.31.15:/u00/satellite' + remote_file
    print(myCmd)
    os.system(myCmd)
    #myCmd = 'rsync -tvh ' + ncFile + ' cwatch@192.168.31.27:/u00/satellite' + remote_file
    #print(myCmd)
    #os.system(myCmd)
    myCmd = 'rsync -tvh ' + ncFile + ' cwatch@161.55.17.28:/u00/satellite' + remote_file
    print(myCmd)
    os.system(myCmd)
    if ( (intervalDay == '1day') and (dataDir[1:3] == 'MB' )):
        # mvFile = '/ERDData1/modisa/data/modisgf/1day/' + ncFile
        mvFile = '/ERDData1/modisa/data/modisgf/1day/' + ncFile
        shutil.copyfile(ncFile, mvFile)
    if ( (intervalDay == '1day') and (dataDir[1:3] == 'MW' )):
        # mvFile = '/ERDData1/modisa/data/modiswc/1day/' + ncFile
        mvFile = '/ERDData1/modisa/data/modiswc/1day/' + ncFile
        shutil.copyfile(ncFile, mvFile)

def send_ncml_to_servers(ncmlFile, ncmlDir, dataDir):
    """
    Sends the specified ncmlFile to multiple servers.
    Parameters:
    - ncmlFile (str): The name of the ncml file to be sent.
    - ncmlDir (str): The directory where the ncml file is located.
    - dataDir (str): The directory where the data files are located.
    Returns:
    None
    """

    send_file =  ncmlDir + '/' + ncmlFile
    myCmd = 'rsync -tvh ' + send_file + ' cwatch@192.168.31.15:/u00/satellite' + dataDir + ncmlFile
    os.system(myCmd)
    myCmd = 'rsync -tvh ' + send_file + ' cwatch@192.168.31.27:/u00/satellite' + dataDir + ncmlFile
    os.system(myCmd)
    myCmd = 'rsync -tvh ' + send_file + ' cwatch@161.55.17.28:/u00/satellite' + dataDir + ncmlFile
    os.system(myCmd)


def retrieve_new_files(dataDir, param, myYear, doy, param_update_flag, lag):
    """
    Retrieve new files based on the given parameters.
    Args:
        dataDir (str): The directory where the files will be saved.
        param (str): The parameter type.
        myYear (str): The year.
        doy (str): The day of year.
        param_update_flag (list): A list of flags indicating whether the parameter needs to be updated.
        lag (int): The lag value.
    Returns:
        None
    """

    if(param == 'OC'):
        #modis_search_URL = 'search=A' + myYear + doy + '*L2_LAC_' + param + '.nc&dtype=L2&sensor=aqua&results_as_file=1'
        myDate = datetime(int(myYear), 1, 1) + timedelta(int(doy) - 1)
        myMonth = str(myDate.month).rjust(2, '0')
        myDay = str(myDate.day).rjust(2, '0')
        modis_search_URL = 'search=AQUA_MODIS.' + myYear + myMonth + myDay + '*L2.' + param + '.NRT.nc&dtype=L2&sensor=aqua&results_as_file=1'
        print(doy)
        print(lag)
        print(modis_search_URL)
        #fileList = url_lines(modis_search_URL)
        fileList = url_lines1(modis_search_URL)
        for fName in fileList:
            fileTest = os.path.isfile(dataDir + '/' + fName)
            if(not(fileTest)):
                param_update_flag[lag + 3] = True
                print(fName)
                get_netcdfFile(fName)
                time.sleep(20)
    else:
        myDate = datetime(int(myYear), 1, 1) + timedelta(int(doy) - 1)
        myMonth = str(myDate.month).rjust(2, '0')
        myDay = str(myDate.day).rjust(2, '0')
        modis_search_URL = 'search=AQUA_MODIS.' + myYear + myMonth + myDay + '*L2.' + param + '.NRT.nc&dtype=L2&sensor=aqua&results_as_file=1'
        print(doy)
        print(lag)
        print(modis_search_URL)
        #fileList = url_lines(modis_search_URL)
        fileList = url_lines1(modis_search_URL)
        for fName in fileList:
            fileTest = os.path.isfile(dataDir + '/' + fName)
            if(not(fileTest)):
                param_update_flag[lag + 3] = True
                print(fName)
                get_netcdfFile(fName)
                time.sleep(20)

def retrieve_new_files1(dataDir, param, myYear, doy, param_update_flag, lag):
    """
    Retrieve new files based on the given parameters.
    Args:
        dataDir (str): The directory where the files will be saved.
        param (str): The parameter type ('OC' or other).
        myYear (str): The year of the files.
        doy (str): The day of year of the files.
        param_update_flag (list): A list of flags indicating if the parameter needs to be updated.
        lag (int): The lag value.
    Returns:
        None
    """
    # Rest of the code...

    if(param == 'OC'):
        #modis_search_URL = 'search=A' + myYear + doy + '*L2_LAC_' + param + '.nc&dtype=L2&sensor=aqua&results_as_file=1'
        myDate = datetime(int(myYear), 1, 1) + timedelta(int(doy) - 1)
        myMonth = str(myDate.month).rjust(2, '0')
        myDay = str(myDate.day).rjust(2, '0')
        modis_search_URL = 'search=A' + myYear + doy + '*L2_LAC_' + param + '.nc&dtype=L2&sensor=aqua&results_as_file=1'
        print(doy)
        print(lag)
        print(modis_search_URL)
        print(doy)
        print(lag)
        print(modis_search_URL)
        #fileList = url_lines(modis_search_URL)
        fileList = url_lines1(modis_search_URL)
        fileList.sort()
        for fName in fileList:
            fileTest = os.path.isfile(dataDir + '/' + fName)
            if(not(fileTest)):
                param_update_flag[lag + 3] = True
                print(fName)
                get_netcdfFile(fName)
                time.sleep(20)
    else:
        myDate = datetime(int(myYear), 1, 1) + timedelta(int(doy) - 1)
        myMonth = str(myDate.month).rjust(2, '0')
        myDay = str(myDate.day).rjust(2, '0')
        modis_search_URL = 'search=AQUA_MODIS.' + myYear + myMonth + myDay + '*L2.' + param + '.NRT.nc&dtype=L2&sensor=aqua&results_as_file=1'
        print(doy)
        print(lag)
        print(modis_search_URL)
        #fileList = url_lines(modis_search_URL)
        fileList = url_lines1(modis_search_URL)
        fileList.sort()
        for fName in fileList:
            fileTest = os.path.isfile(dataDir + '/' + fName)
            if(not(fileTest)):
                param_update_flag[lag + 3] = True
                print(fName)
                get_netcdfFile(fName)
                time.sleep(20)

def isleap(year):
    """
    Check if a given year is a leap year.
    Parameters:
    - year (int): The year to be checked.
    Returns:
    - bool: True if the year is a leap year, False otherwise.
    """

    from datetime import date, datetime, timedelta

    try:
        date(year,2,29)
        return True
    except ValueError: return False

def meanVar(mean, num, obs):
    """
    Calculate the mean and update the count based on the given observations.
    Parameters:
    mean (numpy.ndarray): The current mean values.
    num (numpy.ndarray): The current count of observations.
    obs (numpy.ndarray): The new observations.
    Returns:
    tuple: A tuple containing the updated mean values and count of observations.
    """

    import numpy as np
    import numpy.ma as ma
    numShape=num.shape
    temp  = np.subtract(obs,mean,dtype=np.single)
    numAdd  = np.ones(numShape,dtype=np.int32)
    numAdd[obs.mask]=0
    num=np.add(num,numAdd,dtype=np.int32)
    tempNum=ma.array(num,mask= (num==0),dtype=np.int32)
    temp= np.divide(temp,tempNum.astype('float'),dtype=np.single)
    mean  = np.add(mean,temp.filled(0.),dtype=np.single)
    return (mean, num)

def mean_sumsq(mean, ss, num, obs):
    '''Cumulative Calculation of Mean and Sum of Squares

    `A blend of dales mean_sumsq() and Roys meanVar1.
    
    '''
    import numpy as np
    import numpy.ma as ma
    import sys

    if (not isinstance(mean, np.ma.MaskedArray)
        or not isinstance(ss, np.ma.MaskedArray)
        or not isinstance(obs, np.ma.MaskedArray)
       ):

        print('Input arguments mean, ss, and obs are not numpy masked arrays')
        print('Try converting mean, ss, and obs to masked arrays')
        print('before using them in the function, e.g. ma.array(arg)')
        print(' ')
        sys.exit(mean_sumsq.__doc__)

    numShape=num.shape
    temp = np.subtract(obs, mean.filled(0.), dtype=np.single)
    numAdd = np.ones(numShape, dtype=np.int32)
    numAdd[obs.mask] = 0
    num = np.add(num, numAdd, dtype=np.int32)
    tempNum = ma.array(num, mask=(num==0), dtype=np.int32)
    print('tempNum', tempNum.min(), tempNum.max())
    tNfloat = tempNum.astype('float')

    temp = ma.divide(temp, tNfloat, dtype=np.single)
    mean  = np.add(mean.filled(0.), temp.filled(0.), dtype=np.single)
    #mean = ma.masked_where(mean == 0., mean)

    num1 = np.copy(num)
    num2 = num1 - 1
    print('num2', num2.min(), num2.max())
    if np.any(num1 > 1):
        num1 = np.divide(num1, num2, where = (num1 > 1))

    print('num1', num1.min(), num1.max())
    print('num', num.min(), num.max())
    temp1 = ma.subtract(obs, mean, dtype=np.single)
    temp2 = np.multiply( temp1, temp1)
    print('ss parts', ss.filled(0.).max(), ma.multiply(num1, temp2).filled(0.).max())
    ss = ss.filled(0.) + ma.multiply(num1, temp2).filled(0.)

    mean = ma.masked_where(num == 0, mean)
    ss = ma.masked_where(num == 0, ss)
    vr = np.divide(ss, num)
    sdev = np.sqrt(vr)
    print('stDev', sdev.min(), sdev.max(), sdev.mean())
    #print(stdev.min(), stdev.max(), stdev.mean())
    return (mean, ss, num)


def makeNetcdf(mean, nobs, interval, outFile, filesUsed, workDir):
    """
    Generate a NetCDF file from input data.
    Args:
        mean (ndarray): The mean data.
        nobs (int): The number of observations.
        interval (int): The interval in days.
        outFile (str): The output file path.
        filesUsed (list): List of files used.
        workDir (str): The working directory.
    Returns:
        str: The path of the generated NetCDF file.
    """

    print(interval)
    os.chdir(workDir)
    now = datetime.now()
    now1 = date(now.year, now.month, now.day)
    nobs = ma.count(mean)
    noMiss = ma.count_masked(mean)
    percentCoverage = old_div(float(nobs),float(nobs + noMiss))
    # get netcdf file name and correct cdl file
    ncFile = outFile[:-3]
    dataset = outFile[0: 2]
    offset = ncFile.find('_', 10)
    param = ncFile[(offset + 1): len(ncFile)]
    time1 = outFile[2: 9]
    time2 = outFile[10: 17]
    ncFile = ncFile + '.nc'
    interval1 = str(interval)
    print(ncFile)
    print(dataset)
    print(param)
    print(interval1)
    # cdlFile = '/ERDData1/modisa/python/' + dataset + param + interval1 + 'Day.cdl'
    cdlFile = '/ERDData1/modisa/python/' + dataset + param + interval1 + 'Day.cdl'
    print(cdlFile)
    # os.system('/usr/bin/ncgen -o ' + ncFile + ' ' + cdlFile)
    os.system('/usr/bin/ncgen -o ' + ncFile + ' ' + cdlFile)
    # shutil.copyfile(cdlFile, ncFile)
    ncPointer = Dataset(ncFile, 'a')
    mytime = ncPointer.variables['time']
    ncPointer.files = filesUsed
    ncPointer.date_created = str(now1)
    ncPointer.date_issued = str(now1)
    paramName = dataset + param
    myparam = ncPointer.variables[paramName]
    tempName = myparam.long_name
    composite = '(' + interval1 + ' Day Composite)'
    tempName = tempName.replace('(3 Day Composite)', composite)
    myparam.long_name = tempName
    myparam.numberOfObservations = nobs
    myparam.percentCoverage = percentCoverage
    myparam[0, 0, :, :] = mean[:, :]
    myparam.actual_range = np.array(([mean.min(), mean.max()]))
    startTimeYear = int(time1[0: 4])
    startTimeDoy = int(time1[4: 7])
    startDate = datetime(startTimeYear, 1, 1, 0) + timedelta(startTimeDoy - 1)
    if(interval1 == "1"):
        centerDate = startDate + timedelta(hours=12)
    elif(interval1 == "3"):
        centerDate = startDate + timedelta(hours=36)
    elif(interval1 == "5"):
        centerDate = startDate + timedelta(hours=60)
    elif(interval1 == "8"):
        centerDate = startDate + timedelta(days=4)
    elif(interval1 == "14"):
        centerDate = startDate + timedelta(days=7)

    udtime = date2num(centerDate, units = 'seconds since 1970-01-01')
    mytime[0] = udtime
    mytime.actual_range = np.array(([udtime, udtime]))
    ncPointer.close()
    return(ncFile)

def makeNetcdfmDay(mean, nobs, interval, outFile, filesUsed, workDir):
    """
    Generate a NetCDF file with daily data.
    Args:
        mean (ndarray): Array of mean values.
        nobs (int): Number of observations.
        interval (float): Time interval.
        outFile (str): Output file path.
        filesUsed (list): List of files used.
        workDir (str): Working directory.
    Returns:
        str: Path of the generated NetCDF file.
    """

    
    os.chdir(workDir)
    now = datetime.now()
    now1 = date(now.year, now.month, now.day)
    nobs = ma.count(mean)
    noMiss = ma.count_masked(mean)
    percentCoverage = old_div(float(nobs),float(nobs + noMiss))
    # get netcdf file name and correct cdl file
    ncFile = outFile[:-3]
    dataset = outFile[0: 2]
    offset = ncFile.find('_', 10)
    param = ncFile[(offset + 1): len(ncFile)]
    time1 = outFile[2: 9]
    time2 = outFile[10: 17]
    ncFile = ncFile + '.nc'
    print(ncFile)
    # cdlFile = '/ERDData1/modisa/python/' + dataset + param + 'mDay.cdl'
    cdlFile = '/ERDData1/modisa/python/' + dataset + param + 'mDay.cdl'
    print(cdlFile)
    os.system('/usr/bin/ncgen -o ' + ncFile + ' ' + cdlFile)
    # shutil.copyfile(cdlFile, ncFile)
    ncPointer = Dataset(ncFile, 'a')
    mytime = ncPointer.variables['time']
    ncPointer.files = filesUsed
    ncPointer.date_created = str(now1)
    ncPointer.date_issued = str(now1)
    paramName = dataset + param
    myparam = ncPointer.variables[paramName]
    myparam.numberOfObservations = nobs
    myparam.percentCoverage = percentCoverage
    myparam[0, 0, :, :] = mean[:, :]
    myparam.actual_range = np.array(([mean.min(), mean.max()]))
    startTimeYear = int(time1[0: 4])
    startTimeDoy = int(time1[4: 7])
    startDate = datetime(startTimeYear, 1, 1, 0) + timedelta(startTimeDoy - 1)
    endTimeYear = int(time2[0: 4])
    endTimeDoy = int(time2[4: 7])
    endDate = datetime(endTimeYear, 1, 1, 0) + timedelta(endTimeDoy - 1)
    centerDoy = old_div((startTimeDoy + endTimeDoy),2.)
    centerDate = datetime(startTimeYear, 1, 1, 0) + timedelta(centerDoy - 1)
    print(centerDate)
    udtime = date2num(centerDate, units = 'seconds since 1970-01-01')
    if ((endTimeDoy - startTimeDoy + 1) ==31):
        udtime  = udtime + 43200
    print(udtime)
    mytime[0] = udtime
    mytime.actual_range = np.array(([udtime, udtime]))
    ncPointer.close()
    return(ncFile)

def grd2netcdf(grdFile, filesUsed, fType):
    """
    Convert a GRD file to a NetCDF file.
    Args:
        grdFile (str): Path to the GRD file.
        filesUsed (str): Files used in the conversion process.
        fType (str): Type of file ('MW' or other).
    Returns:
        str: Path to the generated NetCDF file.
    Raises:
        None
    """

    now = datetime.now()
    now1 = date(now.year, now.month, now.day)
    grdPointer = Dataset(grdFile)
    if(fType == 'MW'):
        x = grdPointer.variables['lon'][:]
        y = grdPointer.variables['lat'][:]
        z = grdPointer.variables['z'][:,:]
    else:
        x = grdPointer.variables['x'][:]
        y = grdPointer.variables['y'][:]
        z = grdPointer.variables['z'][:,:]
    grdPointer.close()
    nobs = ma.count(z)
    noMiss = ma.count_masked(z)
    percentCoverage = old_div(float(nobs),float(nobs + noMiss))
    # get netcdf file name and correct cdl file
    ncFile = grdFile[:-4]
    dataset = grdFile[0: 2]
    offset = ncFile.find('_', 10)
    param = ncFile[(offset + 1): len(ncFile)]
    time1 = grdFile[2: 9]
    time2 = grdFile[10: 17]
    interval  = str(int(time2) - int(time1) + 1)
    ncFile = ncFile + '.nc'
    print(ncFile)
    # cdlFile = '/ERDData1/modisa/python/' + dataset + param + interval + 'Day.cdl'
    cdlFile = '/ERDData1/modisa/python/' + dataset + param + interval + 'Day.cdl'
    print(cdlFile)
    os.system('/usr/bin/ncgen -o ' + ncFile + ' ' + cdlFile)
    # shutil.copyfile(cdlFile, ncFile)
    ncPointer = Dataset(ncFile, 'a')
    lat = ncPointer.variables['lat']
    lon = ncPointer.variables['lon']
    mytime = ncPointer.variables['time']
    ncPointer.files = filesUsed
    ncPointer.date_created = str(now1)
    ncPointer.date_issued = str(now1)
    paramName = dataset + param
    myparam = ncPointer.variables[paramName]
    lat[:] = y[:]
    lon[:] = x[:]
    myparam[0, 0, :, :] = z[:, :]
    myparam.numberOfObservations = nobs
    myparam.percentCoverage = percentCoverage
    myparam.actual_range = np.array(([z.min(), z.max()]))
    startTimeYear = int(time1[0: 4])
    startTimeDoy = int(time1[4: 7])
    startDate = datetime(startTimeYear, 1, 1, 0) + timedelta(startTimeDoy - 1)
    if(interval == "1"):
        centerDate = startDate + timedelta(hours=12)
    elif(interval == "3"):
        centerDate = startDate + timedelta(hours=36)
    elif(interval == "5"):
        centerDate = startDate + timedelta(hours=60)
    elif(interval == "8"):
        centerDate = startDate + timedelta(days=4)
    elif(interval == "14"):
        centerDate = startDate + timedelta(days=7)

    udtime = date2num(centerDate, units = 'seconds since 1970-01-01')
    mytime[0] = udtime
    mytime.actual_range = np.array(([udtime, udtime]))
    ncPointer.close()
    return(ncFile)

def grd2netcdf1(grdFile, fileOut, filesUsed, my_mask, fType):
    """
    Convert a grid file to a netCDF file.
    Parameters:
    - grdFile (xarray.Dataset): The input grid file.
    - fileOut (str): The output netCDF file path.
    - filesUsed (str): The files used in the process.
    - my_mask (numpy.ndarray): The land mask.
    - fType (str): The file type.
    Returns:
    - str: The path of the generated netCDF file.
    """

    from datetime import datetime, timedelta
    from netCDF4 import Dataset
    import xarray as xr
    now = datetime.now()
    now1 = date(now.year, now.month, now.day)
    if(fType == 'MW'):
        x = grdFile.lon.values
        y = grdFile.lat.values
        z = grdFile.values
    else:
        x = grdFile.x.values
        y = grdFile.y.values
        z = grdFile.values

    #set areas in land mask not land to NaN
    z[my_mask != 1] = np.NAN
    # convert z to ma.array with NaNs masked
    z = ma.array(z,  mask = np.isnan(z), fill_value = -9999999.0)
    nobs = ma.count(z)
    noMiss = ma.count_masked(z)
    percentCoverage = old_div(float(nobs),float(nobs + noMiss))
    # get netcdf file name and correct cdl file
    ncFile = fileOut[:-4]
    dataset = fileOut[0: 2]
    offset = ncFile.find('_', 10)
    param = ncFile[(offset + 1): len(ncFile)]
    time1 = fileOut[2: 9]
    time2 = fileOut[10: 17]
    interval  = str(int(time2) - int(time1) + 1)
    ncFile = ncFile +  '.nc'
    print(ncFile)
    # cdlFile = '/ERDData1/modisa/python/' + dataset + param + interval + 'Day.cdl'
    cdlFile = '/ERDData1/modisa/python/' + dataset + param + interval + 'Day.cdl'
    print(cdlFile)
    os.system('/usr/bin/ncgen -o ' + ncFile + ' ' + cdlFile)
    # shutil.copyfile(cdlFile, ncFile)
    ncPointer = Dataset(ncFile, 'a')
    lat = ncPointer.variables['lat']
    lon = ncPointer.variables['lon']
    mytime = ncPointer.variables['time']
    ncPointer.files = filesUsed
    ncPointer.date_created = str(now1)
    ncPointer.date_issued = str(now1)
    paramName = dataset + param
    myparam = ncPointer.variables[paramName]
    lat[:] = y[:]
    lon[:] = x[:]
    myparam[0, 0, :, :] = z[:, :]
    myparam.numberOfObservations = nobs
    myparam.percentCoverage = percentCoverage
    myparam.actual_range = np.array(([z.min(), z.max()]))
    startTimeYear = int(time1[0: 4])
    startTimeDoy = int(time1[4: 7])
    startDate = datetime(startTimeYear, 1, 1, 0) + timedelta(startTimeDoy - 1)
    if(interval == "1"):
        centerDate = startDate + timedelta(hours=12)
    elif(interval == "3"):
        centerDate = startDate + timedelta(hours=36)
    elif(interval == "5"):
        centerDate = startDate + timedelta(hours=60)
    elif(interval == "8"):
        centerDate = startDate + timedelta(days=4)
    elif(interval == "14"):
        centerDate = startDate + timedelta(days=7)

    udtime = date2num(centerDate, units = 'seconds since 1970-01-01')
    mytime[0] = udtime
    mytime.actual_range = np.array(([udtime, udtime]))
    ncPointer.close()
    return(ncFile)


def update_modis_1day(now, basedataDir, param, param_update_flag):
    """
    Update MODIS 1-day data based on the given parameters.
    Args:
        now (datetime): The current date and time.
        basedataDir (str): The base data directory.
        param (str): The parameter to update ('SST' or 'Chla').
        param_update_flag (list): A list of flags indicating whether to update the parameter for each lag.
    Returns:
        None
    """

    for lag in list(range(-3, 0)):
        if(param_update_flag[lag + 3]):
            myDate1 = now + timedelta(days=lag)
            myYear = str(myDate1.year)
            myMon = str(myDate1.month)
            myMon = myMon.rjust(2, '0')
            doy = myDate1.strftime("%j").zfill(3)
            dataDir = basedataDir + myYear + myMon
            if(param == 'SST'):
                # myCmd = '/home/cwatch/anaconda3/bin/python /home/cwatch/newPython/modisa/makeSST1daynewMW.py  /ERDData1/modisa/data/netcdf/ /ERDData1/modisa/work/ ' + myYear + ' ' + doy
                myCmd = '/home/cwatch/mambaforge/bin/python /home/cwatch/newPython/modisa/makeSST1daynewMW.py  /ERDData1/modisa/data/netcdf/ /ERDData1/modisa/work/ ' + myYear + ' ' + doy
                os.system(myCmd)
                # myCmd = '/home/cwatch/anaconda3/bin/python /home/cwatch/newPython/modisa/makeSST1daynewMB.py  /ERDData1/modisa/data/netcdf/ /ERDData1/modisa/work1/ ' + myYear + ' ' + doy
                myCmd = '/home/cwatch/mambaforge/bin/python /home/cwatch/newPython/modisa/makeSST1daynewMB.py  /ERDData1/modisa/data/netcdf/ /ERDData1/modisa/work1/ ' + myYear + ' ' + doy
                os.system(myCmd)
            else:
                # myCmd = '/home/cwatch/anaconda3/bin/python /home/cwatch/newPython/modisa/makeChla1daynewMW.py /ERDData1/modisa/data/netcdf/ /ERDData1/modisa/work/ ' + myYear + ' ' + doy
                myCmd = '/home/cwatch/mambaforge/bin/python /home/cwatch/newPython/modisa/makeChla1daynewMW.py /ERDData1/modisa/data/netcdf/ /ERDData1/modisa/work/ ' + myYear + ' ' + doy
                os.system(myCmd)
                # myCmd = '/home/cwatch/anaconda3/bin/python /home/cwatch/newPython/modisa/makeChla1daynewMB.py  /ERDData1/modisa/data/netcdf/ /ERDData1/modisa/work1/ ' + myYear + ' ' + doy
                myCmd = '/home/cwatch/mambaforge/bin/python /home/cwatch/newPython/modisa/makeChla1daynewMB.py  /ERDData1/modisa/data/netcdf/ /ERDData1/modisa/work1/ ' + myYear + ' ' + doy
                os.system(myCmd)

def update_modis_composite(now, basedataDir, param, param_update_flag, composite):
    """
    Update the MODIS composite for a given date and parameter.
    Parameters:
    - now (datetime): The current date.
    - basedataDir (str): The base data directory.
    - param (str): The parameter to update (SST or Chla).
    - param_update_flag (list): The parameter update flag.
    - composite (str): The composite type.
    Returns:
    None
    """

    for lag in list(range(-3, 0)):
        myDate1 = now + timedelta(days=lag)
        myYear = str(myDate1.year)
        myMon = str(myDate1.month)
        myMon = myMon.rjust(2, '0')
        doy = myDate1.strftime("%j").zfill(3)
        dataDir = basedataDir + myYear + myMon
        temp = param_update_flag[0: (lag + 4)]
        if(sum(temp) > 0):
            if(param == 'SST'):
                # myCmd = '/home/cwatch/anaconda3/bin/python /home/cwatch/newPython/modisa/CompMBSST.py /ERDData1/modisa/data/modisgf/1day/ /ERDData1/modisa/work1/ ' + myYear + ' ' + doy + ' ' + composite
                myCmd = '/home/cwatch/anaconda3/bin/python /home/cwatch/newPython/modisa/CompMBSST.py /ERDData1/modisa/data/modisgf/1day/ /ERDData1/modisa/work1/ ' + myYear + ' ' + doy + ' ' + composite
                os.system(myCmd)
                # myCmd = '/home/cwatch/anaconda3/bin/python /home/cwatch/newPython/modisa/CompMWSST.py /ERDData1/modisa/data/modiswc/1day/ /ERDData1/modisa/work/ ' + myYear + ' ' + doy + ' ' + composite
                myCmd = '/home/cwatch/anaconda3/bin/python /home/cwatch/newPython/modisa/CompMWSST.py /ERDData1/modisa/data/modiswc/1day/ /ERDData1/modisa/work/ ' + myYear + ' ' + doy + ' ' + composite
                os.system(myCmd)
            else:
                # myCmd = '/home/cwatch/anaconda3/bin/python /home/cwatch/newPython/modisa/CompMBChla.py /ERDData1/modisa/data/modisgf/1day/ /ERDData1/modisa/work1/ ' + myYear + ' ' + doy + ' ' + composite
                myCmd = '/home/cwatch/anaconda3/bin/python /home/cwatch/newPython/modisa/CompMBChla.py /ERDData1/modisa/data/modisgf/1day/ /ERDData1/modisa/work1/ ' + myYear + ' ' + doy + ' ' + composite
                os.system(myCmd)
                # myCmd = '/home/cwatch/anaconda3/bin/python /home/cwatch/newPython/modisa/CompMWChla.py /ERDData1/modisa/data/modiswc/1day/ /ERDData1/modisa/work/ ' + myYear + ' ' + doy + ' ' + composite
                myCmd = '/home/cwatch/anaconda3/bin/python /home/cwatch/newPython/modisa/CompMWChla.py /ERDData1/modisa/data/modiswc/1day/ /ERDData1/modisa/work/ ' + myYear + ' ' + doy + ' ' + composite
                os.system(myCmd)

