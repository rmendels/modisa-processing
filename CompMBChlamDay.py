"""Documentation for CompMBChlamday.py.

Program Call and Arguments:
    python CompMBChlamday.py dataDir workDir endYear endDoy startDoy
    dataDir - location of the 1day netcdf files.
    workDir - location for intermediate files
    endYear - year of the last day of the composite
    endDoy - day of year of the last day of the composite
    startDoy - day of year of the first day of the composite

Program Description:
    CompMBChlamday calculates monthly composites for the MB  (modisgf) dataset, from the 1 day files
    for Chla.

Depends:
    chain.from_iterable, datetime.datetime, datetime.date, datetime.timedelta,
    glob.glob, netCDF4.Dataset,
    numpy.add, numpy.divide,  numpy.squeeze, , numpy.subtract,  numpy.zeros,
    numpy.ma.array,
    os.chdir,  os.system,
    roylib.isleap, roylib.makeNetcdfmDay, roylib.meanvar, roylib.send_to_servers,
    sys.argv
"""
from __future__ import print_function
from builtins import str
from builtins import range
if __name__ == "__main__":
    from datetime import datetime, timedelta
    import glob
    from itertools import chain
    from netCDF4 import Dataset
    import numpy as np
    import numpy.ma as ma
    import os
    import sys
    sys.path.append('/home/cwatch/pythonLibs')
    from roylib import *

    dataDir = sys.argv[1]
    workDir = sys.argv[2]
    endyearC = sys.argv[3]
    startYearC = endyearC
    endDoyC = sys.argv[4]
    endDoyC = endDoyC.rjust(3, '0')
    endDoy = int(endDoyC)
    startDoyC = sys.argv[5]
    startDoyC = startDoyC.rjust(3, '0')
    startDoy = int(startDoyC )
    interval = endDoy - startDoy + 1

    myDateEnd = datetime(int(endyearC), 1, 1) + timedelta(endDoy - 1)
    myDateStart = myDateEnd + timedelta(days = -(interval - 1))
    outDir = '/ERDData1/modisa/data/modisgf/' + endyearC + '/mday'
    print(dataDir)
    print(workDir)
    print(endyearC)
    print(endDoyC)
    print(interval)

    ###
    # dtypeList = ['chla']
    # for dtype in dtypeList:
    dtype = 'chla'
    os.chdir(workDir)
    os.system('rm -f *')
    os.chdir(dataDir)
    mean = np.zeros((4401, 8001), np.single)
    num = np.zeros((4401, 8001), dtype = np.int32)

    if (endDoy > startDoy):
        doyRange = list(range(startDoy, endDoy + 1))
        fileList = []
        for doy in doyRange:
            doyC = str(doy)
            doyC = doyC.rjust(3, '0')
            myString = 'MB' + endyearC + doyC + '*' + dtype + '.nc'
            fileList.append(glob.glob(myString))

        fileList = list(chain.from_iterable(fileList))
        fileList.sort()
        filesUsed = ""
        print(fileList)
        for fName in fileList:
            if (len(filesUsed) == 0):
                filesUsed = fName
            else:
                filesUsed = filesUsed + ', ' + fName

            chlaFile = Dataset(fName)
            chla = chlaFile.variables["MBchla"][:, :, :, :]
            chlaFile.close()
            chla = np.squeeze(chla)
            mean, num = meanVar(mean, num, chla)
    else:
        dataDir1 = dataDir
        dataDir1 = dataDir1.replace(endyearC, startYearC)
        if(isleap):
            endday = 366
        else:
            endday = 365

        fileList = []
        os.chdir(dataDir1)
        doyRange = list(range(startDoy, endday + 1))
        for doy in doyRange:
            doyC = str(doy)
            doyC = doyC.rjust(3, '0')
            myString = 'MB' + startYearC + doyC + '*' + dtype + '.nc'
            fileList.append(glob.glob(myString))

        fileList = list(chain.from_iterable(fileList))
        fileList.sort()
        filesUsed = ""
        print(fileList)
        for fName in fileList:
            if (len(filesUsed) == 0):
                filesUsed = fName
            else:
                filesUsed = filesUsed + ', ' + fName

            chlaFile = Dataset(fName)
            chla = chlaFile.variables["MBchla"][:, :, :, :]
            chlaFile.close()
            chla = np.squeeze(chla)
            mean, num = meanVar(mean, num, chla)

        os.chdir(dataDir)
        fileList = []
        doyRange= list(range(1, endDoy + 1))
        for doy in doyRange:
            doyC = str(doy)
            doyC = doyC.rjust(3, '0')
            myString = 'MB' + endyearC + doyC + '*' + dtype + '.nc'
            fileList.append(glob.glob(myString))

        fileList = list(chain.from_iterable(fileList))
        fileList.sort()
        print(fileList)
        for fName in fileList:
            if (len(filesUsed) == 0):
                filesUsed = fName
            else:
                filesUsed = filesUsed + ', ' + fName

            chlaFile = Dataset(fName)
            chla = chlaFile.variables["MBchla"][:,:,:,:]
            chlaFile.close()
            chla = np.squeeze(chla)
            mean, num = meanVar(mean, num, chla)

    mean = ma.array(mean, mask = (num == 0), fill_value = -9999999.)
    os.chdir(workDir)
    outFile = 'MB' + startYearC + startDoyC + '_' + endyearC + endDoyC + '_' + dtype + '.nc'
    ncFile = makeNetcdfmDay(mean, num, interval, outFile, filesUsed, workDir)
    send_to_servers(ncFile, '/MB/chla/' , 'm')

