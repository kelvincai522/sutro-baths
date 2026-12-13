"""The new deck, underwater and gallery performances share the same camera."""
from newcut import *
import sys
before=[['Delta',1,95],['Dawn',96,231],['Delta',232,431],['Curl',432,432],
        ['Pond',433,504],['Curl',505,505],['Amber',506,516],['Delta',517,948],
        ['Tower',949,1052],['Delta',1053,1440]]
after=[['Delta',1,95],['Dawn',96,143],['Alder',144,215],['Dawn',216,231]]+[
        ['Delta',232,381],['Alder',382,431]]+before[3:7]+[
        ['Delta',517,847],['Alder',848,1152],['Delta',1153,1440]]
def validate():
 from collections import Counter
 expected={'Pond':72,'Curl':2,'Amber':11,'Dawn':64,'Alder':427,'Delta':864}
 previous={'Pond':72,'Curl':2,'Amber':11,'Dawn':136,'Tower':104,'Delta':1115}
 assert Counter(index(before).values())==previous
 assert Counter(index(after).values())==expected
 print('Verified 1440 unique incoming and outgoing frames')
if __name__=='__main__':
 validate()
 if 'preview' not in sys.argv:
  promote(before,after,'Alder','pond','rushing/cache/copper-sound','trial' in sys.argv)
