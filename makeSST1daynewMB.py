"""Documentation for makeSST1daynewMB.py.

Program Call and Arguments:
    python makeSST1daynewMB.py  dataDir workDir year doy
    dataDir:  Location of datasets to be processed
    workDir: Directory for writing temporary files
    year: year of data to be processed
    doy:  day of year of data to be processed

Program Description:
    makeSST1daynewMB for modisgf  (MB datasets) combines swaths from the relevant netcdf
    files in dataDir based on year and doy.  The files span a two day
    period, doy and doy+1, but for different hours.

    The Chla data are read from the L2 netcdf4 files, and then written in binary format to a file
    to be processed by the GMT command xyz2grd.

    The resulting .grd file is masked using /u00/chump/chump_apply_mask
    .grd files are converted to CF netcdf using roylib.grd2netcdf, and
    sent to the servers using roylib.send_to_servers

Depends:
    chain.from_iterable, datetime.datetime, datetime.date, datetime.timedelta,
    glob.glob, netCDF4.Dataset,
    numpy.add, numpy.divide,  numpy.hstack
    numpy.nanmax, numpy.nanmin,
    numpy.squeeze, , numpy.subtract,  numpy.zeros,
    numpy.ma.array,
    os.chdir,  os.system, re.search,
    roylib.grd2netcdf1, roy.lib.isleap, roylib.makeNetcdf, roylib.meanvar,
    roylib.myReshape, roylib.send_to_servers,
    shutil.copyfile, sys.argv
"""
from __future__ import print_function
from builtins import str
if __name__ == "__main__":
    from datetime import datetime, timedelta
    import glob
    from itertools import chain
    from netCDF4 import Dataset
    import numpy as np
    import numpy.ma as ma
    import pygmt
    import os
    import re
    import shutil
    import sys
    sys.path.append('/home/cwatch/pythonLibs')
    from roylib import *

    # set the range to eliminate values outside this range
    latmax = 65.
    latmin = -45.
    lonmax = 320.
    lonmin = 120.

    outFile = 'modisgfSSTtemp'

    # set data directory
    datadirBase = sys.argv[1]
    # set work directory
    workdir = sys.argv[2]
    # get the year and doy from the command line
    year = sys.argv[3]
    doy = sys.argv[4]
    print(year)
    print(doy)

    # get the next doy to combine with, zero pad if needed
    myDate = datetime(int(year), 1, 1) + timedelta(int(doy) - 1)
    myMon = str(myDate.month)
    myMon = myMon.rjust(2, '0')
    myDay = str(myDate.day).rjust(2, '0')
    datadir = datadirBase + year + myMon + '/'
    myDate1 = myDate + timedelta(days=1)
    year1 = str(myDate1.year)
    doy1 = myDate1.strftime("%j").zfill(3)
    myMon1 = str(myDate1.month)
    myMon1 = myMon1.rjust(2, '0')
    myDay1 = str(myDate1.day).rjust(2, '0')
    print(myDate)
    print(myDate1)
    print(year1)
    print(myMon1)
    datadir1 = datadirBase + year1 + myMon1 + '/'
    mask_root = Dataset('/u00/ref/landmasks/LM_120_320_0.025_-45_65_0.025_gridline.grd')
    my_mask = mask_root.variables['z'][:, :]
    mask_root.close()


    # now move to the data directory
    os.chdir(datadir)

    # set up the string for the file search in the data directory
    myString = 'AQUA_MODIS.' + year + myMon + myDay + '*.L2.SST.NRT.nc'
    print(myString)

    # get list of files in the data directory that match with full path
    fileList = glob.glob(myString)
    # print(fileList)
    fileList.sort()
    # now move to the work directory
    os.chdir(workdir)
    os.system('rm -f AQUA_MODIS.*L2.SST*')
    os.system('rm -f MB20*')
    # loop through files that match doy
    temp_data = None
    filesUsed = ""
    for fName in fileList:
        fileName = fName
        datetime = re.search('AQUA_MODIS.(.+?).L2.SST.NRT.nc', fileName)
        hodstr = datetime.group(1)[9:11]
        hod = int(hodstr)
        if (hod > 10):
            print(hod)
            print(fileName)
            # cp file from work directory to
            shutil.copyfile(datadir + fName, workdir + fName)
            try:
                rootgrp = Dataset(fileName, 'r')
            except IOError:
                print("bad file " + fileName)
                continue
            navDataGroup = rootgrp.groups['navigation_data']
            latitude = navDataGroup.variables['latitude'][:, :]
            longitude = navDataGroup.variables['longitude'][:, :]
            longitude[longitude < 0] = longitude[longitude < 0] + 360
            dataLonMin = np.nanmin(longitude[longitude >= 0])
            dataLonMax = np.nanmax(longitude[longitude <= 360])
            dataLatMin = np.nanmin(latitude[latitude >= -90] )
            dataLatMax = np.nanmax(latitude[latitude <= 90] )
            goodLon1 = (dataLonMin < lonmin) and ( dataLonMax >= lonmin)
            goodLon2 = (dataLonMin >= lonmin) and (dataLonMin <= lonmax)
            goodLon = goodLon1 or goodLon2
            goodLat1 = (dataLatMin < latmin) and (dataLatMax >= latmin)
            goodLat2 = (dataLatMin >= latmin) and (dataLatMin <= latmax)
            goodLat = goodLat1 or goodLat2
            dayNightTest = (rootgrp.day_night_flag == 'Day')
            if(goodLon and goodLat and dayNightTest):
                if (len(filesUsed) == 0):
                    filesUsed = fileName
                else:
                    filesUsed = filesUsed + ', ' + fileName

                longitude = myReshape(longitude)
                latitude = myReshape(latitude)
                geoDataGroup = rootgrp.groups['geophysical_data']
                sst = geoDataGroup.variables['sst'][:, :]
                sst = myReshape(sst)
                qual_sst = geoDataGroup.variables['qual_sst'][:, :]
                qual_sst = myReshape(qual_sst)
                qualTest = qual_sst < 3
                qualTest = qual_sst < 3
                qualTest = qualTest.flatten()
                dataOut = np.hstack((longitude, latitude, sst))
                dataOut = dataOut[qualTest]
                dataOut = dataOut[dataOut[:, 2] > -2]
                dataOut = dataOut[dataOut[:, 0] > -400]
                dataOut = dataOut[dataOut[:, 0] >= lonmin]
                dataOut = dataOut[dataOut[:, 0] <= lonmax]
                dataOut = dataOut[dataOut[:, 1] <= latmax]
                if(dataOut.shape[0] > 0):
                    if(temp_data is None):
                        temp_data = dataOut
                    else:
                        temp_data = np.concatenate((temp_data, dataOut), axis=0)
            rootgrp.close()
            # remove file from work directory
            safe_remove(fileName)

    # move back to data dir
    print(datadir1)
    os.chdir(datadir1)
    # set up the string for file matching of doy+1
    myString = 'AQUA_MODIS.' + year1 + myMon1 + myDay1  + '*.L2.SST.NRT.nc'
    fileList = glob.glob(myString)
    fileList.sort()

    # change back to work directory
    os.chdir(workdir)
    for fName in fileList:
        fileName = fName
        datetime = re.search('AQUA_MODIS.(.+?).L2.SST.NRT.nc', fileName)
        hodstr = datetime.group(1)[9:11]
        hod = int(hodstr)
        if (hod <= 10):
            print(hod)
            print(fileName)
            # cp file from work directory to
            shutil.copyfile(datadir1 + fName, workdir + fName)
            try:
                rootgrp = Dataset(fileName, 'r')
            except IOError:
                print("bad file " + fileName)
                continue
            navDataGroup = rootgrp.groups['navigation_data']
            latitude = navDataGroup.variables['latitude'][:, :]
            longitude = navDataGroup.variables['longitude'][:, :]
            longitude[longitude < 0] = longitude[longitude < 0] + 360
            dataLonMin = np.nanmin(longitude[longitude >= 0])
            dataLonMax = np.nanmax(longitude[longitude <= 360])
            dataLatMin = np.nanmin(latitude[latitude >= -90] )
            dataLatMax = np.nanmax(latitude[latitude <= 90] )
            goodLon1 = (dataLonMin < lonmin) and ( dataLonMax >= lonmin)
            goodLon2 = (dataLonMin >= lonmin) and (dataLonMin <= lonmax)
            goodLon = goodLon1 or goodLon2
            goodLat1 = (dataLatMin < latmin) and (dataLatMax >= latmin)
            goodLat2 = (dataLatMin >= latmin) and (dataLatMin <= latmax)
            goodLat = goodLat1 or goodLat2
            dayNightTest = (rootgrp.day_night_flag == 'Day')
            if(goodLon and goodLat and dayNightTest):
                if (len(filesUsed) == 0):
                    filesUsed = fileName
                else:
                    filesUsed = filesUsed + ', ' + fileName

                longitude = myReshape(longitude)
                latitude = myReshape(latitude)
                geoDataGroup = rootgrp.groups['geophysical_data']
                sst = geoDataGroup.variables['sst'][:, :]
                sst = myReshape(sst)
                qual_sst = geoDataGroup.variables['qual_sst'][:, :]
                qual_sst = myReshape(qual_sst)
                qualTest = qual_sst < 3
                qualTest = qualTest.flatten()
                dataOut = np.hstack((longitude, latitude, sst))
                dataOut = dataOut[qualTest]
                dataOut = dataOut[dataOut[:, 2] > -2]
                dataOut = dataOut[dataOut[:, 0] > -400]
                dataOut = dataOut[dataOut[:, 0] >= lonmin]
                dataOut = dataOut[dataOut[:, 0] <= lonmax]
                dataOut = dataOut[dataOut[:, 1] >= latmin]
                dataOut = dataOut[dataOut[:, 1] <= latmax]
                if(dataOut.shape[0] > 0):
                    if(temp_data is None):
                        temp_data = dataOut
                    else:
                        temp_data = np.concatenate((temp_data, dataOut), axis=0)
            rootgrp.close()
            # remove file from work directory
            safe_remove(fileName)

    fileOut = 'MB' + year + doy + '_' + year + doy + '_sstd.grd'
    range = '120/320/-45/65'
    increment = '0.025/0.025'
    temp_data1 = pygmt.xyz2grd(
        data = temp_data,
        region = range,
        spacing = increment,
    )
    ncFile = grd2netcdf1(temp_data1, fileOut, filesUsed, my_mask, 'MB')
    #myCmd = "mv " + ncFile + " /home/cwatch/pygmt_test/outfiles"
    #os.system(myCmd)
    send_to_servers(ncFile, '/MB/sstd/' , '1')
    os.remove(ncFile)
