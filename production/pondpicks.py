from newcut import *
import sys
before=[['Delta',1,95],['Dawn',96,231],['Delta',232,431],['Curl',432,505],['Amber',506,516],['Delta',517,948],['Tower',949,1052],['Delta',1053,1440]]
after=before[:3]+[['Curl',432,432],['Pond',433,504],['Curl',505,505]]+before[4:]
promote(before,after,'Pond','delta','rushing/cache/copper-sound','trial' in sys.argv)
