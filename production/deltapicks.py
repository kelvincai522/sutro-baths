from newcut import *
import sys
before=DAWN[:-1]+[['Tower',949,1440]]
after=[['Delta',1,95],['Dawn',96,231],['Delta',232,431],['Curl',432,505],['Amber',506,516],['Delta',517,948],['Tower',949,1052],['Delta',1053,1440]]
promote(before,after,'Delta','tower','rushing/cache/copper-sound','trial' in sys.argv)
