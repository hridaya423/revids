import sys,json;sys.path.insert(0,'tools')
import cursors
if __name__=='__main__':
    old={n:json.load(open(f'ref/b/{n}.json')) for n in('ar1','cu1')}
    cursors.run('ar1','cu1',701,745,(20,300,1880,780),(16,132,254),(500,1500),(1501,6000))
    for n in('ar1','cu1'):
        new=json.load(open(f'ref/b/{n}.json'));print(n,[701+i for i,v in enumerate(new['v']) if not v])
