"""Documentation for CompMWSSTmday.py.

Program Call and Arguments:
    python CompMWSSTmday.py dataDir workDir endYear endDoy interval
    dataDir - location of the 1day netcdf files.
    workDir - location for intermediate files
    endYear - year of the last day of the composite
    endDoy - day of year of the last day of the composite
    startDoy - day of year of the first day of the composite

Program Description:
    CompMWSSTmday calculates monthly composites for the MW  (modiswc) dataset, from the 1 day files
    for SST.

Depends:
   sys.arg, os.system, os.chdir, glob.glob, chain.from_iterable,
   datetime.datetime, datetime.date, datetime.timedelta,
   numpy.zeros, numpy.squeeze, numpy.add, numpy.subtract, numpy.divide, numpy.ma.array,
   netCDF4.Dataset, makeNetcdf.makeNetcdf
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
    endDoyC = sys.argv[4]
    endDoyC = endDoyC.rjust(3,'0')
    startYearC = endyearC
    endDoy = int(endDoyC)
    startDoyC = sys.argv[5]
    startDoyC = startDoyC.rjust(3,'0')
    startDoy = int(startDoyC )
    interval = endDoy - startDoy + 1

    myDateEnd = datetime(int(endyearC), 1, 1) + timedelta(endDoy - 1)
    myDateStart = myDateEnd + timedelta(startDoy- 1)
    outDir = '/ERDData1/modisa/data/modiswc/' + endyearC + '/mday'
    print(dataDir)
    print(workDir)
    print(endyearC)
    print(endDoyC)
    print(interval)

    ###
    # dtypeList = ['sstd']
    # for dtype in dtypeList:
    dtype = 'sstd'
    os.chdir(workDir)
    os.system('rm -f *')
    os.chdir(dataDir)
    mean = np.zeros((2321, 4001), np.single)
    num = np.zeros((2321, 4001), dtype = np.int32)

    if (endDoy > startDoy):
        doyRange = list(range(startDoy, endDoy + 1))
        fileList = []
        for doy in doyRange:
            doyC = str(doy)
            doyC = doyC.rjust(3, '0')
            myString = 'MW' + endyearC + doyC + '*' + dtype + '.nc'
            fileList.append(glob.glob(myString))

        fileList = list(chain.from_iterable(fileList))
        fileList.sort()
        print(fileList)
        filesUsed = ""
        for fName in fileList:
            if (len(filesUsed) == 0):
                filesUsed = fName
            else:
                filesUsed = filesUsed + ', ' + fName

            sstFile = Dataset(fName)
            sst = sstFile.variables["MWsstd"][:, :, :,: ]
            sstFile.close()
            sst = np.squeeze(sst)
            mean, num = meanVar(mean, num, sst)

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
            myString = 'MW' + startYearC + doyC + '*' + dtype + '.nc'
            fileList.append(glob.glob(myString))

        fileList = list(chain.from_iterable(fileList))
        fileList.sort()
        print(fileList)
        filesUsed = ''
        for fName in fileList:
            if (len(filesUsed) == 0):
                filesUsed = fName
            else:
                filesUsed = filesUsed + ', ' + fName

            sstFile = Dataset(fName)
            sst = sstFile.variables["MWsstd"][:, :, :, :]
            sstFile.close()
            sst = np.squeeze(sst)
            mean, num = meanVar(mean, num, sst)

        os.chdir(dataDir)
        fileList = []
        doyRange= list(range(1, endDoy + 1))
        for doy in doyRange:
            doyC = str(doy)
            doyC = doyC.rjust(3, '0')
            myString = 'MW' + endyearC + doyC + '*' + dtype + '.nc'
            fileList.append(glob.glob(myString))

        fileList = list(chain.from_iterable(fileList))
        fileList.sort()
        print(fileList)
        for fName in fileList:
            if (len(filesUsed) == 0):
                filesUsed = fName
            else:
                filesUsed = filesUsed + ', ' + fName

            sstFile = Dataset(fName)
            sst = sstFile.variables["MWsstd"][:, :, :, :]
            sstFile.close()
            sst = np.squeeze(sst)
            mean, num = meanVar(mean, num, sst)

    mean = ma.array(mean, mask= (num == 0), fill_value = -9999999.)
    os.chdir(workDir)
    outFile = 'MW' + startYearC + startDoyC + '_' + endyearC + endDoyC + '_' + dtype + '.nc'
    ncFile = makeNetcdfmDay(mean, num, interval, outFile, filesUsed, workDir)
    remote_dir = '/MW/sstd/'
    send_to_servers(ncFile, remote_dir , 'm')
