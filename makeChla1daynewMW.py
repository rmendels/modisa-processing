"""Documentation for makeChla1daynewMW.py.

Program Call and Arguments:
    python makeChla1daynewMW.py  dataDir workDir year doy
    dataDir:  Location of datasets to be processed
    workDir: Directory for writing temporary files
    year: year of data to be processed
    doy:  day of year of data to be processed

Program Description:
    makeChla1daynewMW for modiswc  (MW datasets) combines swaths from the relevant netcdf
    files in dataDir based on year and doy.  \

    The Chla related data are read from the L2 netcdf4 files, and then written in binary format to a file
    to be processed by the GMT command nearneighbor.

    The resulting .grd file is masked using /u00/chump/chump_apply_mask
    .grd files are converted to CF netcdf using roylib.grd2netcdf, and
    sent to the servers using roylib.send_to_servers

    Files are created for chla, k490, par0, and cflh.

Depends:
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
    latmax = 51.
    latmin = 22.
    lonmax = 255.
    lonmin = 205.

    #  set data directory
    datadirBase = sys.argv[1]
    # set work directory
    workdir = sys.argv[2]
    # get the year and doy from the command line
    year = sys.argv[3]
    doy = sys.argv[4]
    print(year)
    print(doy)
    myDate = datetime(int(year), 1, 1) + timedelta(int(doy) - 1)
    myMon = str(myDate.month)
    myMon = myMon.rjust(2, '0')
    myDay = str(myDate.day).rjust(2, '0')
    datadir = datadirBase + year + myMon + '/'
    mask_root = Dataset('/u00/ref/landmasks/LM_205_255_0.0125_22_51_0.0125_gridline.grd')
    my_mask = mask_root.variables['z'][:, :]
    mask_root.close()
    # now move to the data directory
    os.chdir(datadir)
    # set up the string for the file search in the data directory
    myString = 'AQUA_MODIS.' + year + myMon + myDay  + '*.L2.OC.NRT.nc'
    print(myString)
    # get list of files in the data directory that match with full path
    fileList = glob.glob(myString)
    # print(fileList)
    fileList.sort()
    # now move to the work directory
    os.chdir(workdir)
    os.system('rm -f AQUA_MODIS.*L2.OC*')
    os.system('rm -f MW20*')
    # do the whole thing for chla
    outFileChla = 'modiswcChlatemp'
    outFilek490 = 'modiswck490temp'
    outFilepar0 = 'modiswcpar0temp'
    outFilecflh = 'modiswccflhtemp'
     # loop through files that match doy
    filesUsed = ""
    temp_data_Chla = None
    temp_data_k490 = None
    temp_data_par0 = None
    temp_data_flh = None
    for fName in fileList:
        fileName = fName
        # find the datatime group in the filename
        # check on what to search for
        #datetime = re.search('AQUA_MODIS(.+?).L2.NRT.OC', fileName)
        # will want elements 8,9 of datatime.group(1)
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
        longitude[longitude < 0] = longitude[longitude < 0] + 360.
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
        if(goodLon and goodLat):
            if (len(filesUsed) == 0):
                filesUsed = fileName
            else:
                filesUsed = filesUsed + ', ' + fileName

            latitude = myReshape(latitude)
            longitude = myReshape(longitude)
            # get chla
            geoDataGroup = rootgrp.groups['geophysical_data']
            chlor_a = geoDataGroup.variables['chlor_a'][:, :]
            chlor_a = myReshape(chlor_a)
            dataOut = np.hstack((longitude, latitude, chlor_a))
            dataOut = dataOut[dataOut[:, 0] > -400]
            dataOut = dataOut[dataOut[:, 0] >= lonmin]
            dataOut = dataOut[dataOut[:, 0] <= lonmax]
            dataOut = dataOut[dataOut[:, 1] >= latmin]
            dataOut = dataOut[dataOut[:, 1] <= latmax]
            dataOut = dataOut[dataOut[:, 2] > 0]
            if(dataOut.shape[0] > 0):
                if(temp_data_Chla is None):
                    temp_data_Chla = dataOut
                else:
                    temp_data_Chla = np.concatenate((temp_data_Chla, dataOut), axis=0)

            # get k490
            k490 = geoDataGroup.variables['Kd_490'][:, :]
            # k490 = k490 * 2.0E-4
            k490 = myReshape(k490)
            dataOut = np.hstack((longitude, latitude, k490))
            dataOut = dataOut[dataOut[:, 0] > -400]
            dataOut = dataOut[dataOut[:, 0] >= lonmin]
            dataOut = dataOut[dataOut[:, 0] <= lonmax]
            dataOut = dataOut[dataOut[:, 1] >= latmin]
            dataOut = dataOut[dataOut[:, 1] <= latmax]
            dataOut = dataOut[dataOut[:, 2] < 6.3]
            dataOut = dataOut[dataOut[:, 2] > 0]
            if(dataOut.shape[0] > 0):
                if(temp_data_k490 is None):
                    temp_data_k490 = dataOut
                else:
                    temp_data_k490 = np.concatenate((temp_data_k490, dataOut), axis=0)

            # get par0
            par0 = geoDataGroup.variables['par'][:, :]
            # par0 = (0.002 * par0) + 65.5
            par0 = myReshape(par0)
            dataOut = np.hstack((longitude, latitude, par0))
            dataOut = dataOut[dataOut[:, 0] > -400]
            dataOut = dataOut[dataOut[:, 0] >= lonmin]
            dataOut = dataOut[dataOut[:, 0] <= lonmax]
            dataOut = dataOut[dataOut[:, 1] >= latmin]
            dataOut = dataOut[dataOut[:, 1] <= latmax]
            dataOut = dataOut[dataOut[:, 2] > 0]
            if(dataOut.shape[0] > 0):
                if(temp_data_par0 is None):
                    temp_data_par0 = dataOut
                else:
                    temp_data_par0 = np.concatenate((temp_data_par0, dataOut), axis=0)

            # get cflh
            cflh = geoDataGroup.variables['nflh'][:, :]
            # cflh = 1.0E-5 * cflh
            cflh = myReshape(cflh)
            dataOut = np.hstack((longitude, latitude, cflh))
            dataOut = dataOut[dataOut[:, 2] > 0]
            dataOut = dataOut[dataOut[:, 0] > -400]
            dataOut = dataOut[dataOut[:, 0] >= lonmin]
            dataOut = dataOut[dataOut[:, 0] <= lonmax]
            dataOut = dataOut[dataOut[:, 1] >= latmin]
            dataOut = dataOut[dataOut[:, 1] <= latmax]
            dataOut = dataOut[dataOut[:, 2] > 0]
            if(dataOut.shape[0] > 0):
                if(temp_data_flh is None):
                    temp_data_flh = dataOut
                else:
                    temp_data_flh = np.concatenate((temp_data_flh, dataOut), axis=0)

        rootgrp.close()
        os.remove(fileName)
    # run Chla through xyz2grd
    fileOut = 'MW' + year + doy + '_' + year + doy + '_chla.grd'
    range = '205/255/22/51'
    increment = '0.0125/0.0125'
    smooth = '2k'
    temp_data1 = pygmt.nearneighbor(
        data = temp_data_Chla,
        region = range,
        spacing = increment,
        search_radius = smooth,
        sectors = '1'
    )
    ncFile = grd2netcdf1(temp_data1, fileOut, filesUsed, my_mask, 'MW')
    #myCmd = "mv " + ncFile + " /home/cwatch/pygmt_test/outfiles"
    #os.system(myCmd)
    send_to_servers(ncFile, '/MW/chla/' , '1')
    os.remove(ncFile)


    # run k490 through xyz2grd
    #fileIn = outFilek490
    fileOut = 'MW' + year + doy + '_' + year + doy + '_k490.grd'
    range = '205/255/22/51'
    increment = '0.0125/0.0125'
    smooth = '2k'
    temp_data1 = pygmt.nearneighbor(
        data = temp_data_k490,
        region = range,
        spacing = increment,
        search_radius = smooth,
        sectors = '1'
    )
    ncFile = grd2netcdf1(temp_data1, fileOut, filesUsed, my_mask, 'MW')
    #myCmd = "mv " + ncFile + " /home/cwatch/pygmt_test/outfiles"
    #os.system(myCmd)
    send_to_servers(ncFile, '/MW/k490/' , '1')
    os.remove(ncFile)


    # run par0 through xyz2grd
    #fileIn = outFilepar0
    fileOut = 'MW' + year + doy + '_' + year + doy + '_par0.grd'
    range = '205/255/22/51'
    increment = '0.0125/0.0125'
    smooth = '2k'
    temp_data1 = pygmt.nearneighbor(
        data = temp_data_par0,
        region = range,
        spacing = increment,
        search_radius = smooth,
        sectors = '1'
    )
    ncFile = grd2netcdf1(temp_data1, fileOut, filesUsed, my_mask, 'MW')
    #myCmd = "mv " + ncFile + " /home/cwatch/pygmt_test/outfiles"
    #os.system(myCmd)
    send_to_servers(ncFile, '/MW/par0/' , '1')
    os.remove(ncFile)

    # run cflh through xyz2grd
    #fileIn = outFilecflh
    fileOut = 'MW' + year + doy + '_' + year + doy + '_cflh.grd'
    range = '205/255/22/51'
    increment = '0.0125/0.0125'
    smooth = '2k'
    temp_data1 = pygmt.nearneighbor(
        data = temp_data_flh,
        region = range,
        spacing = increment,
        search_radius = smooth,
        sectors = '1'
    )
    ncFile = grd2netcdf1(temp_data1, fileOut, filesUsed, my_mask, 'MW')
    #myCmd = "mv " + ncFile + " /home/cwatch/pygmt_test/outfiles"
    #os.system(myCmd)
    send_to_servers(ncFile, '/MW/cflh/' , '1')
    os.remove(ncFile)
