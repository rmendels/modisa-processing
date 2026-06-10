"""Documentation for getModisgf.py.

Program Call and Arguments:
    python getModisgf.py

Program Description:
    getModisgf  queries the nasa ocean color server at http://oceandata.sci.gsfc.nasa.gov
    for files available (SST and Chla).  The exact query is of the form:

    http://oceandata.sci.gsfc.nasa.gov/search/file_search.cgi?subID=30&addurl=0&results_as_file=1

    It will return the latest roughly 600 files of the form
    A2015058005500.L2_LAC_OC.bz2
    A2015058005500.L2_LAC_SST.bz2

    That list of files is compared with the files at:
    /u00/modisgf/data/thisYear/hdf/

    and any file in the list but not in the directory will be downloaded.

Depends:
   os.path.isfile, os.chdir, roylib.url_lines, roylib.get_hdfFile
"""
from __future__ import print_function
from builtins import str
from builtins import range
if __name__ == "__main__":
    from datetime import date, datetime, timedelta
    import os
    import sys
    sys.path.append('/home/cwatch/pythonLibs')
    from roylib import *

    basedataDir = sys.argv[1]
    now = datetime.now()
    newSST = ([False, False, False, False])
    newOC = ([False, False, False, False])
    # check for and get data from last 4 days.
    for lag in list(range(-3, 1)):
        myDate1 = now + timedelta(days=lag)
        myYear = str(myDate1.year)
        myMon = str(myDate1.month)
        myMon = myMon.rjust(2, '0')
        doy = myDate1.strftime("%j").zfill(3)
        print('doy: ' + str(doy))
        dataDir = basedataDir + myYear + myMon
        print(dataDir)
        os.chdir(dataDir)
        print('start retrieve SST')
        retrieve_new_files(dataDir, 'SST', myYear, doy, newSST, lag)
        print('done retrieve SST')
        # get SST data
        # modisSSTURL = '"https://oceandata.sci.gsfc.nasa.gov/search/file_search.cgi?search=A' + myYear + doy + '*L2_LAC_SST.nc&dtype=L2&sensor=aqua&results_as_file=1"'
        # modisSSTURL = 'search=A' + myYear + doy + '*L2_LAC_SST.nc&dtype=L2&sensor=aqua&results_as_file=1'
        # fileList = url_lines(modisSSTURL)
        # for fName in fileList[2:]:
            # fileTest = os.path.isfile(dataDir + '/' + fName)
            # if(not(fileTest)):
                # newSST[lag + 3] = True
                # print(fName)
                # get_netcdfFile(fName)

        print('start retrieve OC')
        retrieve_new_files(dataDir, 'OC', myYear, doy, newOC, lag)
        print('Done retrieve OC')
        # get OC data
        # modisOCURL = '"https://oceandata.sci.gsfc.nasa.gov/search/file_search.cgi?search=A' + myYear + doy + '*L2_LAC_OC.nc&dtype=L2&sensor=aqua&results_as_file=1"'
        # modisOCURL = 'search=A' + myYear + doy + '*L2_LAC_OC.nc&dtype=L2&sensor=aqua&results_as_file=1'
        # fileList = url_lines(modisOCURL)
        # print(fileList[2:])
        # for fName in fileList[2:]:
            # fileTest = os.path.isfile(dataDir + '/' + fName)
            # if(not(fileTest)):
                # newOC[lag + 3] = True
                # print(fName)
                # get_netcdfFile(fName)

    print('newSST')
    print(newSST)
    print('newOC')
    print(newOC)
    update_modis_1day(now, basedataDir, 'SST', newSST)
    update_modis_1day(now, basedataDir, 'Chla', newOC)
    update_modis_composite(now, basedataDir, 'SST', newSST, '3')
    update_modis_composite(now, basedataDir, 'Chla', newOC, '3')
    update_modis_composite(now, basedataDir, 'SST', newSST, '5')
    update_modis_composite(now, basedataDir, 'Chla', newOC, '5')
    update_modis_composite(now, basedataDir, 'SST', newSST, '8')
    update_modis_composite(now, basedataDir, 'Chla', newOC, '8')
    update_modis_composite(now, basedataDir, 'SST', newSST, '14')
    update_modis_composite(now, basedataDir, 'Chla', newOC, '14')
