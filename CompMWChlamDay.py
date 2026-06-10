"""Documentation for CompMWChlamday.py.

Program Call and Arguments:
    python CompMWChla.py dataDir workDir endYear endDoy interval
    dataDir - location of the 1day netcdf files.
    workDir - location for intermediate files
    endYear - year of the last day of the composite
    endDoy - day of year of the last day of the composite
    startDoy - day of year of the first day of the composite

Program Description:
    CompMWChlamday calculates monthly composites for the MW  (modiswc) dataset, from the 1 day files
    for Chla and related parameters par0, k490 and cflh.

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
    endyear = int(endyearC )
    startYearC = endyearC
    startyear = int(startYearC)
    endDoyC = sys.argv[4]
    endDoyC = endDoyC.rjust(3,'0')
    endDoy = int(endDoyC)
    startDoyC = sys.argv[5]
    startDoyC = startDoyC.rjust(3,'0')
    startDoy = int(startDoyC )
    interval = endDoy - startDoy + 1

    #dataDir = '/u00/modiswc/data/2015/1day'
    #workDir = '/home/cwatch/work'
    #endyearC = '2015'
    #endDoyC = '025'
    #intervalC = '3'
    #endDoyC = endDoyC.rjust(3,'0')
    #endDoy = int(endDoyC)

    myDateEnd = datetime(endyear, 1, 1) + timedelta(endDoy - 1)
    myDateStart = datetime(startyear, 1, 1) + timedelta(startDoy - 1)
    outDir = '/ERDData1/modisa/data/modsiwc/' + endyearC + '/mday'
    print(dataDir)
    print(workDir)
    print(endyearC)
    print(endDoyC)
    print(interval)

    ###
    dtypeList = ['chla', 'k490', 'par0', 'cflh']
    for dtype in dtypeList:
        os.chdir(workDir)
        os.system('rm -f *')
        os.chdir(dataDir)
        mean=np.zeros((2321, 4001), np.single)
        num= np.zeros((2321, 4001), dtype=np.int32)
        if (endDoy > startDoy):
            doyRange = list(range(startDoy, endDoy + 1))
            fileList = []
            for doy in doyRange:
                doyC = str(doy)
                doyC = doyC.rjust(3,'0')
                myString = 'MW' + endyearC + doyC + '*' + dtype + '.nc'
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
                param = 'MW' + dtype
                chla = chlaFile.variables[param][:, :, :, :]
                chlaFile.close()
                chla = np.squeeze(chla)
                mean,num = meanVar(mean, num, chla)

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
            filesUsed = ""
            print(fileList)
            for fName in fileList:
                if (len(filesUsed) == 0):
                    filesUsed = fName
                else:
                    filesUsed = filesUsed + ', ' + fName

                chlaFile = Dataset(fName)
                param = 'MW' + dtype
                chla = chlaFile.variables[param][:, :, :, :]
                chlaFile.close()
                chla = np.squeeze(chla)
                mean,num = meanVar(mean, num, chla)

            os.chdir(dataDir)
            fileList = []
            doyRange = list(range(1, endDoy + 1))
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

                chlaFile = Dataset(fName)
                param = 'MW' + dtype
                chla = chlaFile.variables[param][:, :, :, :]
                chlaFile.close()
                chla = np.squeeze(chla)
                mean,num = meanVar(mean, num, chla)

        mean = ma.array(mean, mask=(num==0), fill_value=-9999999.)
        os.chdir(workDir)
        outFile = 'MW' + startYearC + startDoyC + '_' + endyearC + endDoyC + '_' + dtype + '.nc'
        ncFile = makeNetcdfmDay(mean, num, interval, outFile, filesUsed, workDir)
        remote_dir = '/MW/' + dtype + '/'
        send_to_servers(ncFile, remote_dir , 'm')
        #intervalDay = str(interval) + 'day'
        # myCmd = 'scp ' + ncFile  + ' cwatch@192.168.31.15:/u00/satellite/MW/' + dtype + '/mday'
        #myCmd = 'rsync -tvh ' + ncFile  + ' cwatch@192.168.31.15:/u00/satellite/MW/' + dtype + '/mday/' + ncFile
        #os.system(myCmd)
        # myCmd = 'scp ' + ncFile  + ' cwatch@192.168.31.15:/u00/satelliteNAS/MW/' + dtype + '/mday'
        #myCmd = 'rsync -tvh ' + ncFile  + ' cwatch@192.168.31.15:/u00/satelliteNAS/MW/' + dtype + '/mday/' + ncFile
        #os.system(myCmd)
        # myCmd = 'scp ' + ncFile  + ' cwatch@161.55.17.28:/u00/satellite/MW/' + dtype +  '/mday'
        # myCmd = 'rsync -tvh ' + ncFile  + ' /u00/satellite/MW/' + dtype +  '/mday/' + ncFile
        #myCmd = 'rsync -tvh ' + ncFile  + ' cwatch@161.55.17.28:/u00/satellite/MW/' + dtype +  '/mday/' + ncFile
        #os.system(myCmd)
